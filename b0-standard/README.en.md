# b0-standard

**Stage B0 · Lifecycle-wide coding constraint**

Architecture and coding standard skill: defines the four-layer boundaries, coding
principles, pitfall list, naming conventions and scheduling decision table.
Knowledge-only skill with no scripts; every embedded C file (generated or hand-written)
must conform before it lands.

## Features

- Four-layer architecture (bsp/interface/app/scheduler) with per-layer allow/forbid lists
- Five coding principles and six pitfall scenarios, each mapped to actionable rule items
- Naming conventions, `board_config.h` output rules, scheduling decision table
- Post-write review checklist (mirrored by b3-validate lint rules)

## Usage

Read before generating scaffolds, drivers, validating code, or hand-writing business logic:

- Entry point: [SKILL.md](SKILL.md)
- Layer boundaries: [references/architecture.md](references/architecture.md)
- Review checklist: [references/review-checklist.md](references/review-checklist.md)

## Notes

- Machine validation lives in b3-validate; this skill provides the standard text only
- Idea source and rewrite statement: [references/sourcing.md](references/sourcing.md)
