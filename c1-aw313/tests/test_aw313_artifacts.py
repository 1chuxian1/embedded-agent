"""c1-aw313 纯逻辑单元测试（不依赖真实 SDK 与工具链）。"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import aw313_artifacts as artifacts  # noqa: E402
import aw313_build as build  # noqa: E402
import aw313_project as project  # noqa: E402


class BuildCommandTests(unittest.TestCase):
    def test_build_skips_post_build(self):
        self.assertEqual(
            build.make_command("build", "make.exe", "aw31n_transfer", 8),
            ["make.exe", "-j8", "RUN_POST_SCRIPT=true.exe", "aw31n_transfer"],
        )

    def test_clean_uses_clean_target(self):
        self.assertEqual(
            build.make_command("clean", "make.exe", "aw31n_transfer", 8),
            ["make.exe", "clean_aw31n_transfer"],
        )

    def test_rebuild_runs_clean_then_build(self):
        self.assertEqual(
            build.build_commands("rebuild", "make.exe", "aw31n_transfer", 8),
            [
                ["make.exe", "clean_aw31n_transfer"],
                ["make.exe", "-j8", "RUN_POST_SCRIPT=true.exe", "aw31n_transfer"],
            ],
        )

    def test_build_does_not_clean(self):
        self.assertEqual(
            build.build_commands("build", "make.exe", "aw31n_transfer", 8),
            [["make.exe", "-j8", "RUN_POST_SCRIPT=true.exe", "aw31n_transfer"]],
        )


class LogParseTests(unittest.TestCase):
    def test_errors_warnings_and_stages(self):
        text = "\n".join([
            "+PRE-BUILD",
            "main.c:12:5: error: undefined symbol foo",
            "main.c:20:1: warning: unused variable",
            "+LINK ../../../../../apps/app/post_build/bd47/sdk.elf",
            "+POST-BUILD",
            "true.exe sdk",
        ])
        parsed = artifacts.parse_build_log(text)
        self.assertEqual(parsed["errors"], 1)
        self.assertEqual(parsed["warnings"], 1)
        self.assertIn("undefined symbol", parsed["first_error"])
        self.assertTrue(any("+LINK" in line for line in parsed["stages"]))
        self.assertGreater(parsed["compiled"], 0)
        self.assertFalse(parsed["no_work"])

    def test_nothing_to_be_done(self):
        parsed = artifacts.parse_build_log("make: Nothing to be done for 'all'.\n")
        self.assertTrue(parsed["no_work"])
        self.assertEqual(parsed["errors"], 0)

    def test_incremental_build_without_link_is_no_work(self):
        """pre_build 是 .PHONY，增量构建日志只有 PRE/POST-BUILD，不能误判产物过期。"""
        text = "\n".join([
            "make -C apps/demo/transfer/board/bd47 -f Makefile",
            "make[1]: Entering directory 'bd47'",
            "+PRE-BUILD",
            "+POST-BUILD",
            "make[1]: Leaving directory 'bd47'",
        ])
        parsed = artifacts.parse_build_log(text)
        self.assertEqual(parsed["compiled"], 0)
        self.assertTrue(parsed["no_work"])
        self.assertEqual(parsed["errors"], 0)


class ArtifactTests(unittest.TestCase):
    def test_missing_core_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = artifacts.artifact_snapshot(Path(tmp))
            self.assertFalse(snapshot["ok"])
            self.assertIn("sdk.elf", snapshot["missing"])

    def test_core_artifacts_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in artifacts.CORE_ARTIFACTS:
                (root / name).write_text("x", encoding="utf-8")
            snapshot = artifacts.artifact_snapshot(root)
            self.assertTrue(snapshot["ok"], snapshot)
            self.assertEqual(snapshot["missing"], [])

    def test_size_report_marks_stale_app_bin(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sdk.elf").write_text("elf", encoding="utf-8")
            (root / "app.bin").write_text("old", encoding="utf-8")
            os.utime(root / "app.bin", (1, 1))
            report = artifacts.size_report(root, "")
            self.assertTrue(report["app_bin_stale"])
            self.assertIn("c2-jieli-isd", report["app_bin_note"])
            self.assertEqual(report["sections"]["error"], "objdump_not_found")


class ProjectDiscoveryTests(unittest.TestCase):
    def test_looks_like_sdk(self):
        with tempfile.TemporaryDirectory() as tmp:
            sdk = Path(tmp) / "sdk"
            (sdk / "tools" / "utils").mkdir(parents=True)
            (sdk / "apps" / "app" / "post_build" / "bd47").mkdir(parents=True)
            (sdk / "Makefile").write_text("all:\n", encoding="utf-8")
            (sdk / "tools" / "utils" / "make.exe").write_text("x", encoding="utf-8")
            (sdk / "apps" / "app" / "post_build" / "bd47" / "isd_config.ini").write_text("[X]\n", encoding="utf-8")
            self.assertTrue(project.looks_like_sdk(sdk))
            self.assertEqual(project.scan_sdk_roots(Path(tmp)), [str(sdk.resolve())])

    def test_list_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Makefile").write_text(
                ".PHONY: all clean aw31n_transfer aw31n_hid\n"
                "all: aw31n_transfer aw31n_hid\n"
                "aw31n_transfer:\n\tmake -C x\n"
                "aw31n_hid:\n\tmake -C y\n"
                "clean_aw31n_transfer:\n\trm x\n",
                encoding="utf-8",
            )
            self.assertEqual(project.list_targets(root), ["aw31n_transfer", "aw31n_hid"])


class PackageCommandTests(unittest.TestCase):
    """download.bat 里「生成镜像」和「烧录」混在一起，只回放前者。"""

    BAT = (
        "set ELF_NAME=%1%\n"
        "cd /d %~dp0\n"
        "set OBJDUMP=C:\\JL\\pi32\\bin\\llvm-objdump.exe\n"
        "set OBJCOPY=C:\\JL\\pi32\\bin\\llvm-objcopy.exe\n"
        "%OBJDUMP% -d -print-imm-hex -print-dbg %ELF_NAME%.elf > %ELF_NAME%.lst\n"
        "%OBJCOPY% -O binary -j .app_code %ELF_NAME%.elf %ELF_NAME%.bin\n"
        "copy /b %ELF_NAME%.bin+data.bin app.bin\n"
        "isd_download.exe -tonorflash -dev bd47 -key demo.key\n"
        "ufw_maker.exe -fw_to_ufw jl_isd.fw\n"
        "del jl_isd.ufw\n"
    )

    def test_only_image_commands_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(self.BAT.encode("gbk"))
            commands = artifacts.package_commands(root, "sdk")
            self.assertEqual(len(commands), 3)
            self.assertTrue(commands[0].startswith("C:\\JL\\pi32\\bin\\llvm-objdump.exe -d"))
            self.assertIn("sdk.lst", commands[0])
            self.assertIn("-j .app_code", commands[1])
            self.assertIn("app.bin", commands[2])
            joined = " ".join(commands).lower()
            self.assertNotIn("isd_download", joined)
            self.assertNotIn("ufw_maker", joined)

    def test_missing_bat_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(artifacts.package_commands(Path(tmp), "sdk"), [])

    def test_unresolved_variable_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_text(
                "copy /b %UNKNOWN% app.bin\ncopy /b a.bin+b.bin app.bin\n", encoding="utf-8"
            )
            commands = artifacts.package_commands(root, "sdk")
            self.assertEqual(commands, ["copy /b a.bin+b.bin app.bin"])


class FirmwareCommandTests(unittest.TestCase):
    """jl_isd.fw 只能由 isd_download 产出，用 -wait 0 走离线打包。"""

    BAT = (
        "set ELF_NAME=%1%\n"
        "%OBJCOPY% -O binary -j .app_code %ELF_NAME%.elf %ELF_NAME%.bin\n"
        "//isd_download.exe -dev bd47 -key old.key\n"
        "isd_download.exe -tonorflash -dev bd47 -div8 -wait 300 -app app.bin -key demo.key\n"
        "ufw_maker.exe -fw_to_ufw jl_isd.fw\n"
        "copy jl_isd.ufw update.ufw\n"
        "del jl_isd.ufw\n"
        "ping /n 2 127.1 > null\n"
    )

    def test_wait_is_zeroed_and_pack_lines_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(self.BAT.encode("gbk"))
            commands = artifacts.firmware_commands(root)
            self.assertEqual(len(commands), 4)
            self.assertIn("-wait 0", commands[0])
            self.assertNotIn("-wait 300", commands[0])
            self.assertTrue(commands[1].startswith("ufw_maker.exe"))
            self.assertTrue(commands[2].startswith("copy jl_isd.ufw"))
            self.assertTrue(commands[3].startswith("del jl_isd.ufw"))
            self.assertFalse(any("objcopy" in line.lower() for line in commands))
            self.assertFalse(any("old.key" in line for line in commands))

    def test_masked_commands_hide_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(self.BAT.encode("gbk"))
            masked = [artifacts.mask_key_names(line) for line in artifacts.firmware_commands(root)]
            self.assertNotIn("demo.key", " ".join(masked))
            self.assertIn(artifacts.KEY_PLACEHOLDER, masked[0])

    def test_missing_bat_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(artifacts.firmware_commands(Path(tmp)), [])


class ToolEnvTests(unittest.TestCase):
    """Git Bash 注入 NoDefaultCurrentDirectoryInExePath 后，cmd 不再搜当前目录，
    download.bat 里裸文件名调用的 isd_download.exe / ufw_maker.exe 会报「不是内部或外部命令」。
    """

    def test_blocker_removed_from_inherited_env(self):
        with mock.patch.dict(os.environ, {"NoDefaultCurrentDirectoryInExePath": "1"}):
            env = artifacts.tool_env()
        self.assertNotIn("NoDefaultCurrentDirectoryInExePath", env)

    def test_case_insensitive_and_keeps_other_vars(self):
        env = artifacts.tool_env({"nodefaultcurrentdirectoryinexepath": "1", "PATH": "x"})
        self.assertEqual(list(env), ["PATH"])
        self.assertEqual(env["PATH"], "x")

    def test_run_cmd_passes_sanitized_env(self):
        captured = {}

        def fake_run(cmd, **kwargs):
            captured.update(kwargs)
            return mock.Mock(returncode=0, stdout="", stderr="")

        with mock.patch.object(artifacts.subprocess, "run", side_effect=fake_run), \
                mock.patch.dict(os.environ, {"NoDefaultCurrentDirectoryInExePath": "1"}):
            artifacts._run_cmd("isd_download.exe -tonorflash", Path("."), 5)
        self.assertNotIn("NoDefaultCurrentDirectoryInExePath", captured["env"])


if __name__ == "__main__":
    unittest.main()
