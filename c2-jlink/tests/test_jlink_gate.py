import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import jlink_exec  # noqa: E402
from jlink_runtime import check_artifact_fresh  # noqa: E402


INFO_OUTPUT = """Firmware: J-Link V11 compiled Jan 1 2025
S/N: 123456789
VTref=3.300V
Device "STM32F103C8" selected.
"""


def _write_state(ws: Path, last_build: dict) -> None:
    state_dir = ws / ".embedded-agent"
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "state.json").write_text(json.dumps({"last_build": last_build}), encoding="utf-8")


def _touch(path: Path, mtime: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x", encoding="utf-8")
    os.utime(path, (mtime, mtime))


class OperationModeGateTests(unittest.TestCase):
    def test_irreversible_actions_blocked_when_mode3(self):
        for action in ("flash", "write-mem", "reset"):
            gate = jlink_exec.operation_mode_gate(action, 3, False)
            self.assertIsNotNone(gate, action)
            self.assertEqual(gate["status"], "needs_confirm")
            self.assertEqual(gate["error"]["code"], "confirmation_required")

    def test_force_and_readonly_and_default_mode_pass(self):
        self.assertIsNone(jlink_exec.operation_mode_gate("flash", 3, True))
        self.assertIsNone(jlink_exec.operation_mode_gate("info", 3, False))
        self.assertIsNone(jlink_exec.operation_mode_gate("flash", 1, False))


class FlashPrecheckTests(unittest.TestCase):
    def test_probe_absent_reports_present_false(self):
        failed = {"status": "error", "action": "info", "error": {"code": "no_jlink_found", "message": "未检测到 J-Link 探针"}}
        with mock.patch.object(jlink_exec, "run_jlink", return_value=failed) as info:
            result = jlink_exec.flash_precheck("JLink.exe", "STM32F103C8", "flash", "SWD", "4000", "")
        info.assert_called_once()
        self.assertFalse(result["ok"])
        self.assertFalse(result["probe"]["present"])
        self.assertEqual(result["error"]["code"], "probe_check_failed")
        self.assertEqual(result["error"]["probe_error"], "no_jlink_found")

    def test_probe_present_reports_serial_and_vtarget(self):
        ok = {"status": "ok", "details": {"serial_no": "123456789", "vtarget_v": 3.3}}
        with mock.patch.object(jlink_exec, "run_jlink", return_value=ok):
            result = jlink_exec.flash_precheck("JLink.exe", "STM32F103C8", "flash", "SWD", "4000", "")
        self.assertTrue(result["ok"])
        self.assertTrue(result["probe"]["present"])
        self.assertEqual(result["probe"]["serial_no"], "123456789")
        self.assertEqual(result["probe"]["vtarget_v"], 3.3)

    def test_non_flash_action_skips_precheck(self):
        with mock.patch.object(jlink_exec, "run_jlink") as info:
            result = jlink_exec.flash_precheck("JLink.exe", "STM32F103C8", "regs", "SWD", "4000", "")
        info.assert_not_called()
        self.assertTrue(result["ok"])


class FreshnessTests(unittest.TestCase):
    def test_source_newer_than_artifact_is_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            elf = ws / "fw" / "build" / "app.elf"
            elf.parent.mkdir(parents=True)
            elf.write_bytes(b"elf")
            now = time.time()
            os.utime(elf, (now - 100, now - 100))
            _touch(ws / "fw" / "app" / "main.c", now)
            stale = check_artifact_fresh(str(elf), str(ws), {"last_build": {"project": "fw"}})
        self.assertIsNotNone(stale)
        self.assertEqual(stale["code"], "stale_artifact")
        self.assertIn("main.c", stale["message"])

    def test_artifact_newer_than_source_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            now = time.time()
            _touch(ws / "fw" / "app" / "main.c", now - 100)
            elf = ws / "fw" / "build" / "app.elf"
            elf.parent.mkdir(parents=True)
            elf.write_bytes(b"elf")
            os.utime(elf, (now, now))
            _write_state(ws, {"project": "fw", "flash_file": "fw/build/app.elf", "timestamp": "2020-01-01T00:00:00+08:00"})
            self.assertIsNone(check_artifact_fresh(str(elf), str(ws), None))


class MainFlashGateTests(unittest.TestCase):
    def _argv(self, ws: str, exe: str, image: str, *extra: str) -> list[str]:
        return [
            "jlink_exec.py", "flash", "--workspace", ws, "--device", "STM32F103C8",
            "--exe", exe, "--file", image, "--json", *extra,
        ]

    def test_gate_stops_before_any_probe_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            exe = ws / "JLink.exe"
            exe.write_bytes(b"")
            image = ws / "app.elf"
            image.write_bytes(b"")
            with mock.patch.object(sys, "argv", self._argv(str(ws), str(exe), str(image))), \
                    mock.patch.object(jlink_exec, "load_local_config", return_value={"operation_mode": 3}), \
                    mock.patch.object(jlink_exec.subprocess, "run") as run, \
                    mock.patch.object(jlink_exec, "output_json") as output:
                with self.assertRaises(SystemExit) as exc:
                    jlink_exec.main()
            run.assert_not_called()
            payload = output.call_args[0][0]
        self.assertEqual(exc.exception.code, 0)
        self.assertEqual(payload["status"], "needs_confirm")
        self.assertEqual(payload["error"]["code"], "confirmation_required")

    def test_force_runs_precheck_and_reports_probe_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            exe = ws / "JLink.exe"
            exe.write_bytes(b"")
            image = ws / "app.elf"
            image.write_bytes(b"")
            failed = jlink_exec.subprocess.CompletedProcess([], 1, "No J-Link found", "")
            with mock.patch.object(sys, "argv", self._argv(str(ws), str(exe), str(image), "--force")), \
                    mock.patch.object(jlink_exec, "load_local_config", return_value={"operation_mode": 3}), \
                    mock.patch.object(jlink_exec.subprocess, "run", return_value=failed) as run, \
                    mock.patch.object(jlink_exec, "output_json") as output:
                with self.assertRaises(SystemExit) as exc:
                    jlink_exec.main()
            self.assertEqual(run.call_count, 1)
            payload = output.call_args[0][0]
        self.assertEqual(exc.exception.code, 1)
        self.assertEqual(payload["error"]["code"], "probe_check_failed")
        self.assertFalse(payload["details"]["probe"]["present"])

    def test_stale_image_blocks_before_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            exe = ws / "JLink.exe"
            exe.write_bytes(b"")
            now = time.time()
            _touch(ws / "fw" / "app" / "main.c", now)
            image = ws / "fw" / "build" / "app.elf"
            image.parent.mkdir(parents=True)
            image.write_bytes(b"elf")
            os.utime(image, (now - 100, now - 100))
            _write_state(ws, {"project": "fw", "flash_file": "fw/build/app.elf", "timestamp": "2020-01-01T00:00:00+08:00"})
            with mock.patch.object(sys, "argv", self._argv(str(ws), str(exe), str(image), "--force")), \
                    mock.patch.object(jlink_exec, "load_local_config", return_value={"operation_mode": 3}), \
                    mock.patch.object(jlink_exec.subprocess, "run") as run, \
                    mock.patch.object(jlink_exec, "output_json") as output:
                with self.assertRaises(SystemExit):
                    jlink_exec.main()
            run.assert_not_called()
            payload = output.call_args[0][0]
        self.assertEqual(payload["error"]["code"], "stale_artifact")


if __name__ == "__main__":
    unittest.main()
