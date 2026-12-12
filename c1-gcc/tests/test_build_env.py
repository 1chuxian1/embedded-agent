"""c1-gcc 构建环境的参数注入测试。

覆盖两类注入：工具链目录进 PATH、配置里的 env 打进进程环境。
两者都会改 os.environ，各用例自行备份还原。
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gcc_build  # noqa: E402


class EnvGuard:
    """备份/还原 os.environ，避免用例之间互相污染。"""

    def __enter__(self):
        self._backup = dict(os.environ)
        return self

    def __exit__(self, *exc):
        os.environ.clear()
        os.environ.update(self._backup)
        return False


class ToolchainPathTests(unittest.TestCase):
    def test_single_dir_is_prepended(self):
        with EnvGuard():
            toolchain = Path(tempfile.mkdtemp())
            dirs = gcc_build._prepend_toolchain_path({}, {"toolchain_path": str(toolchain)})
            self.assertEqual(dirs, [str(toolchain.resolve())])
            self.assertTrue(os.environ["PATH"].startswith(str(toolchain.resolve())))

    def test_multiple_dirs_split_by_pathsep(self):
        """gcc 与 ninja 常在两个不同目录，用 os.pathsep 分隔一次配好。"""
        with EnvGuard():
            gcc_dir = Path(tempfile.mkdtemp())
            ninja_dir = Path(tempfile.mkdtemp())
            raw = os.pathsep.join([str(gcc_dir), str(ninja_dir)])
            dirs = gcc_build._prepend_toolchain_path({}, {"toolchain_path": raw})
            self.assertEqual(dirs, [str(gcc_dir.resolve()), str(ninja_dir.resolve())])
            self.assertTrue(os.environ["PATH"].startswith(str(gcc_dir.resolve())))

    def test_nonexistent_dirs_are_dropped(self):
        with EnvGuard():
            real = Path(tempfile.mkdtemp())
            raw = os.pathsep.join([str(real), str(real / "missing")])
            dirs = gcc_build._prepend_toolchain_path({}, {"toolchain_path": raw})
            self.assertEqual(dirs, [str(real.resolve())])

    def test_empty_config_keeps_path_untouched(self):
        with EnvGuard():
            before = os.environ.get("PATH", "")
            dirs = gcc_build._prepend_toolchain_path({}, {})
            self.assertEqual(dirs, [])
            self.assertEqual(os.environ.get("PATH", ""), before)

    def test_project_config_overrides_local(self):
        with EnvGuard():
            local_dir = Path(tempfile.mkdtemp())
            project_dir = Path(tempfile.mkdtemp())
            dirs = gcc_build._prepend_toolchain_path(
                {"toolchain_path": str(local_dir)}, {"toolchain_path": str(project_dir)})
            self.assertEqual(dirs, [str(project_dir.resolve())])


class ExtraEnvTests(unittest.TestCase):
    def test_env_dict_injected(self):
        with EnvGuard():
            keys = gcc_build._apply_extra_env({"env": {"STM32HAL_DIR": "/opt/hal"}}, {})
            self.assertEqual(keys, ["STM32HAL_DIR"])
            self.assertEqual(os.environ["STM32HAL_DIR"], "/opt/hal")

    def test_project_env_overrides_local_env(self):
        with EnvGuard():
            gcc_build._apply_extra_env(
                {"env": {"A": "local", "B": "keep"}}, {"env": {"A": "project"}})
            self.assertEqual(os.environ["A"], "project")
            self.assertEqual(os.environ["B"], "keep")

    def test_empty_env_is_noop(self):
        with EnvGuard():
            self.assertEqual(gcc_build._apply_extra_env({}, {}), [])
            self.assertEqual(gcc_build._apply_extra_env({"env": {}}, {"env": ""}), [])


if __name__ == "__main__":
    unittest.main()
