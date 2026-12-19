import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import validate_build


def _mini_project(ws: Path) -> Path:
    project = ws / "firmware"
    (project / "app").mkdir(parents=True)
    (project / "interface").mkdir(parents=True)
    (project / "bsp").mkdir(parents=True)
    (project / "hal").mkdir(parents=True)
    return project


class LayerIncludeTests(unittest.TestCase):
    def test_app_including_bsp_is_error(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text(
            '#include "bsp_uart.h"\nvoid app_run(void) {}\n', encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any(e["rule"] == "layer_include" for e in result["errors"]))

    def test_app_including_stm32_is_error(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text(
            '#include "stm32f1xx_hal.h"\n', encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any(e["rule"] == "layer_include" for e in result["errors"]))

    def test_app_including_interface_is_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "uart_api.h").write_text(
            "#ifndef UART_API_H\n#include <stdint.h>\n#endif\n", encoding="utf-8")
        (project / "app" / "app_demo.c").write_text(
            '#include "uart_api.h"\n#include <stdint.h>\nvoid app_run(void) { int x = 1; (void)x; }\n',
            encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual([e for e in result["errors"] if e["rule"] == "layer_include"], [])


class InterfacePurityTests(unittest.TestCase):
    def test_interface_with_hal_header_is_error(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "uart_api.h").write_text(
            '#include "stm32f1xx_hal.h"\n', encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any(e["rule"] == "interface_purity" for e in result["errors"]))

    def test_interface_with_stdint_is_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "uart_api.h").write_text("#include <stdint.h>\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual([e for e in result["errors"] if e["rule"] == "interface_purity"], [])


class IrqBlacklistTests(unittest.TestCase):
    def test_printf_in_irqhandler_is_error(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "bsp" / "bsp_uart.c").write_text(
            "void USART1_IRQHandler(void) {\n  printf(\"x\");\n}\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any(e["rule"] == "irq_blacklist" for e in result["errors"]))

    def test_flag_only_irqhandler_is_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "bsp" / "bsp_uart.c").write_text(
            "static volatile int g_flag = 0;\n"
            "void USART1_IRQHandler(void) {\n  g_flag = 1;\n}\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual([e for e in result["errors"] if e["rule"] == "irq_blacklist"], [])


class MagicNumberTests(unittest.TestCase):
    def test_bare_number_warns(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text(
            '/* 115200 是注释里的数字，不算 */\nint baud = 115200;\n', encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any("115200" in w["detail"] for w in result["warnings"]))

    def test_hex_literal_warns(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text("int mask = 0x1F;\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any("0x1F" in w["detail"] for w in result["warnings"]))

    def test_hex_in_define_or_comment_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text(
            "#define MASK 0xFF\nint a = 0;\nint b = 1;\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual(result["warnings"], [])

    def test_define_and_zero_one_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "app" / "app_demo.c").write_text(
            "#define BAUD 115200\nint x = 0;\nint y = 1;\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual(result["warnings"], [])


class HalExclusionTests(unittest.TestCase):
    def test_build_directory_excluded_from_lint(self):
        """先 build 再 lint：build/ 里的 CMake 编译器探测文件不得产生魔法数字误报。"""
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "build" / "CMakeFiles" / "3.30.8" / "CompilerIdC").mkdir(parents=True)
        (project / "build" / "CMakeFiles" / "3.30.8" / "CompilerIdC" / "CMakeCCompilerId.c").write_text(
            "int info_year = 2021;\n", encoding="utf-8")
        (project / "app" / "app_demo.c").write_text("int x = 1;\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["errors"], [])
    def test_hal_directory_not_linted(self):
        """hal/ 是用户自备的 HAL 配置与启动文件，不参与本项目 lint。"""
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "hal" / "stm32f1xx_hal_conf.h").write_text(
            "#define HSE_VALUE 8000000U\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["errors"], [])


class CompileContractTests(unittest.TestCase):
    def test_compile_runs_configure_then_build(self):
        """编译联调必须 configure -> build 两步，且带 --project / --preset / --json。"""
        from unittest import mock
        with mock.patch.object(validate_build, "_compiler_available", return_value=True), \
             mock.patch.object(validate_build.subprocess, "run") as fake_run:
            fake_run.side_effect = [
                mock.Mock(returncode=0, stdout=json.dumps({"status": "ok", "summary": "configure ok"})),
                mock.Mock(returncode=0, stdout=json.dumps({"status": "ok", "summary": "build ok"})),
            ]
            result = validate_build._check_compile(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "firmware")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(fake_run.call_count, 2)
        first = fake_run.call_args_list[0][0][0]
        second = fake_run.call_args_list[1][0][0]
        self.assertIn("configure", first)
        self.assertIn("build", second)
        for cmd in (first, second):
            self.assertIn("--project", cmd)
            self.assertNotIn("--project-dir", cmd)
            self.assertIn("--preset", cmd)
            self.assertIn("--json", cmd)

    def test_compile_reports_configure_failure(self):
        from unittest import mock
        with mock.patch.object(validate_build, "_compiler_available", return_value=True), \
             mock.patch.object(validate_build.subprocess, "run") as fake_run:
            fake_run.return_value = mock.Mock(
                returncode=1, stdout=json.dumps({"status": "error", "summary": "configure failed"}))
            result = validate_build._check_compile(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "firmware")
        self.assertEqual(result["status"], "error")
        self.assertIn("configure", result["detail"])

    def test_compiler_available_uses_toolchain_path(self):
        """工程级 c1-gcc.toolchain_path 配了工具链时，不应依赖 PATH。"""
        ws = Path(tempfile.mkdtemp())
        toolchain = ws / "gcc" / "bin"
        toolchain.mkdir(parents=True)
        (toolchain / "arm-none-eabi-gcc.exe").write_text("", encoding="utf-8")
        (ws / ".embedded-agent").mkdir(parents=True)
        (ws / ".embedded-agent" / "config.json").write_text(
            json.dumps({"c1-gcc": {"toolchain_path": str(toolchain)}}), encoding="utf-8")
        self.assertTrue(validate_build._compiler_available(ws))

    def test_compiler_available_false_when_toolchain_path_empty(self):
        ws = Path(tempfile.mkdtemp())
        toolchain = ws / "gcc" / "bin"
        toolchain.mkdir(parents=True)
        (ws / ".embedded-agent").mkdir(parents=True)
        (ws / ".embedded-agent" / "config.json").write_text(
            json.dumps({"c1-gcc": {"toolchain_path": str(toolchain)}}), encoding="utf-8")
        self.assertFalse(validate_build._compiler_available(ws))

    def test_compile_skips_when_compiler_unavailable(self):
        from unittest import mock
        with mock.patch.object(validate_build, "_compiler_available", return_value=False):
            result = validate_build._check_compile(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "firmware")
        self.assertEqual(result["status"], "skipped")
        self.assertIn("arm-none-eabi-gcc", result["detail"])

    def test_compile_skips_when_executable_missing(self):
        """真实环境路径：arm-none-eabi-gcc 不存在时须优雅降级，不能抛异常。"""
        result = validate_build._check_compile(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "firmware")
        self.assertIn(result["status"], ("skipped", "error", "ok"))
        if result["status"] == "skipped":
            self.assertIn("arm-none-eabi-gcc", result["detail"])

    def test_main_with_compile_flag_passes_clean_project(self):
        from unittest import mock
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "uart_api.h").write_text("#include <stdint.h>\n", encoding="utf-8")
        (project / "app" / "app_demo.c").write_text('#include "uart_api.h"\nint x = 1;\n', encoding="utf-8")
        (project / "board_config.h").write_text("#ifndef BOARD_CONFIG_H\n#endif\n", encoding="utf-8")
        with mock.patch.object(
            validate_build, "_check_compile",
            return_value={"status": "skipped", "detail": "工具链缺失，跳过编译联调"},
        ):
            rc = validate_build.main(["--workspace", str(ws), "--compile"])
        self.assertEqual(rc, 0)


class IncludeCycleTests(unittest.TestCase):
    def test_cycle_detected(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "a.h").write_text('#include "b.h"\n', encoding="utf-8")
        (project / "interface" / "b.h").write_text('#include "a.h"\n', encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertTrue(any(e["rule"] == "include_cycle" for e in result["errors"]))

    def test_acyclic_ok(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "a.h").write_text('#include "b.h"\n', encoding="utf-8")
        (project / "interface" / "b.h").write_text("#include <stdint.h>\n", encoding="utf-8")
        result = validate_build.lint_project(project)
        self.assertEqual([e for e in result["errors"] if e["rule"] == "include_cycle"], [])


class MainTests(unittest.TestCase):
    def test_missing_project_fails(self):
        ws = Path(tempfile.mkdtemp())
        rc = validate_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)

    def test_clean_project_passes(self):
        ws = Path(tempfile.mkdtemp())
        project = _mini_project(ws)
        (project / "interface" / "uart_api.h").write_text("#include <stdint.h>\n", encoding="utf-8")
        (project / "app" / "app_demo.c").write_text(
            '#include "uart_api.h"\nint x = 1;\n', encoding="utf-8")
        (project / "board_config.h").write_text("#ifndef BOARD_CONFIG_H\n#endif\n", encoding="utf-8")
        rc = validate_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
