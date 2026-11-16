"""c2-jieli-isd 纯逻辑单元测试（不接触硬件、不执行 download.bat）。"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import isd_flash as flash  # noqa: E402


def _populate(root: Path) -> None:
    (root / "download.bat").write_text(
        "set ELF_NAME=%1%\n"
        "isd_download.exe -tonorflash -dev bd47 -wait 300 -app app.bin -key demo.key\n"
        "ufw_maker.exe -fw_to_ufw jl_isd.fw\n",
        encoding="utf-8",
    )
    for name in ("isd_download.exe", "ufw_maker.exe", "isd_config.ini", "sdk.elf", "demo.key"):
        (root / name).write_text("x", encoding="utf-8")


class InspectTests(unittest.TestCase):
    def test_missing_prerequisites(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = flash.inspect(Path(tmp), "sdk")
            self.assertFalse(report["ok"])
            self.assertIn("download.bat", report["missing"])
            self.assertIn("sdk.elf", report["missing"])

    def test_full_prerequisites_and_key_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _populate(root)
            report = flash.inspect(root, "sdk")
            self.assertTrue(report["ok"], report["missing"])
            self.assertEqual(report["key_file"], f"{flash.KEY_PLACEHOLDER}.key")
            self.assertIn("-wait 300", report["isd_command"])
            self.assertEqual(report["elf_name"], "sdk")

    def test_real_key_filename_never_leaks(self):
        """密钥文件名属厂商私有信息：返回的 JSON 里不能出现真实文件名。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _populate(root)
            report = flash.inspect(root, "sdk")
            dumped = json.dumps(report, ensure_ascii=False)
            self.assertNotIn("demo.key", dumped)
            self.assertIn(flash.KEY_PLACEHOLDER, dumped)
            self.assertIn(f"-key {flash.KEY_PLACEHOLDER}.key", report["isd_command"])

    def test_missing_key_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _populate(root)
            (root / "demo.key").unlink()
            report = flash.inspect(root, "sdk")
            self.assertFalse(report["ok"])
            self.assertIn(f"key:{flash.KEY_PLACEHOLDER}.key", report["missing"])


class MaskKeyTests(unittest.TestCase):
    def test_mask_key_names_in_tool_output(self):
        """外部工具回显的命令行进日志前必须脱敏。"""
        raw = "run: isd_download.exe -dev bd47 -key demo.key -app app.bin\nDone\n"
        masked = flash.mask_key_names(raw)
        self.assertNotIn("demo.key", masked)
        self.assertIn(f"-key {flash.KEY_PLACEHOLDER}.key", masked)
        self.assertIn("-app app.bin", masked)


class ResolvePostBuildTests(unittest.TestCase):
    def test_prefers_directory_containing_download_bat(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            post = root / "apps" / "app" / "post_build" / "bd47"
            post.mkdir(parents=True)
            _populate(post)
            args = type("Args", (), {"post_build_dir": None, "file": str(post / "sdk.elf"), "project": None})()
            path, source = flash.resolve_post_build(args, {}, {}, root)
            self.assertEqual(path, post.resolve())
            self.assertEqual(source, "cli:file")

    def test_falls_back_to_state_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            post = root / "post"
            post.mkdir()
            _populate(post)
            args = type("Args", (), {"post_build_dir": None, "file": "sdk.elf", "project": None})()
            state = {"last_build": {"artifacts": {"post_build_dir": str(post)}}}
            path, source = flash.resolve_post_build(args, {}, state, root)
            self.assertEqual(path, post.resolve())
            self.assertEqual(source, "state:artifacts")


class BurnCommandTests(unittest.TestCase):
    BAT = (
        "set ELF_NAME=%1%\n"
        "cd /d %~dp0\n"
        "%OBJCOPY% -O binary -j .app_code %ELF_NAME%.elf %ELF_NAME%.bin\n"
        "copy /b %ELF_NAME%.bin+data.bin app.bin\n"
        "//isd_download.exe -dev bd47 -key ignored.key\n"
        "isd_download.exe -tonorflash -dev bd47 -app app.bin -key demo.key\n"
        "ufw_maker.exe -fw_to_ufw jl_isd.fw\n"
        "copy jl_isd.ufw update.ufw\n"
        "del jl_isd.ufw\n"
        "ping /n 2 127.1 > null\n"
    )

    def test_only_burn_lines_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(self.BAT.encode("gbk"))
            lines = flash.burn_commands(root)
            self.assertEqual(len(lines), 4)
            self.assertTrue(lines[0].startswith("isd_download.exe"))
            self.assertTrue(any(line.startswith("ufw_maker.exe") for line in lines))
            self.assertTrue(any(line.startswith("copy jl_isd.ufw") for line in lines))
            joined = " ".join(lines).lower()
            self.assertNotIn("objcopy", joined)
            self.assertNotIn("ignored.key", joined)

    def test_masked_burn_commands_hide_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(self.BAT.encode("gbk"))
            masked = [flash.mask_key_names(line) for line in flash.burn_commands(root)]
            dumped = json.dumps(masked, ensure_ascii=False)
            self.assertNotIn("demo.key", dumped)
            self.assertIn(flash.KEY_PLACEHOLDER, dumped)


class ReuseImageTests(unittest.TestCase):
    def _report(self, *, has_app: bool, stale: bool) -> dict:
        outputs = {"app.bin": {"exists": True}} if has_app else {}
        return {"outputs": outputs, "app_bin_stale": stale}

    def test_reuse_when_image_fresh(self):
        self.assertTrue(flash.should_reuse_image(self._report(has_app=True, stale=False), ["isd_download.exe x"]))

    def test_full_when_stale_or_missing(self):
        self.assertFalse(flash.should_reuse_image(self._report(has_app=True, stale=True), ["isd_download.exe x"]))
        self.assertFalse(flash.should_reuse_image(self._report(has_app=False, stale=False), ["isd_download.exe x"]))

    def test_full_when_forced_or_no_burn_lines(self):
        self.assertFalse(flash.should_reuse_image(self._report(has_app=True, stale=False), ["isd_download.exe x"], full_prep=True))
        self.assertFalse(flash.should_reuse_image(self._report(has_app=True, stale=False), []))


class SelectBurnCommandTests(unittest.TestCase):
    LINES = [
        "isd_download.exe -tonorflash -dev bd47 -app app.bin -key demo.key",
        "ufw_maker.exe -fw_to_ufw jl_isd.fw",
        "copy jl_isd.ufw update.ufw",
        "del jl_isd.ufw",
    ]

    def test_only_burn_line_when_firmware_ready(self):
        selected = flash.select_burn_commands(self.LINES, firmware_ready=True)
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].startswith("isd_download.exe"))

    def test_all_lines_when_firmware_absent(self):
        self.assertEqual(flash.select_burn_commands(self.LINES, firmware_ready=False), self.LINES)


class ToolEnvTests(unittest.TestCase):
    """烧录侧同样要剔除 NoDefaultCurrentDirectoryInExePath，否则 isd_download 找不到。"""

    def test_blocker_removed_from_inherited_env(self):
        with mock.patch.dict(os.environ, {"NoDefaultCurrentDirectoryInExePath": "1"}):
            env = flash.tool_env()
        self.assertNotIn("NoDefaultCurrentDirectoryInExePath", env)

    def test_case_insensitive_and_keeps_other_vars(self):
        env = flash.tool_env({"nodefaultcurrentdirectoryinexepath": "1", "PATH": "x"})
        self.assertEqual(list(env), ["PATH"])


class WaitRewriteTests(unittest.TestCase):
    """模板里是 -wait 300（等 5 分钟），默认要改成 30s。"""

    LINES = [
        "isd_download.exe -tonorflash -dev bd47 -div8 -wait 300 -app app.bin -key demo.key",
        "ufw_maker.exe -fw_to_ufw jl_isd.fw",
    ]

    def test_default_wait_is_30(self):
        self.assertEqual(flash.DEFAULT_WAIT_SEC, 30)

    def test_apply_wait_rewrites_only_isd_line(self):
        patched = flash.apply_wait(self.LINES, 30)
        self.assertIn("-wait 30", patched[0])
        self.assertNotIn("-wait 300", patched[0])
        self.assertEqual(patched[1], self.LINES[1])

    def test_apply_wait_keeps_other_seconds(self):
        patched = flash.apply_wait(self.LINES, 5)
        self.assertIn("-wait 5", patched[0])

    def test_temp_bat_written_with_new_wait_then_reusable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(
                "set ELF_NAME=%1%\n"
                "cd /d %~dp0\n"
                "isd_download.exe -tonorflash -dev bd47 -wait 300 -app app.bin\n".encode("gbk")
            )
            bat, is_temp = flash.prepare_download_bat(root, 30)
            self.assertTrue(is_temp)
            self.assertTrue(bat.is_file())
            text = bat.read_bytes().decode("gbk")
            self.assertIn("-wait 30", text)
            self.assertNotIn("-wait 300", text)
            # 原文的 cd /d %~dp0 必须保留，否则相对路径会失效
            self.assertIn("cd /d %~dp0", text)
            # 再次调用仍应生成可用的临时文件
            again, is_temp2 = flash.prepare_download_bat(root, 30)
            self.assertTrue(is_temp2)
            self.assertEqual(again, bat)

    def test_no_temp_when_wait_already_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "download.bat").write_bytes(b"isd_download.exe -wait 30 -app app.bin\n")
            bat, is_temp = flash.prepare_download_bat(root, 30)
            self.assertFalse(is_temp)
            self.assertEqual(bat, root / "download.bat")


class DeviceOfflineTests(unittest.TestCase):
    """设备离线时工具只打包就退出——必须判失败，且给出可直接转述的结论。"""

    OFFLINE_LOG = (
        "Device offline, only package the file.\n"
        "isd_download 4.2.75\n"
    )

    def test_detect_offline_line(self):
        self.assertTrue(flash.detect_device_offline(self.OFFLINE_LOG))
        self.assertTrue(flash.detect_device_offline("device OFFLINE, only package the file."))

    def test_normal_success_log_not_offline(self):
        self.assertFalse(flash.detect_device_offline("Download success.\nupdate.ufw created\n"))

    def test_offline_never_counts_as_success_even_if_fw_refreshed(self):
        # burn_only 模式下 jl_isd.fw 会刷新，但不能据此判成功
        self.assertFalse(flash.flash_succeeded(0, True, False, True, ["jl_isd.fw"]))

    def test_success_when_device_present(self):
        self.assertTrue(flash.flash_succeeded(0, False, True, False, ["update.ufw"]))
        self.assertTrue(flash.flash_succeeded(0, False, False, True, ["jl_isd.fw"]))

    def test_nonzero_returncode_fails(self):
        self.assertFalse(flash.flash_succeeded(-11, False, True, False, ["update.ufw"]))


if __name__ == "__main__":
    unittest.main()
