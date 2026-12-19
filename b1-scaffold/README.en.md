# b1-scaffold

**Stage B1 · Code generation**

Project scaffold skill: generates a buildable STM32 HAL four-layer skeleton from
phase-A hardware facts; `board_config.h` compiles pin/clock/baudrate facts into
macros, eliminating hard-coded values.

## Features

- Four-layer directories: `bsp/` (drivers), `interface/` (abstract interfaces), `app/`
  (business placeholder), `scheduler/` (empty super-loop scheduler)
- `board_config.h`: hardware constant macros from circuit_facts / power / clock
  sections; `guessed` pins carry a pending-confirmation comment
- `ARCHITECTURE.md`: scheduling tier decision (≤5 tasks → super-loop) and layer rules
- `CMakeLists.txt` + `CMakePresets.json` bare-metal build files (`--preset default`
  builds out of the box)
- `hal/` HAL config template (module switches, clock macros referencing
  board_config.h); the HAL library is user-supplied and never bundled
- Idempotent: existing files are not overwritten unless `--force`

## Requirements

- Python 3.10+ (generator uses the standard library only)
- For building: arm-none-eabi-gcc + cmake + ninja + STM32CubeF1 (user-supplied, see
  `hal/README.md`)
- Startup file and linker script are derived from `STM32_DEVICE`; switching the
  part number means changing that one variable

## Inputs

| Source | Path |
|---|---|
| Hardware facts | `.embedded-agent/schematic/circuit_facts.json` (required) |
| Power / clock sections | `.embedded-agent/schematic/power.section.json` / `clock.section.json` |
| Requirements | `.embedded-agent/requirements.md` (affects scheduling tier) |

## Outputs

`firmware/` by default; the `b1-scaffold` entry in `.embedded-agent/state.json`
stores pointers and counters.

## Usage

```bash
python scripts/scaffold_build.py --workspace . [--project-dir firmware] [--force]
```

## Notes

Read b0-standard before generating; b2-driver adds peripheral stubs; b3-validate
checks the result.
