import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import workflow_run  # noqa: E402
import workflow_run


def _make_workspace() -> str:
    ws = tempfile.mkdtemp()
    os.makedirs(os.path.join(ws, ".embedded-agent", "schematic"), exist_ok=True)
    with open(os.path.join(ws, ".embedded-agent", "schematic", "chip_pins.json"), "w", encoding="utf-8") as f:
        json.dump({"designator": "U1", "pins": [{"pin": "1", "name": "VDD"}]}, f)
    return ws


class VerifyHardwareTests(unittest.TestCase):
    def test_missing_chip_pins_fails_early(self):
        ws = tempfile.mkdtemp()
        result = workflow_run.verify_hardware(Path(ws))
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "missing_chip_pins")
        with patch.object(workflow_run, "run_json") as mocked:
            mocked.assert_not_called()

    def test_chain_stops_on_first_failure(self):
        ws = _make_workspace()
        results = [
            {"status": "ok", "summary": "a1 done"},
            {"status": "error", "summary": "a2 failed", "error": {"code": "x", "message": "缺少网表"}},
        ]
        with patch.object(workflow_run, "run_json", side_effect=results):
            result = workflow_run.verify_hardware(Path(ws))
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "a2-circuit_failed")
        self.assertEqual(len(result["details"]["steps"]), 2)

    def test_full_chain_success(self):
        ws = _make_workspace()
        results = [{"status": "ok", "summary": f"step{i}"} for i in range(5)]
        with patch.object(workflow_run, "run_json", side_effect=results):
            result = workflow_run.verify_hardware(Path(ws))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["details"]["steps"]), 5)
        self.assertTrue(result["details"]["board_yaml"].endswith("board.yaml"))


class GenerateFirmwareTests(unittest.TestCase):
    def test_missing_circuit_facts_fails_early(self):
        ws = tempfile.mkdtemp()
        result = workflow_run.generate_firmware(Path(ws))
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "missing_circuit_facts")

    def test_chain_stops_on_first_failure(self):
        ws = _make_workspace()
        (Path(ws) / ".embedded-agent" / "schematic" / "circuit_facts.json").write_text("{}", encoding="utf-8")
        results = [
            {"status": "ok", "summary": "b1 done"},
            {"status": "error", "summary": "b2 failed", "error": {"code": "x", "message": "缺 board_config.h"}},
        ]
        with patch.object(workflow_run, "run_json", side_effect=results):
            result = workflow_run.generate_firmware(Path(ws))
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "b2-driver_failed")
        self.assertEqual(len(result["details"]["steps"]), 2)

    def test_full_chain_success(self):
        ws = _make_workspace()
        (Path(ws) / ".embedded-agent" / "schematic" / "circuit_facts.json").write_text("{}", encoding="utf-8")
        results = [{"status": "ok", "summary": f"step{i}"} for i in range(3)]
        with patch.object(workflow_run, "run_json", side_effect=results):
            result = workflow_run.generate_firmware(Path(ws))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["details"]["steps"]), 3)
        self.assertTrue(result["details"]["project_dir"].endswith("firmware"))


class GenerateFirmwareCompileTests(unittest.TestCase):
    """generate-firmware 的 --compile 开关：b3 步骤必须带上 --compile 参数。"""

    @staticmethod
    def _workspace_with_facts() -> tempfile.TemporaryDirectory:
        """generate_firmware 有前置检查，临时工作区需先放好 circuit_facts.json。"""
        td = tempfile.TemporaryDirectory()
        facts = Path(td.name) / ".embedded-agent" / "schematic"
        facts.mkdir(parents=True)
        (facts / "circuit_facts.json").write_text("{}", encoding="utf-8")
        return td

    def test_compile_flag_passes_to_b3(self):
        from unittest import mock
        with self._workspace_with_facts() as td, \
             mock.patch.object(workflow_run, "run_json") as fake_run, \
             mock.patch.object(workflow_run, "skill_script",
                               side_effect=lambda s, x: f"/fake/{s}/{x}"):
            fake_run.side_effect = [
                {"status": "ok", "summary": "骨架"}, {"status": "ok", "summary": "驱动"},
                {"status": "ok", "summary": "校验通过；编译联调: ok"},
            ]
            result = workflow_run.generate_firmware(Path(td), compile_flag=True)
        self.assertEqual(result["status"], "ok")
        b3_cmd = fake_run.call_args_list[2][0][0]
        self.assertIn("--compile", b3_cmd)
        self.assertIn("含编译联调", result["summary"])

    def test_without_compile_flag_b3_has_no_compile(self):
        from unittest import mock
        with self._workspace_with_facts() as td, \
             mock.patch.object(workflow_run, "run_json") as fake_run, \
             mock.patch.object(workflow_run, "skill_script",
                               side_effect=lambda s, x: f"/fake/{s}/{x}"):
            fake_run.side_effect = [
                {"status": "ok", "summary": "骨架"}, {"status": "ok", "summary": "驱动"},
                {"status": "ok", "summary": "校验通过"},
            ]
            result = workflow_run.generate_firmware(Path(td))
        b3_cmd = fake_run.call_args_list[2][0][0]
        self.assertNotIn("--compile", b3_cmd)


if __name__ == "__main__":
    unittest.main()
