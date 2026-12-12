import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import clock_build


class ClockSectionTests(unittest.TestCase):
    def test_hse_and_lse_detected(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "circuit_facts.json").write_text(json.dumps({
            "schema": "embedded-agent.circuit_facts.v1", "mcu": "U1",
            "pins": [
                {"designator": "U1", "pin": "5", "pin_name": "OSC_IN", "pin_type": "IO",
                 "net": "HSE_IN", "role": "clock", "status": "derived", "note": ""},
                {"designator": "U1", "pin": "6", "pin_name": "OSC32_IN", "pin_type": "IO",
                 "net": "LSE_IN", "role": "clock", "status": "derived", "note": ""},
            ],
        }), encoding="utf-8")

        rc = clock_build.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        section = json.loads((out / "clock.section.json").read_text(encoding="utf-8"))
        self.assertIsNotNone(section["clock"]["hse"])
        self.assertIsNotNone(section["clock"]["lse"])

    def test_no_clock_pins_gives_none(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "circuit_facts.json").write_text(json.dumps({
            "schema": "embedded-agent.circuit_facts.v1", "mcu": "U1", "pins": [],
        }), encoding="utf-8")
        rc = clock_build.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        section = json.loads((out / "clock.section.json").read_text(encoding="utf-8"))
        self.assertIsNone(section["clock"]["hse"])


if __name__ == "__main__":
    unittest.main()
