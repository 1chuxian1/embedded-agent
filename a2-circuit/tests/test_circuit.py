import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import circuit_build
import pin_conflict
import pin_infer

RULES = pin_infer.load_rules()


class RailClassificationTests(unittest.TestCase):
    def test_power_net_with_power_pin_is_power_rail(self):
        pins = [
            {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "VCC"},
            {"designator": "C1", "pin": "1", "pin_name": "~", "pin_type": "PASSIVE", "net": "VCC"},
        ]
        rails = pin_infer.classify_rails(pins, RULES)
        self.assertEqual(rails["VCC"]["kind"], "power")
        self.assertEqual(rails["VCC"]["evidence"], ["U1.1"])

    def test_ground_net_is_ground_rail(self):
        pins = [{"designator": "U1", "pin": "2", "pin_name": "VSS", "pin_type": "POWER_IN", "net": "GND"}]
        rails = pin_infer.classify_rails(pins, RULES)
        self.assertEqual(rails["GND"]["kind"], "ground")

    def test_rail_without_classifiable_name_is_generic(self):
        pins = [{"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "MAIN_PWR"}]
        rails = pin_infer.classify_rails(pins, RULES)
        self.assertEqual(rails["MAIN_PWR"]["kind"], "rail")

    def test_signal_net_without_power_pin_is_not_rail(self):
        pins = [{"designator": "R1", "pin": "1", "pin_name": "~", "pin_type": "PASSIVE", "net": "LED"}]
        self.assertEqual(pin_infer.classify_rails(pins, RULES), {})


class TopologyFirstTests(unittest.TestCase):
    """拓扑传播优先于名字：接在电源轨上的引脚不按网络名关键词判定。"""

    def test_keyword_named_net_on_rail_wins_by_topology(self):
        # 网络名叫 LED_KEY_MIX，但电气上是电源轨 → 拓扑传播赢，角色是 power
        pin = {"designator": "R1", "pin": "1", "pin_name": "~", "pin_type": "PASSIVE", "net": "VCC"}
        result = pin_infer.infer_pin(pin, {"VCC": {"kind": "power", "evidence": ["U1.1"]}}, None, RULES)
        self.assertEqual(result["role"], "power")
        self.assertEqual(result["status"], "derived")

    def test_generic_rail_raises_question(self):
        pin = {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "MAIN_PWR"}
        result = pin_infer.infer_pin(pin, {"MAIN_PWR": {"kind": "rail", "evidence": ["U1.1"]}}, "VDD", RULES)
        self.assertEqual(result["role"], "power")
        self.assertIsNotNone(result["question"])

    def test_chip_def_match_beats_net_keyword(self):
        # 网络名含 TX（弱线索 guessed），但引脚定义为 NRST → 芯片定义赢（derived）
        pin = {"designator": "U1", "pin": "7", "pin_name": "NRST", "pin_type": "INPUT", "net": "TX_RESET"}
        result = pin_infer.infer_pin(pin, {}, "NRST", RULES)
        self.assertEqual(result["role"], "reset")
        self.assertEqual(result["status"], "derived")

    def test_net_keyword_is_guessed(self):
        pin = {"designator": "U1", "pin": "9", "pin_name": "PA9", "pin_type": "OUTPUT", "net": "UART1_TX"}
        result = pin_infer.infer_pin(pin, {}, "PA9", RULES)
        self.assertEqual(result["role"], "uart_tx")
        self.assertEqual(result["status"], "guessed")

    def test_gpio_port_name_via_chip_def(self):
        pin = {"designator": "U1", "pin": "10", "pin_name": "PB7", "pin_type": "BIDIRECTIONAL", "net": "SIG_A"}
        result = pin_infer.infer_pin(pin, {}, "PB7", RULES)
        self.assertEqual(result["role"], "gpio")
        self.assertEqual(result["status"], "derived")

    def test_unknown_pin_raises_open_question(self):
        pin = {"designator": "U1", "pin": "11", "pin_name": "Q9", "pin_type": "PASSIVE", "net": "XYZ"}
        result = pin_infer.infer_pin(pin, {}, None, RULES)
        self.assertEqual(result["role"], "unknown")
        self.assertIsNotNone(result["question"])

    def test_every_conclusion_is_refutable(self):
        for pin in (
            {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "VCC"},
            {"designator": "U1", "pin": "7", "pin_name": "NRST", "pin_type": "INPUT", "net": "RESET"},
            {"designator": "U1", "pin": "9", "pin_name": "PA9", "pin_type": "OUTPUT", "net": "UART1_TX"},
            {"designator": "U1", "pin": "11", "pin_name": "Q9", "pin_type": "PASSIVE", "net": "XYZ"},
        ):
            result = pin_infer.infer_pin(pin, {"VCC": {"kind": "power", "evidence": ["U1.1"]}}, None, RULES)
            self.assertTrue(result["derivation"], f"{pin['net']} 缺依据链")
            self.assertTrue(result["refutable_by"], f"{pin['net']} 缺推翻条件")


class NcTests(unittest.TestCase):
    def test_nc_is_verified(self):
        pin = {"designator": "U1", "pin": "3", "pin_name": "PA1", "pin_type": "INPUT", "net": None}
        result = pin_infer.infer_pin(pin, {}, "PA1", RULES)
        self.assertEqual(result["role"], "nc")
        self.assertEqual(result["status"], "verified")


class InvariantConflictTests(unittest.TestCase):
    def test_two_outputs_on_same_net_is_error(self):
        pins = [
            {"designator": "U1", "pin": "1", "pin_name": "PA0", "pin_type": "OUTPUT", "net": "BUS"},
            {"designator": "U2", "pin": "3", "pin_name": "PB1", "pin_type": "OUTPUT", "net": "BUS"},
        ]
        conflicts = pin_conflict.detect_single_driver(pins)
        self.assertEqual(conflicts[0]["severity"], "error")
        self.assertEqual(conflicts[0]["kind"], "single_driver_violation")

    def test_two_tri_states_are_info(self):
        pins = [
            {"designator": "U1", "pin": "1", "pin_name": "PA0", "pin_type": "TRI_STATE", "net": "BUS"},
            {"designator": "U2", "pin": "3", "pin_name": "PB1", "pin_type": "TRI_STATE", "net": "BUS"},
        ]
        conflicts = pin_conflict.detect_single_driver(pins)
        self.assertEqual(conflicts[0]["severity"], "info")

    def test_power_pin_without_rail_signature_warns(self):
        pins = [{"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "SUSPECT_NET"}]
        conflicts = pin_conflict.detect_missing_power_signature(pins, {}, "U1")
        self.assertEqual(conflicts[0]["kind"], "power_pin_missing_rail")

    def test_mutex_role_pair_downgraded_to_info(self):
        pins = [
            {"designator": "U1", "pin": "1", "pin_name": "PA9", "pin_type": "IO", "net": "BUS", "role": "uart_tx"},
            {"designator": "U1", "pin": "2", "pin_name": "PB6", "pin_type": "IO", "net": "BUS", "role": "i2c"},
        ]
        conflicts = pin_conflict.detect_net_role_conflicts(pins)
        self.assertEqual(conflicts[0]["severity"], "info")
        self.assertEqual(conflicts[0]["kind"], "net_role_conflict")

    def test_power_ground_nets_never_conflict(self):
        pins = [
            {"designator": "U1", "pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "VCC", "role": "power"},
            {"designator": "U1", "pin": "2", "pin_name": "VSS", "pin_type": "POWER_IN", "net": "GND", "role": "ground"},
        ]
        self.assertEqual(pin_conflict.detect_net_role_conflicts(pins), [])

    def test_chip_pin_duplicate_detected(self):
        chip = {"designator": "U1", "pins": [{"pin": "1", "name": "A"}, {"pin": "1", "name": "B"}]}
        conflicts = pin_conflict.detect_chip_pin_duplicates(chip)
        self.assertEqual(conflicts[0]["kind"], "chip_pin_duplicate")


class CoverageGateTests(unittest.TestCase):
    def test_missing_chip_pin_becomes_nc(self):
        netlist = {"components": [{"designator": "U1", "pins": [
            {"pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "VCC"},
        ]}]}
        chip = {"designator": "U1", "pins": [
            {"pin": "1", "name": "VDD"}, {"pin": "2", "name": "PA0"},
        ]}
        pins, warnings, questions = circuit_build._coverage_gate(netlist, chip, RULES)
        self.assertEqual(len(pins), 2)
        nc = [p for p in pins if p["pin"] == "2"][0]
        self.assertEqual(nc["role"], "nc")
        self.assertEqual(nc["status"], "verified")
        self.assertTrue(any(w["kind"] == "chip_pin_absent" for w in warnings))
        self.assertEqual(questions, [])

    def test_undefined_chip_pin_warns(self):
        netlist = {"components": [{"designator": "U1", "pins": [
            {"pin": "9", "pin_name": "PB0", "pin_type": "INPUT", "net": "LED"},
        ]}]}
        chip = {"designator": "U1", "pins": []}
        pins, warnings, questions = circuit_build._coverage_gate(netlist, chip, RULES)
        self.assertTrue(any(w["kind"] == "chip_pin_undefined" for w in warnings))

    def test_unknown_role_enters_open_questions(self):
        netlist = {"components": [{"designator": "U1", "pins": [
            {"pin": "9", "pin_name": "Q9", "pin_type": "INPUT", "net": "XYZ"},
        ]}]}
        chip = {"designator": "U1", "pins": [{"pin": "9", "name": "Q9"}]}
        pins, warnings, questions = circuit_build._coverage_gate(netlist, chip, RULES)
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["designator"], "U1")


class BuiltinValidationTests(unittest.TestCase):
    def test_missing_fields_reported(self):
        errors = circuit_build._builtin_validate({"schema": "embedded-agent.circuit_facts.v1"})
        self.assertTrue(any("缺少字段" in e for e in errors))

    def test_bad_pin_status_rejected(self):
        doc = {
            "schema": "embedded-agent.circuit_facts.v1", "generator": "x", "source_netlist": "",
            "mcu": "U1", "generated_at": "", "verified_pin_count": 1, "nc_pin_count": 0,
            "pin_count": 1,
            "pins": [{"designator": "U1", "pin": "1", "net": None, "role": "nc", "status": "confirmed",
                      "derivation": [], "refutable_by": ""}],
            "conflicts": [], "warnings": [], "open_questions": [],
        }
        errors = circuit_build._builtin_validate(doc)
        self.assertTrue(any("status 非法" in e for e in errors))

    def test_missing_derivation_rejected(self):
        doc = {
            "schema": "embedded-agent.circuit_facts.v1", "generator": "x", "source_netlist": "",
            "mcu": "U1", "generated_at": "", "verified_pin_count": 1, "nc_pin_count": 0,
            "pin_count": 1,
            "pins": [{"designator": "U1", "pin": "1", "net": None, "role": "nc", "status": "verified",
                      "refutable_by": ""}],
            "conflicts": [], "warnings": [], "open_questions": [],
        }
        errors = circuit_build._builtin_validate(doc)
        self.assertTrue(any("derivation" in e for e in errors))


class EndToEndTests(unittest.TestCase):
    def test_full_build_produces_facts_and_questions(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        (out / "netlist.json").write_text(json.dumps({
            "schema": "embedded-agent.netlist.v1",
            "components": [{"designator": "U1", "pins": [
                {"pin": "1", "pin_name": "VDD", "pin_type": "POWER_IN", "net": "VCC"},
                {"pin": "2", "pin_name": "PA0", "pin_type": "INPUT", "net": None},
            ]}],
            "nets": [],
        }), encoding="utf-8")
        (out / "chip_pins.json").write_text(json.dumps({
            "designator": "U1",
            "pins": [{"pin": "1", "name": "VDD"}, {"pin": "2", "name": "PA0"}],
        }), encoding="utf-8")

        rc = circuit_build.main(["--workspace", ws])
        self.assertEqual(rc, 0)
        facts = json.loads((out / "circuit_facts.json").read_text(encoding="utf-8"))
        self.assertEqual(facts["schema"], "embedded-agent.circuit_facts.v1")
        self.assertEqual(facts["pin_count"], 2)
        self.assertEqual(facts["nc_pin_count"], 1)
        self.assertEqual(facts["verified_pin_count"], 1)
        # VCC 是电源轨 → U1.1 derived；PA0 NC → verified
        by_pin = {p["pin"]: p for p in facts["pins"]}
        self.assertEqual(by_pin["1"]["role"], "power")
        self.assertEqual(by_pin["1"]["status"], "derived")
        self.assertEqual(by_pin["2"]["status"], "verified")
        self.assertTrue((out / "open_questions.json").exists())


class StaleArtifactTests(unittest.TestCase):
    def test_failed_run_removes_stale_facts(self):
        ws = tempfile.mkdtemp()
        out = Path(ws) / ".embedded-agent" / "schematic"
        out.mkdir(parents=True)
        stale = out / "circuit_facts.json"
        stale.write_text("{}", encoding="utf-8")
        rc = circuit_build.main(["--workspace", ws])
        self.assertEqual(rc, 1)
        self.assertFalse(stale.exists())


if __name__ == "__main__":
    unittest.main()
