import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import openocd_run  # noqa: E402


class OperationModeGateTests(unittest.TestCase):
    def test_irreversible_actions_blocked_when_mode3(self):
        for action in ("flash", "erase", "reset", "reset-init", "raw"):
            gate = openocd_run.operation_mode_gate(action, 3, False)
            self.assertIsNotNone(gate, action)
            self.assertEqual(gate["action"], action)

    def test_force_and_readonly_pass(self):
        self.assertIsNone(openocd_run.operation_mode_gate("flash", 3, True))
        self.assertIsNone(openocd_run.operation_mode_gate("probe", 3, False))
        self.assertIsNone(openocd_run.operation_mode_gate("flash", 1, False))


class FlashPrecheckTests(unittest.TestCase):
    def test_probe_failure_maps_to_probe_check_failed(self):
        failed = {"status": "error", "error": {"code": "cannot_connect", "message": "无法连接目标"}}
        with mock.patch.object(openocd_run, "run_openocd", return_value=failed) as probe:
            result = openocd_run.flash_precheck("openocd", "", "interface/stlink.cfg", "target/stm32f1x.cfg", "", "", "")
        self.assertEqual(probe.call_args.kwargs["action"], "probe")
        self.assertFalse(result["ok"])
        self.assertFalse(result["probe"]["present"])
        self.assertEqual(result["error"]["code"], "probe_check_failed")
        self.assertEqual(result["error"]["probe_error"], "cannot_connect")

    def test_probe_success_includes_core(self):
        ok = {"status": "ok", "details": {"core": "Cortex-M3 r1p1", "jtag_tap": "STM32F1"}}
        with mock.patch.object(openocd_run, "run_openocd", return_value=ok):
            result = openocd_run.flash_precheck("openocd", "", "interface/stlink.cfg", "target/stm32f1x.cfg", "", "", "")
        self.assertTrue(result["ok"])
        self.assertTrue(result["probe"]["present"])
        self.assertEqual(result["probe"]["core"], "Cortex-M3 r1p1")


class MainGateTests(unittest.TestCase):
    def test_mode3_raw_returns_needs_confirm_without_running(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            cfg = ws / "config.json"
            cfg.write_text(json.dumps({"exe": "openocd", "operation_mode": 3}), encoding="utf-8")
            argv = [
                "openocd_run.py", "raw", "--workspace", str(ws), "--config", str(cfg),
                "--exe", "openocd", "--interface", "interface/stlink.cfg",
                "--target", "target/stm32f1x.cfg", "--command", "init", "--json",
            ]
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(openocd_run, "run_openocd") as run, \
                    mock.patch.object(openocd_run, "output_json") as output:
                with self.assertRaises(SystemExit) as exc:
                    openocd_run.main()
        run.assert_not_called()
        self.assertEqual(exc.exception.code, 0)
        payload = output.call_args[0][0]
        self.assertEqual(payload["status"], "needs_confirm")
        self.assertEqual(payload["error"]["code"], "confirmation_required")


if __name__ == "__main__":
    unittest.main()
