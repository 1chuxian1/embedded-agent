# a1-schematic

**Stage A1 · Data input**

Schematic reading skill: parse Altium, KiCad or PDF schematics into an EDA-agnostic netlist.

## Features

- Parse Altium `.SchDoc` / `.PrjPcb` (via `altium-monkey`)
- Parse KiCad `.kicad_sch` (pure standard library, no third-party dependency)
- Parse PDF schematics (text-layer inference, with confidence and manual review hints)
- Emit a unified netlist of components, nets and pin-level connectivity

## Requirements

- Python 3.10+
- Altium input: `altium-monkey` (AGPL-3.0, optional, not redistributed)
- PDF input: `pdfplumber` (optional)
- Schema validation: `jsonschema` (optional; skipped with a warning if absent)

## Configuration

Project-level config in `.embedded-agent/config.json`:

```json
{
  "a1-schematic": {
    "schematic_path": "hardware/board.SchDoc",
    "eda_tool": "altium",
    "output_dir": ".embedded-agent/schematic"
  }
}
```

| Field | Required | Description |
|---|---|---|
| `schematic_path` | yes | Schematic path |
| `eda_tool` | no | `altium` / `kicad` / `pdf`; inferred from extension if omitted |
| `output_dir` | no | Output directory, defaults to `.embedded-agent/schematic` |

## Outputs

- `.embedded-agent/schematic/netlist.json`: the unified netlist (see [schemas/netlist.schema.json](schemas/netlist.schema.json))
- `a1-schematic` entry in `.embedded-agent/state.json`: paths and statistics only

## Usage

```bash
python scripts/schematic_build.py --workspace .
```

## Notes

See [SKILL.md](SKILL.md) for the netlist contract.
