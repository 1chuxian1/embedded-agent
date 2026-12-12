# a3-pinmap

**Stage A3 · Contract derivation**

Pin mapping skill: derive the `pins` section of `board.yaml` from the a2 hardware facts report,
and assemble the full `board.yaml`.

## Features

- Write designator, pin number, name, net, role and evidence level into the `pins` section
- Assemble `pins` / `power` / `clock` sections into `.embedded-agent/board.yaml`

## Requirements

- Python 3.10+
- No third-party dependency (built-in minimal YAML emitter)

## Inputs / Outputs

| Item | Path |
|---|---|
| Input: hardware facts | `.embedded-agent/schematic/circuit_facts.json` |
| Output: pin section | `.embedded-agent/schematic/pins.section.json` |
| Output: pin table Excel | `.embedded-agent/schematic/pin_map.xlsx` (optional openpyxl) |
| Output: board contract | `.embedded-agent/board.yaml` |

## Usage

```bash
python scripts/pinmap_build.py --workspace .
```

## Notes

See [SKILL.md](SKILL.md) for the `board.yaml` structure.
