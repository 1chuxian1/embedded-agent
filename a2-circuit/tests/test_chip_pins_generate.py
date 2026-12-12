import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import chip_pins_generate as gen


NETLIST = {
    "components": [
        {"designator": "U1", "pins": [
            {"pin": "2", "pin_name": "PA0", "pin_type": "IO", "net": "LED"},
            {"pin": "1", "pin_name": "VDD", "pin_type": "POWER", "net": "VCC"},
            {"pin": "10", "pin_name": "PB1", "pin_type": "IO", "net": None},
        ]},
        {"designator": "U9", "pins": [{"pin": "1", "pin_name": "A", "pin_type": "PASSIVE", "net": None}]},
    ],
    "nets": [],
}


class FromNetlistTests(unittest.TestCase):
    def test_picks_largest_u_component_and_sorts(self):
        chip, warnings = gen.from_netlist(NETLIST)
        self.assertEqual(chip["designator"], "U1")
        self.assertEqual([p["pin"] for p in chip["pins"]], ["1", "2", "10"])

    def test_explicit_designator(self):
        chip, _ = gen.from_netlist(NETLIST, "U9")
        self.assertEqual(chip["designator"], "U9")
        self.assertEqual(len(chip["pins"]), 1)

    def test_unknown_designator_raises(self):
        with self.assertRaises(ValueError):
            gen.from_netlist(NETLIST, "U99")


class FromCsvTests(unittest.TestCase):
    def _csv(self, rows, with_header):
        path = Path(tempfile.mkdtemp()) / "pins.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if with_header:
                writer.writerow(["pin", "name", "type"])
            writer.writerows(rows)
        return path

    def test_with_header(self):
        path = self._csv([["1", "VDD", "power"], ["2", "PA0"]], with_header=True)
        chip, warnings = gen.from_csv(path)
        self.assertEqual(chip["pins"][0], {"pin": "1", "name": "VDD", "type": "POWER"})
        self.assertEqual(chip["pins"][1]["type"], "UNKNOWN")

    def test_without_header(self):
        path = self._csv([["1", "VDD"]], with_header=False)
        chip, _ = gen.from_csv(path)
        self.assertEqual(len(chip["pins"]), 1)


class GenerateMainTests(unittest.TestCase):
    def test_no_overwrite_without_force(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "netlist.json").write_text(json.dumps(NETLIST), encoding="utf-8")
        (out / "chip_pins.json").write_text("{}", encoding="utf-8")
        rc = gen.main(["--workspace", ws])
        self.assertEqual(rc, 1)

    def test_generate_from_netlist(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "netlist.json").write_text(json.dumps(NETLIST), encoding="utf-8")
        rc = gen.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        doc = json.loads((out / "chip_pins.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["schema"], "embedded-agent.chip-pins.v1")
        self.assertEqual(doc["designator"], "U1")
        self.assertEqual(len(doc["pins"]), 3)


if __name__ == "__main__":
    unittest.main()
