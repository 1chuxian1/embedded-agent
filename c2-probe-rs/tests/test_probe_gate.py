import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import probe_rs_exec  # noqa: E402


class OperationModeGateTests(unittest.TestCase):
    def test_irreversible_actions_blocked_when_mode3(self):
        for action in ("flash", "erase", "reset", "write-mem"):
            self.assertIsNotNone(probe_rs_exec.operation_mode_gate(action, 3, False), action)

    def test_force_and_readonly_pass(self):
        self.assertIsNone(probe_rs_exec.operation_mode_gate("flash", 3, True))
        self.assertIsNone(probe_rs_exec.operation_mode_gate("info", 3, False))
        self.assertIsNone(probe_rs_exec.operation_mode_gate("flash", 1, False))


class FlashPrecheckTests(unittest.TestCase):
    def test_chip_mismatch_is_rejected(self):
        info = {"status": "ok", "details": {"chip": "STM32F407VG", "probe": "J-Link"}}
        with mock.patch.object(probe_rs_exec, "run_command", return_value=info):
            result = probe_rs_exec.flash_precheck(["probe-rs", "info"], "STM32F103C8")
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "chip_mismatch")
        self.assertFalse(result["probe"]["match"])

    def test_matching_chip_passes(self):
        info = {"status": "ok", "details": {"chip": "STM32F103C8", "probe": "J-Link"}}
        with mock.patch.object(probe_rs_exec, "run_command", return_value=info):
            result = probe_rs_exec.flash_precheck(["probe-rs", "info"], "STM32F103C8")
        self.assertTrue(result["ok"])
        self.assertTrue(result["probe"]["present"])
        self.assertTrue(result["probe"]["match"])

    def test_missing_chip_in_info_does_not_block(self):
        info = {"status": "ok", "details": {}}
        with mock.patch.object(probe_rs_exec, "run_command", return_value=info):
            result = probe_rs_exec.flash_precheck(["probe-rs", "info"], "STM32F103C8")
        self.assertTrue(result["ok"])
        self.assertNotIn("match", result["probe"])

    def test_info_failure_maps_to_probe_check_failed(self):
        failed = {"status": "error", "error": {"code": "no_probe_found", "message": "未检测到调试探针"}}
        with mock.patch.object(probe_rs_exec, "run_command", return_value=failed):
            result = probe_rs_exec.flash_precheck(["probe-rs", "info"], "STM32F103C8")
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "probe_check_failed")
        self.assertFalse(result["probe"]["present"])


class MainGateTests(unittest.TestCase):
    def test_mode3_flash_returns_needs_confirm_without_touching_hardware(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            cfg = ws / "config.json"
            cfg.write_text(json.dumps({"exe": "probe-rs", "operation_mode": 3}), encoding="utf-8")
            image = ws / "app.elf"
            image.write_bytes(b"elf")
            argv = [
                "probe_rs_exec.py", "flash", "--workspace", str(ws), "--config", str(cfg),
                "--exe", "probe-rs", "--chip", "STM32F103C8", "--file", str(image), "--json",
            ]
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(probe_rs_exec, "run_command") as run, \
                    mock.patch.object(probe_rs_exec, "output_json") as output:
                with self.assertRaises(SystemExit) as exc:
                    probe_rs_exec.main()
        run.assert_not_called()
        self.assertEqual(exc.exception.code, 0)
        payload = output.call_args[0][0]
        self.assertEqual(payload["status"], "needs_confirm")


if __name__ == "__main__":
    unittest.main()
