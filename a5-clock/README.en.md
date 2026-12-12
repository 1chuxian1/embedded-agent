# a5-clock

**Stage A5 · Contract derivation**

Clock tree skill: identify HSE/LSE and clock pins from the a2 hardware facts report,
and write them into the `clock` section of `board.yaml`.

## Features

- Detect high-speed crystal (HSE / XTAL / OSC)
- Detect low-speed crystal (LSE / RTC)
- Assemble into `board.yaml`

## Requirements

- Python 3.10+
- No third-party dependency

## Inputs / Outputs

| Item | Path |
|---|---|
| Input: hardware facts | `.embedded-agent/schematic/circuit_facts.json` |
| Output: clock section | `.embedded-agent/schematic/clock.section.json` |
| Output: board contract | `.embedded-agent/board.yaml` |

## Usage

```bash
python scripts/clock_build.py --workspace .
```

## Notes

See [SKILL.md](SKILL.md) for the `clock` section structure.
