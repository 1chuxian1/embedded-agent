# b2-driver

**Stage B2 · Code generation**

Peripheral driver stub skill: generates "abstract interface + BSP stub" pairs from
the hardware facts. Stubs contain only TODOs and error codes so the project stays
buildable.

## Features

- Role mapping: `uart_tx/uart_rx → uart` (same instance merged into one driver),
  `spi`, `i2c`, `can`, `adc`, `pwm`
- Three files per device: `interface/<device>_api.h` (pure interface) + `bsp/bsp_<device>.h`
  + `bsp/bsp_<device>.c` (stub)
- Stub headers carry pin provenance comments back to phase-A facts; interface
  headers never include HAL
- The gpio pair belongs to b1-scaffold; power/clock/reset roles generate no driver
- Idempotent: existing files are not overwritten unless `--force`

## Requirements

- Python 3.10+ (standard library only)

## Inputs

| Source | Path |
|---|---|
| Hardware facts | `.embedded-agent/schematic/circuit_facts.json` |
| Project skeleton | `<project>/board_config.h` (from b1-scaffold) |

## Outputs

Driver pairs under `interface/` and `bsp/`; the `b2-driver` entry in `.embedded-agent/state.json`.

## Usage

```bash
python scripts/driver_build.py --workspace . [--project-dir firmware] [--force]
```

## Notes

Read b0-standard before generating; b3-validate checks the result.
