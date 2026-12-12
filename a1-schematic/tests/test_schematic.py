import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from readers import kicad, pdf, resolve_tool


MINIMAL_KICAD = """(kicad_sch (version 20211123) (generator eeschema)
  (lib_symbols
    (symbol "Device:R" (pin_numbers hide) (pin_names (offset 0))
      (symbol "R_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )
    (symbol "power:GND" (power) (pin_names (offset 0))
      (symbol "GND_0_1"
        (pin power_in line (at 0 0 270) (length 0) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )
  )
  (symbol (lib_id "Device:R") (at 100 100 0) (unit 1)
    (property "Reference" "R1" (at 0 0 0))
    (property "Value" "10k" (at 0 0 0))
    (property "Footprint" "R_0805" (at 0 0 0))
  )
  (symbol (lib_id "Device:R") (at 100 110 0) (unit 1)
    (property "Reference" "R2" (at 0 0 0))
    (property "Value" "1k" (at 0 0 0))
    (property "Footprint" "R_0805" (at 0 0 0))
  )
  (symbol (lib_id "power:GND") (at 100 120 0) (unit 1)
    (property "Reference" "#PWR01" (at 0 0 0))
    (property "Value" "GND" (at 0 0 0))
  )
  (wire (pts (xy 100 103.81) (xy 100 106.19)))
  (wire (pts (xy 100 113.81) (xy 100 120)))
)
"""


class ResolveToolTests(unittest.TestCase):
    def test_extension_mapping(self):
        self.assertEqual(resolve_tool("a.SchDoc"), "altium")
        self.assertEqual(resolve_tool("a.PrjPcb"), "altium")
        self.assertEqual(resolve_tool("a.kicad_sch"), "kicad")
        self.assertEqual(resolve_tool("a.pdf"), "pdf")
        self.assertEqual(resolve_tool("a.unknown"), "altium")


class KicadReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self._tmpdir())
        self.path = self.tmp / "demo.kicad_sch"
        self.path.write_text(MINIMAL_KICAD, encoding="utf-8")

    def _tmpdir(self):
        import tempfile

        return tempfile.mkdtemp()

    def test_components_extracted(self):
        result = kicad.parse(str(self.path))
        designators = {c["designator"] for c in result["components"]}
        self.assertIn("R1", designators)
        self.assertIn("R2", designators)

    def test_values_and_footprints(self):
        result = kicad.parse(str(self.path))
        r1 = next(c for c in result["components"] if c["designator"] == "R1")
        self.assertEqual(r1["value"], "10k")
        self.assertEqual(r1["footprint"], "R_0805")

    def test_wire_connects_two_pins(self):
        result = kicad.parse(str(self.path))
        names = [n["name"] for n in result["nets"]]
        self.assertTrue(any(n.startswith("Net_R1_") or n.startswith("Net_R2_") for n in names))

    def test_power_symbol_named_net(self):
        result = kicad.parse(str(self.path))
        self.assertIn("GND", [n["name"] for n in result["nets"]])


class KicadAdvancedTests(unittest.TestCase):
    def _write(self, name: str, text: str) -> str:
        import os
        import tempfile

        path = os.path.join(tempfile.mkdtemp(), name)
        Path(path).write_text(text, encoding="utf-8")
        return path

    def test_mirror_y_flips_pin_positions(self):
        sch = """(kicad_sch (version 20211123) (generator eeschema)
  (lib_symbols (symbol "Device:R" (symbol "R_1_1"
    (pin passive line (at 5 0 0) (length 0) (name "~") (number "1")))))
  (symbol (lib_id "Device:R") (at 100 100 0) (mirror y)
    (property "Reference" "R1") (property "Value" "1k"))
  (label "LEFT" (at 95 100 0))
)"""
        result = kicad.parse(self._write("m.kicad_sch", sch))
        pin1 = result["components"][0]["pins"][0]
        self.assertEqual(pin1["net"], "LEFT")

    def test_multi_unit_filters_by_instance_unit(self):
        sch = """(kicad_sch (version 20211123) (generator eeschema)
  (lib_symbols (symbol "74xx:U" (symbol "U_1_1"
      (pin input line (at -5 0 0) (length 0) (name "IN") (number "1")))
    (symbol "U_2_1"
      (pin output line (at 5 0 0) (length 0) (name "OUT") (number "2")))))
  (symbol (lib_id "74xx:U") (at 100 100 0) (unit 1)
    (property "Reference" "U1") (property "Value" "74HC14"))
  (label "SIG" (at 95 100 0))
)"""
        result = kicad.parse(self._write("u.kicad_sch", sch))
        pins = result["components"][0]["pins"]
        self.assertEqual([p["pin"] for p in pins], ["1"])

    def test_hierarchical_sheet_merges_global_labels(self):
        import os
        import tempfile

        root_dir = tempfile.mkdtemp()
        child = Path(root_dir) / "child.kicad_sch"
        child.write_text("""(kicad_sch (version 20211123) (generator eeschema)
  (lib_symbols (symbol "Device:R" (symbol "R_1_1"
    (pin passive line (at 0 0 270) (length 0) (name "~") (number "1")))))
  (symbol (lib_id "Device:R") (at 50 50 0)
    (property "Reference" "R2") (property "Value" "1k"))
  (global_label "VBUS" (at 50 50 0))
)""", encoding="utf-8")
        parent = Path(root_dir) / "main.kicad_sch"
        parent.write_text("""(kicad_sch (version 20211123) (generator eeschema)
  (lib_symbols (symbol "Device:R" (symbol "R_1_1"
    (pin passive line (at 0 0 270) (length 0) (name "~") (number "1")))))
  (symbol (lib_id "Device:R") (at 100 100 0)
    (property "Reference" "R1") (property "Value" "10k"))
  (global_label "VBUS" (at 100 100 0))
  (sheet (at 200 200) (property "Sheetfile" "child.kicad_sch"))
)""", encoding="utf-8")
        result = kicad.parse(str(parent))
        designators = {c["designator"] for c in result["components"]}
        self.assertIn("R1", designators)
        self.assertIn("R2", designators)
        nets = {n["name"] for n in result["nets"]}
        self.assertIn("VBUS", nets)
        vbus = next(n for n in result["nets"] if n["name"] == "VBUS")
        self.assertEqual({t["designator"] for t in vbus["terminals"]}, {"R1", "R2"})


class KicadLegacyFormatTests(unittest.TestCase):
    def test_non_sexpr_file_rejected(self):
        import os
        import tempfile

        path = os.path.join(tempfile.mkdtemp(), "legacy.sch")
        Path(path).write_text("EESchema Schematic File Version 4\nLIBS:power\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            kicad.parse(path)


class PdfReviewTests(unittest.TestCase):
    def test_review_lists_missing_value_components(self):
        import os
        import tempfile

        import schematic_build

        doc = {
            "source_file": "x.pdf",
            "generated_at": "2026-12-12T00:00:00+08:00",
            "statistics": {"component_count": 2, "net_count": 1},
            "warnings": ["PDF 未识别到网络标号"],
            "components": [
                {"designator": "U1", "value": ""},
                {"designator": "R1", "value": "10k"},
            ],
        }
        path = Path(tempfile.mkdtemp()) / "pdf_review.md"
        schematic_build._write_pdf_review(doc, path)
        text = path.read_text(encoding="utf-8")
        self.assertIn("U1", text)
        self.assertIn("PDF 未识别到网络标号", text)
        self.assertNotIn("R1,", text)


class PdfReaderTests(unittest.TestCase):
    def test_parse_from_words_recognizes_designator_and_net(self):
        words = [
            {"text": "U1", "x0": 0, "x1": 1, "top": 0, "page": 1},
            {"text": "VCC", "x0": 2, "x1": 3, "top": 0, "page": 1},
            {"text": "STM32F103", "x0": 4, "x1": 5, "top": 0, "page": 1},
        ]
        result = pdf.parse_from_words(words)
        self.assertEqual(result["components"][0]["designator"], "U1")
        self.assertIn("VCC", [n["name"] for n in result["nets"]])
        self.assertNotIn("STM32F103", [n["name"] for n in result["nets"]])
        self.assertLessEqual(result["meta"]["confidence"], 1.0)

    def test_net_candidates(self):
        self.assertTrue(pdf._looks_like_net("LED"))
        self.assertTrue(pdf._looks_like_net("PA0"))
        self.assertTrue(pdf._looks_like_net("HSE_IN"))
        self.assertTrue(pdf._looks_like_net("UART1_TX"))
        self.assertFalse(pdf._looks_like_net("STM32F103"))
        self.assertFalse(pdf._looks_like_net("GD32F205"))
        self.assertFalse(pdf._looks_like_net("LQFP48"))

    def test_empty_words_yields_warning(self):
        result = pdf.parse_from_words([])
        self.assertEqual(result["components"], [])
        self.assertTrue(result["warnings"])


class StaleArtifactTests(unittest.TestCase):
    def test_failed_run_removes_stale_netlist(self):
        import json
        import os
        import tempfile

        import schematic_build

        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        stale = out / "netlist.json"
        stale.write_text("{}", encoding="utf-8")
        (Path(ws) / ".embedded-agent" / "config.json").write_text(
            json.dumps({"a1-schematic": {"schematic_path": "missing.kicad_sch", "eda_tool": "kicad"}}),
            encoding="utf-8",
        )
        rc = schematic_build.main(["--workspace", ws])
        self.assertEqual(rc, 1)
        self.assertFalse(stale.exists())


if __name__ == "__main__":
    unittest.main()
