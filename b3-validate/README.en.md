# b3-validate

**Stage B3 · Generate-then-verify**

Generated-code validation skill: runs machine-checkable architecture lint on the
four-layer project (rules derived from b0-standard), optionally triggers c1-gcc
build integration, and feeds errors back to b1/b2.

## Features

- Six lint rules: layer violation (error), interface purity (error), BSP boundary
  (error), IRQ blacklist (error), magic numbers (warning), include cycles (error)
- `--compile` triggers c1-gcc build integration (configure, then build; preset
  defaults to `default`); gracefully degrades to skipped with guidance when the
  toolchain is unavailable or unconfigured
- Exit code 1 on errors, 0 on pass; results recorded in state for w1 orchestration

## Requirements

- Python 3.10+ (lint uses the standard library only)
- Build integration (optional): arm-none-eabi-gcc + STM32CubeF1 (user-supplied)

## Inputs

| Source | Path |
|---|---|
| Generated project | `<project>` (default firmware) |

## Outputs

Validation JSON (stdout) and the `b3-validate` entry in `.embedded-agent/state.json`.

## Usage

```bash
python scripts/validate_build.py --workspace . [--project-dir firmware] [--compile]
```

## Notes

Rule text lives in b0-standard; the layer/IRQ/hard-coded rules map one-to-one to
this skill's lint checks.
