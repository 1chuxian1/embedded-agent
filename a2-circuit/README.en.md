# a2-circuit

**Stage A2 · Quality gate**

Circuit verification skill: read the a1 netlist and a hand-maintained chip pin definition,
run pin coverage gates, circuit-invariant checks and role inference, and emit a hardware
facts report plus an open-questions list.

## Features

- Pin coverage gate: every chip pin gets a record; missing ones are filled as NC
- Circuit-invariant checks: single-driver violation (error), missing power signature (warning),
  tri-state shared net (info)
- Pin role inference: electrical topology propagation first, chip definition second,
  net-name semantics last; three evidence tiers (verified / derived / guessed), every
  conclusion carries a derivation chain and a refutation condition
- Open questions: undecidable pins land in `open_questions.json`; add evidence and rerun to converge

## Requirements

- Python 3.10+
- `jsonschema` (optional; built-in structural validation always runs)

## Inputs

| Source | Path |
|---|---|
| Netlist | `.embedded-agent/schematic/netlist.json` (from a1) |
| Chip pin definition | `.embedded-agent/schematic/chip_pins.json` (hand-maintained) |
| Inference rules | `a2-circuit/rules.json` (external, user-editable) |

`chip_pins.json`:

```json
{
  "designator": "U1",
  "pins": [
    { "pin": "1", "name": "VDD" },
    { "pin": "2", "name": "PA0" }
  ]
}
```

A generator can bootstrap the skeleton from the netlist (review before use):

```bash
python scripts/chip_pins_generate.py --workspace . [--mcu-designator U1] [--force]
python scripts/chip_pins_generate.py --workspace . --from csv --csv pins.csv
```

## Outputs

- `.embedded-agent/schematic/circuit_facts.json` (see [schemas/circuit_facts.schema.json](schemas/circuit_facts.schema.json))
- `.embedded-agent/schematic/open_questions.json` (pending judgments for human/AI follow-up)
- `a2-circuit` entry in `.embedded-agent/state.json`

## Usage

```bash
python scripts/circuit_build.py --workspace .
```

## Notes

See [SKILL.md](SKILL.md) for the inference theory and verification rules.
