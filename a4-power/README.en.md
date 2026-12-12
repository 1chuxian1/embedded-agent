# a4-power

**Stage A4 · Contract derivation**

Power and reset skill: extract power rails and reset sources from the a2 hardware facts report,
and write them into the `power` section of `board.yaml`.

## Features

- Aggregate pins with role `power` by net into power rails
- Extract the reset source
- Assemble into `board.yaml`

## Requirements

- Python 3.10+
- No third-party dependency

## Inputs / Outputs

| Item | Path |
|---|---|
| Input: hardware facts | `.embedded-agent/schematic/circuit_facts.json` |
| Output: power section | `.embedded-agent/schematic/power.section.json` |
| Output: board contract | `.embedded-agent/board.yaml` |

## Usage

```bash
python scripts/power_build.py --workspace .
```

## Notes

See [SKILL.md](SKILL.md) for the `power` section structure.
