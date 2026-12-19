import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gcc_build  # noqa: E402
import gcc_size  # noqa: E402


class StructuredErrorsTests(unittest.TestCase):
    def test_errors_are_parsed_with_file_line_and_code(self):
        output = "\n".join([
            "[3/9] Building C object app.o",
            "D:/proj/app/uart.c:42:5: error: 'foo' undeclared (first use in this function)",
            "D:/proj/app/uart.c:50:1: warning: unused variable",
            "src/main.c:12:1: fatal error: board.h: No such file or directory",
            "cc1.exe: some other message without location",
        ])
        errors = gcc_build._parse_diagnostics(output, ("error", "fatal error"))
        self.assertEqual(len(errors), 2)
        self.assertEqual(errors[0], {
            "file": "D:/proj/app/uart.c", "line": 42, "column": 5,
            "code": "error", "message": "'foo' undeclared (first use in this function)",
        })
        self.assertEqual(errors[1]["file"], "src/main.c")
        self.assertEqual(errors[1]["code"], "fatal error")

    def test_errors_are_capped(self):
        output = "\n".join(f"a.c:{i}:1: error: e{i}" for i in range(1, 20))
        self.assertEqual(len(gcc_build._parse_diagnostics(output, ("error",))), gcc_build.MAX_STRUCTURED_ERRORS)


class SizeLimitTests(unittest.TestCase):
    def test_exceeded_when_over_threshold(self):
        exceeded = gcc_size.apply_limits(
            {"flash_percent": 95.0, "ram_percent": 50.0},
            {"max_flash_used_pct": 90, "max_ram_used_pct": 85},
        )
        self.assertEqual(exceeded, [{"metric": "flash", "percent": 95.0, "limit": 90.0}])

    def test_no_exceeded_when_under_or_missing_percent(self):
        self.assertEqual(gcc_size.apply_limits({"flash_percent": 80.0, "ram_percent": 40.0}, {"max_flash_used_pct": 90}), [])
        self.assertEqual(gcc_size.apply_limits({"flash_used": 100}, {"max_flash_used_pct": 90, "flash_size_kb": 64}), [])

    def test_no_limits_returns_empty(self):
        self.assertEqual(gcc_size.apply_limits({"flash_percent": 99.0}, {}), [])


if __name__ == "__main__":
    unittest.main()
