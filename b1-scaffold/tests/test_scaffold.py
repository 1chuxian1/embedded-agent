import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import scaffold_build

FACTS = {
    "schema": "embedded-agent.circuit_facts.v1",
    "mcu": "U1",
    "pins": [
        {"designator": "U1", "pin": "2", "pin_name": "PA0", "pin_type": "IO",
         "net": "LED", "role": "gpio", "status": "derived",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "9", "pin_name": "PA9", "pin_type": "IO",
         "net": "UART1_TX", "role": "uart_tx", "status": "guessed",
         "derivation": [], "refutable_by": "", "note": ""},
    ],
}


def _prepare(ws: Path) -> Path:
    out = ws / ".embedded-agent" / "schematic"
    out.mkdir(parents=True)
    (out / "circuit_facts.json").write_text(json.dumps(FACTS), encoding="utf-8")
    netlist = {"components": [{"designator": "U1", "value": "STM32F103C8", "pins": []}]}
    (out / "netlist.json").write_text(json.dumps(netlist), encoding="utf-8")
    (out / "power.section.json").write_text(
        json.dumps({"power": {"rails": [], "reset": {"net": "RESET", "pin": "U1.7"}, "sequencing": []}}),
        encoding="utf-8",
    )
    (out / "clock.section.json").write_text(
        json.dumps({"clock": {"hse": {"net": "HSE_IN", "pin": "U1.5"}, "lse": None, "pll": [], "buses": []}}),
        encoding="utf-8",
    )
    return out


class ScaffoldTests(unittest.TestCase):
    def test_generation_creates_expected_tree(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        rc = scaffold_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 0)
        project = ws / "firmware"
        expected = [
            "ARCHITECTURE.md", "board_config.h", "CMakeLists.txt",
            "bsp/bsp_gpio.c", "bsp/bsp_gpio.h", "bsp/bsp_board.c",
            "interface/gpio_api.h", "app/app_example.c", "scheduler/scheduler.c",
            "scheduler/tasks.c", "scheduler/main.c",
            "hal/stm32f1xx_hal_conf.h", "hal/README.md",
        ]
        for rel in expected:
            self.assertTrue((project / rel).is_file(), f"缺少 {rel}")

    def test_board_config_from_facts(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        text = (ws / "firmware" / "board_config.h").read_text(encoding="utf-8")
        self.assertIn("#define PIN_LED_GPIO", text)
        self.assertIn("#define UART1_BAUDRATE", text)
        self.assertIn("#define HSE_FREQ_HZ", text)
        self.assertIn("#define NRST_ACTIVE_LOW", text)
        self.assertIn("STM32F103C8", text)

    def test_mcu_model_from_netlist_value(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        (ws / ".embedded-agent" / "schematic" / "netlist.json").write_text(
            json.dumps({"components": [{"designator": "U1", "value": "", "pins": []}]}), encoding="utf-8")
        scaffold_build.main(["--workspace", str(ws)])
        text = (ws / "firmware" / "board_config.h").read_text(encoding="utf-8")
        self.assertIn("UNKNOWN_MCU", text)

    def test_architecture_uses_superloop_by_default(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        text = (ws / "firmware" / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn("超循环 + 时间片", text)
        self.assertIn("缺省", text)

    def test_idempotent_without_force(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        rc1 = scaffold_build.main(["--workspace", str(ws)])
        board = ws / "firmware" / "board_config.h"
        board.write_text("/* 手工标记 */", encoding="utf-8")
        rc2 = scaffold_build.main(["--workspace", str(ws)])
        self.assertEqual(rc1, 0)
        self.assertEqual(rc2, 0)
        self.assertEqual(board.read_text(encoding="utf-8"), "/* 手工标记 */")

    def test_force_overwrites(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        board = ws / "firmware" / "board_config.h"
        board.write_text("/* 手工标记 */", encoding="utf-8")
        rc = scaffold_build.main(["--workspace", str(ws), "--force"])
        self.assertEqual(rc, 0)
        self.assertIn("#define PIN_LED_GPIO", board.read_text(encoding="utf-8"))

    def test_missing_facts_fails(self):
        ws = Path(tempfile.mkdtemp())
        rc = scaffold_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)
        self.assertFalse((ws / "firmware").exists())

    def test_abstraction_layer_has_no_hal_include(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        header = (ws / "firmware" / "interface" / "gpio_api.h").read_text(encoding="utf-8")
        self.assertNotIn("hal.h", header.lower())


class AuditRegressionTests(unittest.TestCase):
    """审核回归：重复 net 去重、中断归属 bsp、CMake 变量展开。"""

    def test_duplicate_gpio_net_emits_macros_once(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        facts_path = ws / ".embedded-agent" / "schematic" / "circuit_facts.json"
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        facts["pins"].append(
            {"designator": "U1", "pin": "3", "pin_name": "PA1", "pin_type": "IO",
             "net": "LED", "role": "gpio", "status": "derived",
             "derivation": [], "refutable_by": "", "note": ""})
        facts_path.write_text(json.dumps(facts), encoding="utf-8")
        scaffold_build.main(["--workspace", str(ws)])
        text = (ws / "firmware" / "board_config.h").read_text(encoding="utf-8")
        self.assertEqual(text.count("#define PIN_LED_GPIO"), 1)
        self.assertEqual(text.count("#define PIN_LED_PIN"), 1)
        # 两个来源引脚的注释都在
        self.assertIn("U1.2", text)
        self.assertIn("U1.3", text)

    def test_irq_handlers_live_in_bsp_only(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        main_c = (ws / "firmware" / "scheduler" / "main.c").read_text(encoding="utf-8")
        self.assertNotIn("IRQHandler", main_c)
        bsp_board = (ws / "firmware" / "bsp" / "bsp_board.c").read_text(encoding="utf-8")
        self.assertIn("SysTick_Handler", bsp_board)
        self.assertIn("bsp_board_set_tick_callback", bsp_board)

    def test_cmake_ldscript_variable_expands(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        text = (ws / "firmware" / "CMakeLists.txt").read_text(encoding="utf-8")
        self.assertIn("-T${LDSCRIPT}", text)
        self.assertNotIn("\\${LDSCRIPT}", text)


class RollbackTests(unittest.TestCase):
    def test_rollback_on_write_failure(self):
        from unittest import mock
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        original = scaffold_build._write_file
        state = {"n": 0}

        def flaky(path, content, force, report, project_dir):
            original(path, content, force, report, project_dir)
            state["n"] += 1
            if state["n"] == 3:
                raise RuntimeError("模拟磁盘故障")

        with mock.patch.object(scaffold_build, "_write_file", side_effect=flaky):
            rc = scaffold_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)
        for rel in ("board_config.h", "interface/gpio_api.h"):
            self.assertFalse((ws / "firmware" / rel).is_file(), f"{rel} 应已回滚")
        state_entry = json.loads((ws / ".embedded-agent" / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state_entry["b1-scaffold"]["build_status"], "failed")


class DomainCorrectnessTests(unittest.TestCase):
    """审核回归（领域正确性）：生成代码必须真能编译。"""

    def test_task_table_stays_const(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        fw = ws / "firmware"
        tasks_c = (fw / "scheduler" / "tasks.c").read_text(encoding="utf-8")
        tasks_h = (fw / "scheduler" / "tasks.h").read_text(encoding="utf-8")
        sched_c = (fw / "scheduler" / "scheduler.c").read_text(encoding="utf-8")
        self.assertIn("const task_t TASK_TABLE[]", tasks_c)
        # 计数器不得写在 const 表上（const 成员赋值编译不过）
        self.assertNotIn("TASK_TABLE[i].counter", sched_c)
        self.assertIn("g_counters", sched_c)
        self.assertNotIn("counter;", tasks_h)

    def test_task_count_capped_by_task_max(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        sched_c = (ws / "firmware" / "scheduler" / "scheduler.c").read_text(encoding="utf-8")
        self.assertIn("i < TASK_COUNT && i < TASK_MAX", sched_c)

    def test_hal_conf_uses_board_config_clock(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        conf = (ws / "firmware" / "hal" / "stm32f1xx_hal_conf.h").read_text(encoding="utf-8")
        self.assertIn('#include "board_config.h"', conf)
        self.assertIn("HSE_FREQ_HZ", conf)
        self.assertIn("LSE_FREQ_HZ", conf)

    def test_device_define_derived_from_model(self):
        f103 = scaffold_build._skeleton_files("STM32F103C8")["CMakeLists.txt"]
        self.assertIn("STM32F103xB", f103)
        self.assertNotIn("TODO: 按实际型号修正芯片定义", f103)
        other = scaffold_build._skeleton_files("STM32F407VG")["CMakeLists.txt"]
        self.assertIn("TODO: 按实际型号修正芯片定义", other)

    def test_non_ascii_net_falls_back_to_pin_name(self):
        facts = {"mcu": "U1", "pins": [
            {"designator": "U1", "pin": "2", "pin_name": "PA0", "pin_type": "IO",
             "net": "网络1", "role": "gpio", "status": "derived"},
        ]}
        cfg = scaffold_build._build_board_config(facts, {}, {}, "STM32F103")
        self.assertIn("#define PIN_PA0_GPIO", cfg)
        self.assertNotIn("#define PIN_1_GPIO", cfg)

    def test_many_tasks_keeps_superloop_and_explains_rtos(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        (ws / ".embedded-agent" / "requirements.md").write_text(
            "\n".join(f"- 需求 {i}" for i in range(8)), encoding="utf-8")
        scaffold_build.main(["--workspace", str(ws)])
        arch = (ws / "firmware" / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn("超循环 + 时间片（本次仍生成该骨架）", arch)
        self.assertIn("RTOS 迁移需人工", arch)


class BuildabilityTests(unittest.TestCase):
    """真实工具链编译时暴露的问题：HAL 配置完整性、裸机 CMake 设置、构建预设。"""

    def test_hal_conf_includes_device_and_module_headers(self):
        conf = scaffold_build._skeleton_files("STM32F103C8")["hal/stm32f1xx_hal_conf.h"]
        # stm32f1xx_hal.h 第一条 include 就是本文件，缺设备头会报 uint32_t 未定义
        self.assertIn('#include "stm32f1xx.h"', conf)
        for header in ("stm32f1xx_hal_cortex.h", "stm32f1xx_hal_rcc.h",
                       "stm32f1xx_hal_flash.h", "stm32f1xx_hal_gpio.h"):
            self.assertIn(header, conf)
        # HAL 源码依赖这些配置宏，缺失即编译失败
        for macro in ("HSI_VALUE", "LSE_STARTUP_TIMEOUT", "VDD_VALUE", "assert_param"):
            self.assertIn(macro, conf)

    def test_cmakelists_sets_bare_metal_context(self):
        cm = scaffold_build._skeleton_files("STM32F103C8")["CMakeLists.txt"]
        self.assertIn("set(CMAKE_SYSTEM_NAME Generic)", cm)
        self.assertIn("set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)", cm)
        self.assertIn('SUFFIX ".elf"', cm)
        # 路径可来自环境变量，避免把机器相关路径写死进工程
        self.assertIn("$ENV{STM32HAL_DIR}", cm)
        # Reset_Handler 会调用 SystemInit，必须有对应源文件
        self.assertIn("system_stm32f1xx.c", cm)

    def test_cmakelists_derives_startup_and_ldscript(self):
        cm = scaffold_build._skeleton_files("STM32F103C8")["CMakeLists.txt"]
        self.assertIn("startup_${_dev_lower}.s", cm)
        self.assertIn("${_dev_upper}_FLASH.ld", cm)
        self.assertIn("STM32_DEVICE", cm)

    def test_presets_json_is_valid_and_has_default(self):
        presets = scaffold_build._skeleton_files("STM32F103C8")["CMakePresets.json"]
        data = json.loads(presets)
        names = [p["name"] for p in data["configurePresets"]]
        self.assertIn("default", names)
        build_names = [p["name"] for p in data["buildPresets"]]
        self.assertIn("default", build_names)
        cache = data["configurePresets"][0]["cacheVariables"]
        self.assertEqual(cache["CMAKE_C_COMPILER"], "arm-none-eabi-gcc")
        self.assertIn("STM32HAL_DIR", cache)

    def test_main_generates_presets_and_hal_readme(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        scaffold_build.main(["--workspace", str(ws)])
        fw = ws / "firmware"
        self.assertTrue((fw / "CMakePresets.json").is_file())
        readme = (fw / "hal" / "README.md").read_text(encoding="utf-8")
        self.assertIn("STM32HAL_DIR", readme)
        self.assertIn("--preset default", readme)


if __name__ == "__main__":
    unittest.main()
