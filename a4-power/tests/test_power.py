import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import power_build


class PowerSectionTests(unittest.TestCase):
    def test_rails_and_reset(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "circuit_facts.json").write_text(json.dumps({
            "schema": "embedded-agent.circuit_facts.v1", "mcu": "U1",
            "pins": [
                {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER",
                 "net": "VCC", "role": "power", "status": "verified", "note": ""},
                {"designator": "U1", "pin": "7", "pin_name": "NRST", "pin_type": "IO",
                 "net": "RESET", "role": "reset", "status": "derived", "note": ""},
            ],
        }), encoding="utf-8")

        rc = power_build.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        section = json.loads((out / "power.section.json").read_text(encoding="utf-8"))
        self.assertEqual(section["power"]["rails"][0]["net"], "VCC")
        self.assertEqual(section["power"]["reset"]["net"], "RESET")

    def test_missing_facts_fails(self):
        ws = tempfile.mkdtemp()
        rc = power_build.main(["--workspace", ws])
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
