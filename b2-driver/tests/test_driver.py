import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import driver_build

FACTS = {
    "schema": "embedded-agent.circuit_facts.v1",
    "mcu": "U1",
    "pins": [
        {"designator": "U1", "pin": "9", "pin_name": "PA9", "pin_type": "IO",
         "net": "UART1_TX", "role": "uart_tx", "status": "guessed",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "10", "pin_name": "PA10", "pin_type": "IO",
         "net": "UART1_RX", "role": "uart_rx", "status": "guessed",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "12", "pin_name": "PB13", "pin_type": "IO",
         "net": "SPI2_SCK", "role": "spi", "status": "guessed",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "22", "pin_name": "PB6", "pin_type": "IO",
         "net": "I2C1_SCL", "role": "i2c", "status": "derived",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN",
         "net": "VCC", "role": "power", "status": "derived",
         "derivation": [], "refutable_by": "", "note": ""},
        {"designator": "U1", "pin": "2", "pin_name": "PA0", "pin_type": "IO",
         "net": "LED", "role": "gpio", "status": "derived",
         "derivation": [], "refutable_by": "", "note": ""},
    ],
}


def _prepare(ws: Path) -> Path:
    out = ws / ".embedded-agent" / "schematic"
    out.mkdir(parents=True)
    (out / "circuit_facts.json").write_text(json.dumps(FACTS), encoding="utf-8")
    project = ws / "firmware"
    project.mkdir(parents=True)
    (project / "board_config.h").write_text("#ifndef BOARD_CONFIG_H\n#endif\n", encoding="utf-8")
    return project


class DriverBuildTests(unittest.TestCase):
    def test_generates_driver_pairs(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 0)
        for rel in [
            "interface/uart_api.h", "bsp/bsp_uart.h", "bsp/bsp_uart.c",
            "interface/spi_api.h", "bsp/bsp_spi.c",
            "interface/i2c_api.h", "bsp/bsp_i2c.c",
        ]:
            self.assertTrue((project / rel).is_file(), f"缺少 {rel}")
        # gpio 由 b1-scaffold 负责，b2 不生成
        self.assertFalse((project / "bsp" / "bsp_gpio.c").exists())

    def test_uart_pins_share_one_driver(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        driver_build.main(["--workspace", str(ws)])
        header = (project / "interface" / "uart_api.h").read_text(encoding="utf-8")
        self.assertIn("UART1", header)

    def test_stub_source_is_compilable_shape(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        driver_build.main(["--workspace", str(ws)])
        source = (project / "bsp" / "bsp_uart.c").read_text(encoding="utf-8")
        self.assertIn("#include \"board_config.h\"", source)
        self.assertIn("/* TODO:", source)
        self.assertIn("return -1;", source)
        self.assertIn("UART1_TX", source)

    def test_interface_purity(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        driver_build.main(["--workspace", str(ws)])
        for rel in ("interface/uart_api.h", "interface/spi_api.h", "interface/i2c_api.h"):
            header = (project / rel).read_text(encoding="utf-8")
            self.assertNotIn("hal.h", header.lower())

    def test_idempotent_without_force(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        driver_build.main(["--workspace", str(ws)])
        target = project / "bsp" / "bsp_uart.c"
        target.write_text("/* 手工标记 */", encoding="utf-8")
        rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "/* 手工标记 */")

    def test_missing_board_config_fails(self):
        ws = Path(tempfile.mkdtemp())
        out = ws / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "circuit_facts.json").write_text(json.dumps(FACTS), encoding="utf-8")
        rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)

    def test_missing_facts_fails(self):
        ws = Path(tempfile.mkdtemp())
        rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)


class NoiseAndRollbackTests(unittest.TestCase):
    def test_unhandled_roles_excludes_known_non_driver_roles(self):
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 0)
        # power/gpio 等已知角色不出现在 unhandled_roles
        buf = io.StringIO()
        with redirect_stdout(buf):
            driver_build.main(["--workspace", str(ws), "--force"])
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["details"]["unhandled_roles"], [])

    def test_unhandled_roles_lists_unknown_role(self):
        ws = Path(tempfile.mkdtemp())
        project = _prepare(ws)
        facts_path = ws / ".embedded-agent" / "schematic" / "circuit_facts.json"
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        facts["pins"].append(
            {"designator": "U1", "pin": "20", "pin_name": "PX0", "pin_type": "IO",
             "net": "MYSTERY", "role": "foo_bar", "status": "derived",
             "derivation": [], "refutable_by": "", "note": ""})
        facts_path.write_text(json.dumps(facts), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            driver_build.main(["--workspace", str(ws)])
        payload = json.loads(buf.getvalue())
        self.assertIn("foo_bar", payload["details"]["unhandled_roles"])

    def test_rollback_on_generation_failure(self):
        from unittest import mock
        ws = Path(tempfile.mkdtemp())
        _prepare(ws)
        # 加第二个设备（spi）保证有两轮生成
        facts_path = ws / ".embedded-agent" / "schematic" / "circuit_facts.json"
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        facts["pins"].append(
            {"designator": "U1", "pin": "12", "pin_name": "PB13", "pin_type": "IO",
             "net": "SPI2_SCK", "role": "spi", "status": "guessed",
             "derivation": [], "refutable_by": "", "note": ""})
        facts_path.write_text(json.dumps(facts), encoding="utf-8")

        original = driver_build._interface_header
        state = {"n": 0}

        def flaky(device, pins):
            state["n"] += 1
            if state["n"] == 2:
                raise RuntimeError("模拟生成故障")
            return original(device, pins)

        with mock.patch.object(driver_build, "_interface_header", side_effect=flaky):
            rc = driver_build.main(["--workspace", str(ws)])
        self.assertEqual(rc, 1)
        for rel in ("interface/uart_api.h", "bsp/bsp_uart.c"):
            self.assertFalse((ws / "firmware" / rel).is_file(), f"{rel} 应已回滚")
        state_entry = json.loads((ws / ".embedded-agent" / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state_entry["b2-driver"]["build_status"], "failed")


if __name__ == "__main__":
    unittest.main()
