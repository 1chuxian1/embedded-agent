"""前置体检 / init / build 拦截的回归测试（全部使用临时目录，不碰真实工程与工具链）。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "w1-workflow" / "scripts"))

import workflow_init as wi  # noqa: E402
import workflow_preflight as pf  # noqa: E402
import workflow_run as workflow  # noqa: E402


def discovery(*, keil=False, aw313=True) -> dict:
    return {
        "c1-keil": ["K/proj.uvprojx"] if keil else [],
        "c1-gcc": [],
        "c1-eide": [],
        "c1-aw313": ["S"] if aw313 else [],
    }


def make_aw313_sdk(root: Path) -> None:
    sdk = root / "fw-sdk"
    (sdk / "tools" / "utils").mkdir(parents=True)
    (sdk / "apps" / "app" / "post_build" / "bd47").mkdir(parents=True)
    (sdk / "Makefile").write_text("all:\n", encoding="utf-8")
    (sdk / "tools" / "utils" / "make.exe").write_text("x", encoding="utf-8")


def make_skill(skills_root: Path, name: str, config: dict | None = None) -> Path:
    folder = skills_root / name
    folder.mkdir(parents=True, exist_ok=True)
    if config is not None:
        (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
    return folder


def blocking_report() -> dict:
    return {
        "status": "config_required",
        "summary": "前置体检发现 1 项配置缺失，请补齐后重跑",
        "action": "build",
        "backends": {"build": "c1-keil", "flash": "", "debug": ""},
        "missing": [{"skill": "c1-keil", "key": "uv4_exe", "kind": "tool_exe",
                     "question": "Keil MDK 的 UV4.exe 完整路径？", "reason": "未命中"}],
        "warnings": [],
        "auto": {"project": {}, "tools": {}, "build_backend": "c1-keil", "flash_backend": ""},
        "next_actions": ["按 missing[].question 逐项询问开发者"],
    }


class PreflightTests(unittest.TestCase):
    def test_aw313_zero_config_build_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(), action="build",
                              skills_root=Path(tmp) / "skills")
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["backends"]["build"], "c1-aw313")
        self.assertEqual(report["missing"], [])

    def test_aw313_build_flash_infers_jieli_isd(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(), action="build-flash",
                              skills_root=Path(tmp) / "skills")
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["backends"]["flash"], "c2-jieli-isd")

    def test_build_does_not_check_flash_backend(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(), action="build",
                              flash_backend="c2-jlink", skills_root=Path(tmp) / "skills")
        self.assertEqual(report["backends"]["flash"], "")
        self.assertFalse(any(m["key"] == "device" for m in report["missing"]))

    def test_missing_uv4_exe_reported_with_question(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            make_skill(skills, "c1-keil", {"uv4_exe": "X:/absent/UV4.exe"})
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(keil=True, aw313=False), action="build",
                              build_backend="c1-keil", skills_root=skills)
        item = next(m for m in report["missing"] if m["key"] == "uv4_exe")
        self.assertEqual(item["kind"], "tool_exe")
        self.assertIn("UV4.exe", item["question"])
        self.assertIn("c1-keil/config.json", item["target_file"])

    def test_chip_param_never_guessed(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            folder = make_skill(skills, "c2-jlink")
            (folder / "JLink.exe").write_text("x", encoding="utf-8")
            make_skill(skills, "c2-jlink", {"exe": str(folder / "JLink.exe")})
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(), action="build-flash",
                              flash_backend="c2-jlink", skills_root=skills)
        item = next(m for m in report["missing"] if m["key"] == "device")
        self.assertEqual(item["kind"], "chip_param")
        self.assertFalse(any(m["key"] == "exe" for m in report["missing"]))

    def test_suspicious_jlink_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            make_skill(skills, "c2-jlink")
            with mock.patch.object(pf.shutil, "which", return_value=r"C:\Program Files\Java\jdk-21\bin\JLink.exe"):
                report = pf.check(workspace=Path(tmp), full_config={}, state={},
                                  discovery=discovery(), action="build-flash",
                                  flash_backend="c2-jlink", skills_root=skills)
        self.assertTrue(any(w["skill"] == "c2-jlink" and "疑似" in w["message"] for w in report["warnings"]))
        self.assertNotIn("c2-jlink", report["auto"]["tools"])
        self.assertTrue(any(m["skill"] == "c2-jlink" and m["key"] == "exe" for m in report["missing"]))

    def test_multiple_build_backends_need_choice(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pf.check(workspace=Path(tmp), full_config={}, state={},
                              discovery=discovery(keil=True), action="build",
                              skills_root=Path(tmp) / "skills")
        item = next(m for m in report["missing"] if m["kind"] == "backend_choice")
        self.assertEqual(item["key"], "preferred_build")
        self.assertEqual(item["candidates"], ["c1-keil", "c1-aw313"])


class InitTests(unittest.TestCase):
    def test_dry_run_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            result = wi.init_workspace(workspace=root, dry_run=True, skills_root=root / "skills")
            self.assertFalse((root / ".embedded-agent").exists())
            self.assertEqual(result["details"]["written_files"], [])
            self.assertTrue(result["details"]["config_complete"])

    def test_writes_preferred_backends_and_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            result = wi.init_workspace(workspace=root, skills_root=root / "skills")
            cfg = json.loads((root / ".embedded-agent" / "config.json").read_text(encoding="utf-8"))
            self.assertEqual(cfg["w1-workflow"]["preferred_build"], "c1-aw313")
            self.assertEqual(cfg["w1-workflow"]["preferred_flash"], "c2-jieli-isd")
            self.assertEqual(cfg["c1-aw313"]["project"], "fw-sdk")
            self.assertEqual(len(result["details"]["written_files"]), 1)

    def test_never_overwrites_existing_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            target = root / ".embedded-agent" / "config.json"
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps({"w1-workflow": {"preferred_build": "c1-gcc"}}), encoding="utf-8")
            wi.init_workspace(workspace=root, skills_root=root / "skills")
            cfg = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(cfg["w1-workflow"]["preferred_build"], "c1-gcc")
            self.assertEqual(cfg["w1-workflow"]["preferred_flash"], "c2-jieli-isd")

    def test_writes_verified_tool_path_to_skill_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            skills = root / "skills"
            keil = make_skill(skills, "c1-keil")
            fake_uv4 = keil / "UV4.exe"
            fake_uv4.write_text("x", encoding="utf-8")
            with mock.patch.object(pf.shutil, "which", return_value=str(fake_uv4)):
                result = wi.init_workspace(workspace=root, build_backend="c1-keil", skills_root=skills)
            config_file = skills / "c1-keil" / "config.json"
            cfg = json.loads(config_file.read_text(encoding="utf-8"))
            self.assertEqual(cfg["uv4_exe"], str(fake_uv4))
            self.assertIn(str(config_file), result["details"]["written_files"])

    def test_suspicious_tool_path_not_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            skills = root / "skills"
            make_skill(skills, "c2-jlink")
            with mock.patch.object(pf.shutil, "which", return_value=r"C:\Program Files\Java\jdk-21\bin\JLink.exe"):
                wi.init_workspace(workspace=root, flash_backend="c2-jlink", skills_root=skills)
            config_file = skills / "c2-jlink" / "config.json"
            if config_file.exists():
                self.assertNotIn("exe", json.loads(config_file.read_text(encoding="utf-8")))

    def test_init_reports_remaining_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_aw313_sdk(root)
            skills = root / "skills"
            folder = make_skill(skills, "c2-jlink")
            (folder / "JLink.exe").write_text("x", encoding="utf-8")
            make_skill(skills, "c2-jlink", {"exe": str(folder / "JLink.exe")})
            result = wi.init_workspace(workspace=root, flash_backend="c2-jlink", skills_root=skills)
        self.assertTrue(any(m["key"] == "device" for m in result["details"]["missing"]))
        self.assertFalse(result["details"]["config_complete"])


class WorkflowRunInterceptTests(unittest.TestCase):
    def test_build_blocked_with_config_required(self):
        with mock.patch.object(workflow, "preflight_check", return_value=blocking_report()) as probe:
            captured = {}
            with tempfile.TemporaryDirectory() as tmp:
                with mock.patch.object(sys, "argv", ["workflow_run.py", "build", "--workspace", tmp, "--json"]), \
                     mock.patch.object(workflow, "output_json", side_effect=lambda data: captured.update(data)):
                    workflow.main()
            self.assertTrue(probe.called)
        self.assertEqual(captured["error"]["code"], "config_required")
        self.assertEqual(captured["details"]["missing"][0]["key"], "uv4_exe")
        self.assertTrue(captured["next_actions"])

    def test_no_preflight_skips_check(self):
        with mock.patch.object(workflow, "preflight_check", return_value=blocking_report()) as probe, \
             mock.patch.object(workflow, "build_project", return_value={"status": "ok"}), \
             mock.patch.object(workflow, "output_json", side_effect=lambda data: None):
            with tempfile.TemporaryDirectory() as tmp:
                with mock.patch.object(sys, "argv", ["workflow_run.py", "build", "--workspace", tmp,
                                                     "--no-preflight", "--json"]):
                    workflow.main()
        self.assertFalse(probe.called)

    def test_diagnose_is_not_intercepted(self):
        with mock.patch.object(workflow, "preflight_check", return_value=blocking_report()) as probe, \
             mock.patch.object(workflow, "output_json", side_effect=lambda data: None):
            with tempfile.TemporaryDirectory() as tmp:
                with mock.patch.object(sys, "argv", ["workflow_run.py", "diagnose", "--workspace", tmp, "--json"]):
                    workflow.main()
        self.assertFalse(probe.called)


if __name__ == "__main__":
    unittest.main()
