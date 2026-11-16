"""w1-workflow 接入 AW313 后端的编排测试（mock 子进程，不编译不烧录）。"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "w1-workflow" / "scripts"))

import workflow_run as workflow  # noqa: E402


class DiscoveryTests(unittest.TestCase):
    def test_discovers_aw313_makefile_sdk(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sdk = root / "fw-sdk"
            (sdk / "tools" / "utils").mkdir(parents=True)
            (sdk / "apps" / "app" / "post_build" / "bd47").mkdir(parents=True)
            (sdk / "Makefile").write_text("all:\n", encoding="utf-8")
            (sdk / "tools" / "utils" / "make.exe").write_text("x", encoding="utf-8")
            discovery = workflow.discover_projects(root)
            self.assertEqual(discovery["c1-aw313"], [str(sdk.resolve())])
            self.assertEqual(discovery["c1-keil"], [])

    def test_single_aw313_backend_selected(self):
        discovery = {"c1-keil": [], "c1-gcc": [], "c1-eide": [], "c1-aw313": ["P"]}
        backend, error = workflow.select_build_backend({}, discovery, None)
        self.assertIsNone(error)
        self.assertEqual(backend, "c1-aw313")

    def test_multiple_backends_need_explicit_choice(self):
        discovery = {"c1-keil": ["K"], "c1-gcc": [], "c1-eide": [], "c1-aw313": ["P"]}
        backend, error = workflow.select_build_backend({}, discovery, None)
        self.assertIsNone(backend)
        self.assertEqual(error["code"], "multiple_build_backends")
        self.assertEqual(error["candidates"], ["c1-keil", "c1-aw313"])


class CommandTests(unittest.TestCase):
    def test_build_invokes_aw313_build(self):
        full_config = {"c1-aw313": {"project": "P", "target": "aw31n_transfer"}}
        discovery = {"c1-aw313": ["P"]}
        with mock.patch.object(workflow, "run_json", return_value={"status": "ok"}) as run:
            result = workflow.build_project(Path("WS"), full_config, discovery, "c1-aw313")
        cmd = run.call_args[0][0]
        self.assertTrue(any("aw313_build.py" in part for part in cmd))
        self.assertIn("build", cmd)
        self.assertIn("P", cmd)
        self.assertIn("--target", cmd)
        self.assertEqual(result["details"]["backend"], "c1-aw313")

    def test_flash_invokes_isd_flash_with_last_build_file(self):
        state = {"last_build": {"backend": "c1-aw313", "status": "ok", "flash_file": "WS/sdk.elf"}}
        with mock.patch.object(workflow, "run_json", return_value={"status": "ok"}) as run:
            result = workflow.flash_project(Path("WS"), {"w1-workflow": {}}, state, "c2-jieli-isd")
        cmd = run.call_args[0][0]
        self.assertTrue(any("isd_flash.py" in part for part in cmd))
        self.assertIn("WS/sdk.elf", cmd)
        self.assertIn("flash", cmd)
        self.assertEqual(result["details"]["backend"], "c2-jieli-isd")

    def test_isd_ready_after_aw313_build(self):
        state = {"last_build": {"backend": "c1-aw313"}}
        self.assertTrue(workflow._is_jieli_isd_ready({}, state))
        self.assertFalse(workflow._is_jieli_isd_ready({}, {}))
        self.assertTrue(workflow._is_jieli_isd_ready({"c2-jieli-isd": {"post_build_dir": "P"}}, {}))

    def test_debug_rejects_isd_backend(self):
        result = workflow.debug_project(Path("WS"), {}, {}, "c2-jieli-isd")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "unsupported_backend")

    def test_observe_rejects_isd_backend(self):
        result = workflow.observe_project(Path("WS"), {}, "c2-jieli-isd")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "unsupported_backend")


if __name__ == "__main__":
    unittest.main()
