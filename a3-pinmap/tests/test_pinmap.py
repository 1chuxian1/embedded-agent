import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import a3_runtime as rt
import pinmap_build


class YamlEmitterTests(unittest.TestCase):
    def test_simple_scalars_and_nesting(self):
        data = {"schema": "x.v1", "board": {"name": "demo", "mcu": "U1"}, "pins": []}
        text = rt.dump_yaml(data)
        self.assertIn("schema: x.v1", text)
        self.assertIn("board:", text)
        self.assertIn("  name: demo", text)
        self.assertIn("pins: []", text)

    def test_list_of_dicts(self):
        data = {"pins": [{"designator": "U1", "pin": "1", "net": None}]}
        text = rt.dump_yaml(data)
        self.assertIn("- designator: U1", text)
        self.assertIn("  pin: \"1\"", text)
        self.assertIn("  net: null", text)

    def test_empty_string_and_special_chars_quoted(self):
        data = {"a": "", "b": "x: y"}
        text = rt.dump_yaml(data)
        self.assertIn('a: ""', text)
        self.assertIn('b: "x: y"', text)


class PinmapBuildTests(unittest.TestCase):
    def test_build_writes_board_yaml(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "circuit_facts.json").write_text(json.dumps({
            "schema": "embedded-agent.circuit_facts.v1",
            "mcu": "U1",
            "pins": [
                {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER",
                 "net": "VCC", "role": "power", "status": "verified", "note": ""},
                {"designator": "U1", "pin": "2", "pin_name": "PA0", "pin_type": "IO",
                 "net": None, "role": "nc", "status": "verified", "note": ""},
            ],
        }), encoding="utf-8")

        rc = pinmap_build.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        board = Path(ws) / ".embedded-agent" / "board.yaml"
        self.assertTrue(board.exists())
        text = board.read_text(encoding="utf-8")
        self.assertIn("schema: embedded-agent.board.v1", text)
        self.assertIn("mcu: U1", text)
        self.assertIn("- designator: U1", text)


if __name__ == "__main__":
    unittest.main()
