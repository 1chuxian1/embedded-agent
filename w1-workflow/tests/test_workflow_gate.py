"""build-flash 确认闸门与烧录前新鲜度校验的回归测试（mock 子进程）。"""
from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "w1-workflow" / "scripts"))

import workflow_run as workflow  # noqa: E402


def _write_state(ws: Path, state: dict) -> None:
    state_dir = ws / ".embedded-agent"
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "state.json").write_text(__import__("json").dumps(state), encoding="utf-8")


class BuildFlashGateTests(unittest.TestCase):
    def _run_main(self, ws: Path, *extra: str) -> dict:
        argv = ["workflow_run.py", "build-flash", "--workspace", str(ws), "--json", "--no-preflight", *extra]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(workflow, "output_json") as output:
            workflow.main()
        return output.call_args[0][0]

    def test_without_confirm_stops_after_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            build_ok = {"status": "ok", "summary": "build 成功", "details": {"backend": "c1-gcc", "elf_file": "fw.elf"}, "artifacts": {"elf_file": "fw.elf"}}
            size_ok = {"status": "ok", "flash_percent": 19.1, "ram_percent": 8.3, "exceeded": []}
            with mock.patch.object(workflow, "build_project", return_value=build_ok), \
                    mock.patch.object(workflow, "collect_build_size", return_value=size_ok), \
                    mock.patch.object(workflow, "flash_project") as flash:
                result = self._run_main(ws)
        flash.assert_not_called()
        self.assertEqual(result["status"], "needs_confirm")
        self.assertEqual(result["error"]["code"], "confirmation_required")
        self.assertEqual(result["details"]["size"]["flash_percent"], 19.1)
        self.assertTrue(result["details"]["requires_confirm"])

    def test_with_confirm_calls_flash_with_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            build_ok = {"status": "ok", "summary": "build 成功", "details": {"backend": "c1-gcc", "elf_file": "fw.elf"}}
            flash_ok = {"status": "ok", "summary": "flash 成功", "details": {"backend": "c2-jlink"}}
            with mock.patch.object(workflow, "build_project", return_value=build_ok), \
                    mock.patch.object(workflow, "collect_build_size", return_value={"status": "ok"}), \
                    mock.patch.object(workflow, "flash_project", return_value=flash_ok) as flash:
                result = self._run_main(ws, "--confirm")
        self.assertTrue(flash.call_args.kwargs.get("confirm"))
        self.assertEqual(result["status"], "ok")

    def test_build_failure_does_not_reach_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            build_fail = {"status": "error", "summary": "构建失败", "error": {"code": "build_failed", "message": "构建失败"}}
            with mock.patch.object(workflow, "build_project", return_value=build_fail), \
                    mock.patch.object(workflow, "flash_project") as flash:
                result = self._run_main(ws)
        flash.assert_not_called()
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "build_failed")


class FlashFreshnessTests(unittest.TestCase):
    def test_stale_artifact_rejected_before_spawning_flash(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            now = time.time()
            src = ws / "fw" / "app" / "main.c"
            src.parent.mkdir(parents=True)
            src.write_text("x", encoding="utf-8")
            os.utime(src, (now, now))
            elf = ws / "fw" / "build" / "app.elf"
            elf.parent.mkdir(parents=True)
            elf.write_bytes(b"elf")
            os.utime(elf, (now - 100, now - 100))
            state = {"last_build": {"project": "fw", "flash_file": "fw/build/app.elf", "timestamp": "2020-01-01T00:00:00+08:00"}}
            full_config = {"w1-workflow": {"preferred_flash": "c2-jlink"}, "c2-jlink": {"device": "STM32F103C8"}}
            with mock.patch.object(workflow, "run_json") as run:
                result = workflow.flash_project(ws, full_config, state, "c2-jlink")
        run.assert_not_called()
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "stale_artifact")

    def test_confirm_passes_force_to_flash_backend(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            elf = ws / "app.elf"
            elf.write_bytes(b"elf")
            state = {"last_build": {"flash_file": str(elf)}}
            full_config = {"w1-workflow": {"preferred_flash": "c2-jlink"}, "c2-jlink": {"device": "STM32F103C8"}}
            with mock.patch.object(workflow, "run_json", return_value={"status": "ok"}) as run:
                result = workflow.flash_project(ws, full_config, state, "c2-jlink", confirm=True)
        cmd = run.call_args[0][0]
        self.assertIn("--force", cmd)
        self.assertEqual(result["status"], "ok")


if __name__ == "__main__":
    unittest.main()
