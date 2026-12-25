<!-- Three-way entry, kept in sync with the profile page 1chuxian1/1chuxian1 -->

## 🧭 First time here? Pick one of three

| Who you are | Where to go |
|:--|:--|
| **Just want to use it** | **[embedded-agent Desktop](https://github.com/1chuxian1/embedded-agent-desktop/releases/latest)** → download `embedded-agent-Desktop-*-x64-Setup.exe`, install and run; all 23 skills are bundled |
| **Already have your own agent stack** | **[embedded-agent](https://github.com/1chuxian1/embedded-agent)** (this repo) → 23 skills, install with `npx skills add https://github.com/1chuxian1/embedded-agent -g -y` into Claude Code / Codex / TRAE / Cursor |
| **Want to fork, extend or package** | **[embedded-agent-dsh](https://github.com/1chuxian1/embedded-agent-dsh)** → DSH plugin bundle (`plugin/`) and brand/persona overlay (`overlay/`); the `FORK.md` deviation ledger is not published yet — request it via Issue |

You are in **embedded-agent** — the skill source of the three repositories; the other two build on the skills here.

<img src="./docs/assets/four-stage-loop.svg" alt="Four-stage loop: A hardware facts, B code generation, C build and flash, D debug and observe" width="680">

The three repositories are three delivery forms of one thing: **the skills repo is the single source of truth**, the plugin packages them for DeepSeek Harness, and Desktop is the plugin plus a desktop shell shipped as an installer.
A runnable minimal example lives in **[examples/demo-project](./examples/demo-project/README.md)**: one STM32F103C8 demo board, schematic → ELF in three steps.

All design notes and product demos are posted on the WeChat Official Account "石头AI工程笔记" (Stone AI Engineering Notes) — search that name in WeChat, or scan the QR code at the bottom.

---

<div align="center">

[简体中文](./README.md) | English

# embedded-agent — Embedded Development & Debugging Skills

**Give AI coding assistants direct control over compilers, debuggers, and communication buses — completing the full loop from code generation to hardware verification.**

[![MIT License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/status-active-success?style=flat-square)]()
[![Stars](https://img.shields.io/github/stars/1chuxian1/embedded-agent?style=flat-square)](https://github.com/1chuxian1/embedded-agent/stargazers)
[![CI](https://github.com/1chuxian1/embedded-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/1chuxian1/embedded-agent/actions/workflows/ci.yml)

[![Claude Code](https://img.shields.io/badge/Claude_Code-black?style=flat-square&logo=anthropic&logoColor=white)](https://claude.ai/code)
[![OpenAI Codex CLI](https://img.shields.io/badge/OpenAI_Codex_CLI-412991?style=flat-square&logo=openai&logoColor=white)](https://github.com/openai/codex)
[![TRAE](https://img.shields.io/badge/TRAE-0078D4?style=flat-square)](https://trae.ai)
[![Cursor](https://img.shields.io/badge/Cursor-000?style=flat-square&logo=cursor&logoColor=white)](https://cursor.sh)
[![Kiro](https://img.shields.io/badge/Kiro-232F3E?style=flat-square&logo=amazon&logoColor=white)](https://kiro.ai)

</div>

---

> [!NOTE]
> **Attribution**: This project is a derivative of [zhinkgit/embeddedskills](https://github.com/zhinkgit/embeddedskills) (MIT License), originally created by [luhao200](https://github.com/zhinkgit). Many thanks to the original author for the complete design and implementation.
> This is an independently maintained fork. It is **not affiliated with, nor endorsed by**, the upstream project. Changes and issues in this repository are the responsibility of [1chuxian1](https://github.com/1chuxian1) — please do not report fork-specific issues upstream.

## Why This Project

Large models can already read a codebase, write usable drivers and application code, and understand compiler errors well enough to fix them. The real bottleneck in embedded development is not writing code — it is everything around it: build, flash, debug, and verify require moving information between compilers, programmers, and serial tools, and those steps are still manual.

embedded-agent targets exactly that gap — letting AI drive those tools and chaining the whole path into a closed loop from hardware understanding to verification. The path is split into 5 phases:

| Phase | Status | Current gap |
|:---:|---|---|
| **A** Hardware | ✅ Implemented | — |
| **B** Codegen | ✅ Implemented | b0–b3 pipeline shipped (standard / scaffold / drivers / validation) |
| **C** Build & Flash | ✅ Implemented | — |
| **D** Debug & Observe | ✅ Implemented | — |
| **E** Verify & Ship | ⬜ Planned | Assertion set, regression flow, release action |

**A, B, C, and D are usable today**, covering the full path from schematic to generated firmware, build/flash, and observation; E has design goals only. Phase boundaries, reserved skills, and how to contribute are covered in "Phase Model: A → E" below.

---

## ✨ Core Advantages

### 🆓 Completely Free, No AI Tool Lock-in

This project is fully open source and free (MIT license). Any AI tool that supports the Skill / CLAUDE.md / Rules protocol can use it directly, including but not limited to:

- **Claude Code**
- **OpenAI Codex CLI**
- **TRAE**
- **Cursor, Kiro, Windsurf** and other tools supporting the Skill protocol

No paid subscriptions required for any additional services. Switch AI tools freely.

---

### ⚡ Simple to Use, No Project Migration Required

**Works directly on your existing projects — no changes to any project files.** Supports mainstream build systems and debuggers in the industry:

| Dimension | Supported Range |
|------|-------|
| **Build Systems** | Keil MDK projects, CMake projects, EIDE projects, Jieli Makefile SDK |
| **Debuggers** | J-Link (SEGGER), CMSIS-DAP / DAPLink |
| **Flash Frameworks** | OpenOCD, probe-rs compatible toolchain, Jieli USB upgrade tool |
| **Communication Buses** | Serial (UART), CAN / CAN-FD, Ethernet |

One-command install, AI automatically detects project type and starts working:

```bash
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

---

### 🔌 Supported Chips

Build, flash, and debug backends are **decoupled from specific chips**: the model is determined by your project, local toolchain, and probe — not baked into this repository. The table therefore separates "how it is supported" from "what has been verified".

| Backend | How chips are supported | Coverage | Verification |
|---|---|---|---|
| **c1-keil** | Reads Device from `.uvprojx`, calls local `UV4.exe` | Any ARM part covered by the installed DFP | No specific model sample in repo |
| **c1-gcc** | CMake + `arm-none-eabi-` toolchain | ARM Cortex-M / R / A, depending on toolchain and linker script | Same as above |
| **c1-eide** | EIDE project + configured builder | Depends on the compiler selected in EIDE | Same as above |
| **c1-aw313** | Dedicated; chip fixed in the Jieli SDK | Jieli AW31X family: **AW31N** (BLE 5.4) / **AW313N**, board `bd47`, `CHIP_NAME=AW31N` | ✅ Real build verified against the vendor SDK |
| **c2-jlink** | `device` name passed to J-Link | Any part in SEGGER's supported list | — |
| **c2-openocd** | `board` / `interface` + `target` passed through | Any part covered by OpenOCD target scripts | — |
| **c2-probe-rs** | `chip` name passed to probe-rs | Any part in probe-rs' target list | — |

In other words: STM32, GD32, N32, CH32, AT32, nRF, ESP32 and similar parts work through the matching build and flash backends as long as the local toolchain, DFP, or OpenOCD target is available. This repository does not maintain a chip list or do chip-level adaptation — that is where its generality comes from, and it also means whether a specific chip works depends on your environment.

Jieli AW31X is the one exception: the toolchain, make wrapper, and flash keys are all fixed by the official SDK, so `c1-aw313` / `c2-jieli-isd` serve only this family. See "External Dependencies" below for the tools each backend needs.

---

## Phase Model: A → E

Skills are organised around the full embedded development loop. **The letter is the phase, the number is the functional step inside it**; when a step has several tool implementations, they share the number and are picked one-of-N. The orchestration layer uses the `W` prefix and spans A / B / C / D.

```text
A   Hardware      schematic / netlist → board description              a1 → a5 chain
B   Codegen       board description + requirements → buildable project b0 → b3 pipeline
C1  Build         c1-keil / c1-gcc / c1-eide / c1-aw313               pick one
C2  Flash         c2-jlink / c2-openocd / c2-probe-rs / c2-jieli-isd  pick one
D1  Observe       d1-serial / d1-can / d1-net                         listen to the device
D2  Interact      d2-ssh / d2-terminal                                log in and drive it
E   Verify/Ship   unit tests / HIL regression / archive / release      planned
W1  Orchestrate   w1-workflow                                         chains A / B / C / D
```

| Phase | Goal | Output | Status |
|:---:|---|---|:---:|
| **A** Hardware | Read the schematic: parts, pin muxing, power and reset sequencing | Board description (pins / peripherals / clocks) | ✅ Implemented |
| **B** Codegen | Generate project skeleton, drivers, and app logic from the board description | Compilable project | ✅ Implemented |
| **C** Build & Flash | Compile, link, produce an image, write it to the device | Firmware image + flash result | ✅ Implemented |
| **D** Debug & Observe | Explain device behaviour: probe debug, serial logs, bus traffic, packet capture, remote access | Root cause or verification result | ✅ Implemented |
| **E** Verify & Ship | Host-side unit tests, hardware-in-the-loop regression, archiving and release | Shippable firmware + report | ⬜ Planned |

Directory naming, `SKILL.md` conventions, and CI checks are described in the [Skill Template Reference](docs/skill-template-reference.md); skill capabilities and subcommands are listed in the phase sections below.

---

## Phase A · Hardware Understanding

**Goal**: let AI understand the board before touching code — extract board-level facts from schematics, netlists and pin tables, producing the "board description" that both code generation and debugging depend on.

**Expected output**:

| Output | Content |
|---|---|
| Pin mux table | Peripheral function, pull-up/down, mux conflicts, default level per pin |
| Peripheral list | Part numbers, bus addresses, IRQ numbers, key timing parameters |
| Power & reset | Supply domains, power sequencing, reset sources, boot modes |
| Clock tree | Crystal frequency, PLL configuration, bus clocks |

**Phase A skills** (a1 → a5 chained, outputs converge into `board.yaml`):

| Step | Skill | Responsibility | Output |
|:---:|---|---|---|
| A1 | **a1-schematic** | Schematic / netlist parsing (Altium / KiCad / PDF) | `.embedded-agent/schematic/netlist.json` |
| A2 | **a2-circuit** | Coverage gate, circuit-invariant checks, pin role inference (electrical topology first) + open questions | `.embedded-agent/schematic/circuit_facts.json`, `open_questions.json` |
| A3 | **a3-pinmap** | Pin mapping, assembles `board.yaml` | `pins` section of `.embedded-agent/board.yaml` |
| A4 | **a4-power** | Power rails and reset sources | `power` section of `.embedded-agent/board.yaml` |
| A5 | **a5-clock** | Clock tree (HSE / LSE) | `clock` section of `.embedded-agent/board.yaml` |

**Input formats**: Altium `.SchDoc`/`.PrjPcb`, KiCad `.kicad_sch`, PDF schematics. Altium parsing uses the optional `altium-monkey` (AGPL-3.0, not redistributed); KiCad parsing is pure standard library; PDF parsing is text-layer inference.

**Chip pin definition**: A2 reads the hand-maintained `.embedded-agent/schematic/chip_pins.json` for the coverage gate and conflict checks; inference rules live in `a2-circuit/rules.json` and can be adapted to a board's naming conventions.

> Status: ✅ Implemented (a1–a5). `board.yaml` is the phase A aggregate, located at `.embedded-agent/board.yaml`.

---

## Phase B · Code Generation

**Goal**: turn "board description + requirements" into a compilable project, instead of having AI guess register addresses and clock settings from scratch.

**Skills**:

| Stage | Skill | Role | Output |
|:---:|---|---|---|
| B0 | **b0-standard** | Architecture & coding standard (knowledge-only, **lifecycle-wide**) | Four-layer boundaries, five coding principles, pitfall list, naming, scheduling tier decision |
| B1 | **b1-scaffold** | Project skeleton | Four-layer directories, `board_config.h` (sole hardware-constant outlet), empty scheduler, `ARCHITECTURE.md`, CMakeLists |
| B2 | **b2-driver** | Peripheral driver stubs | `interface/<device>_api.h` + `bsp/bsp_<device>.c/.h` pairs per role (uart/spi/i2c/can/adc/pwm) |
| B3 | **b3-validate** | Generate-then-verify | Six lint rules (layer violation / interface purity / BSP boundary / IRQ blacklist / magic numbers / include cycles) + optional c1-gcc build integration |

**Orchestration**: `w1-workflow generate-firmware` chains b1→b2→b3 in one command (fails early with a pointer to verify-hardware when `circuit_facts.json` is missing); add `--compile` to let b3 also run the real build.

**Generate-and-check by construction**: b1/b2 output follows b0-standard — four-layer
architecture (bsp/interface/app/scheduler), hardware constants only via `board_config.h`,
interrupts only posting events; b3 re-checks with machine lint. Business logic is left
for AI conversation (also bound by b0; run the
[review checklist](b0-standard/references/review-checklist.md) before landing).

**First-batch scope**: STM32 (F1/F103 + HAL). The HAL library is copyright ST and never
bundled — users provide it (see `hal/README.md` in the generated project). Build
integration needs arm-none-eabi-gcc + CMake + Ninja; with STM32CubeIDE installed, all
three live under its `plugins/` directory — put the paths into the c1-gcc config
(`toolchain_path` accepts multiple dirs separated by `;`, `env` can pass through
`STM32HAL_DIR`). The real build integration has been verified in practice.

> Status: ✅ Implemented. Delivery boundary: "buildable skeleton + driver stubs + empty
> scheduler"; business logic and the RTOS tier are done in conversation as needed.

---

## Phase C · Build & Flash (Implemented)

Phase C answers two questions: **does the code compile**, and **does the built image reach the device**. It maps to two functional steps, C1 Build and C2 Flash, each with several interchangeable tool backends.

### C1 Build

| Skill | What It Does | Main Subcommands |
|:---:|---|---|
| **c1-keil** | Keil MDK project scan, Target enumeration, compile, rebuild, clean | `scan` `targets` `build` `rebuild` `clean` `flash` |
| **c1-gcc** | CMake-based GCC project configuration, compile, size analysis | `scan` `presets` `configure` `build` `rebuild` `size` |
| **c1-eide** | EIDE project scan, configuration discovery, build, and size analysis | `scan` `configs` `build` `rebuild` `clean` `size` |
| **c1-aw313** | Jieli AW31N/AW313N Makefile SDK build + flash image (`app.bin`) + firmware packaging (`jl_isd.fw` / `update.ufw`), log parsing, size analysis | `scan` `targets` `build` `clean` `size` `verify` |

Covered build systems: Keil MDK projects, CMake projects, EIDE projects, and the Jieli private-toolchain Makefile SDK.

**Dependencies**: Keil MDK (`UV4.exe`); CMake + Ninja/Make + ARM GNU Toolchain; EIDE extension; Jieli pi32 toolchain (`C:/JL/pi32/bin`) with the SDK-bundled `tools/utils`.

### C2 Flash

| Skill | What It Does | Main Subcommands |
|:---:|---|---|
| **c2-jlink** | Flash, read/write memory/registers, RTT/SWO, GDB debug | `flash` `read-mem` `write-mem` `regs` `rtt` `swo` + GDB |
| **c2-openocd** | Flash, erase, GDB/Telnet, Semihosting/ITM | `flash` `erase` `reset` `gdb-server` `semihosting` `itm` |
| **c2-probe-rs** | Probe discovery, flashing, reset, memory access, GDB debug, RTT | `list` `info` `flash` `erase` `reset` `read-mem` `write-mem` `gdb` `rtt` |
| **c2-jieli-isd** | Jieli USB upgrade-tool flashing and firmware packaging (AW31N only, flash only) | `status` `plan` `flash` |

**Dependencies**: SEGGER J-Link Software + `arm-none-eabi-gdb`; OpenOCD + debugger drivers (ST-Link / CMSIS-DAP / DAPLink / FTDI); probe-rs CLI; Jieli USB upgrade tool with the SDK-bundled `isd_download.exe` / `ufw_maker.exe`.

> [!TIP]
> `Keil / GCC / EIDE` and `J-Link / OpenOCD / probe-rs` can be freely combined orthogonally — multiple combinations work out of the box. Jieli AW313 uses a fixed pair: `c1-aw313` (build + image + firmware packaging) → `c2-jieli-isd` (flash only), orchestrated by `w1-workflow`.

> [!WARNING]
> On Windows, using `probe-rs` with `J-Link` typically requires switching the probe driver to `WinUSB`, which can break the official SEGGER tooling. If you still rely on the SEGGER toolchain, prefer `c2-jlink`.

### Configuration & Artifacts for Phase C

**Three-layer configuration**, override as needed, priority from high to low:

```
CLI args  ──►  skill/config.json (tool paths, local hardware params)
          ──►  .embedded-agent/config.json (target chip, interface, log dirs)
          ──►  .embedded-agent/state.json (last build/flash/debug record)
          ──►  Defaults
```

> [!NOTE]
> Directory names, `SKILL.md` `name` fields, `.embedded-agent/config.json` section names, and CLI values
> such as `--build-backend` all use the same phase-prefixed names (`c` build/flash, `d` debug and observe,
> `w` orchestration). There is exactly one naming scheme, with no aliases or mapping tables.

**First project setup**: installing all skills only installs scripts; local toolchain paths and chip models still need to be supplied. `build` runs a read-only preflight check first — if anything is missing it **does not compile** and returns a `config_required` question list (each item says what to ask and which file to write). You can also preview the config skeleton with `w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json`. Chip models, board combinations, and flash addresses are never guessed. See the [Getting Started Guide](docs/getting-started.en.md) and [Runtime Resolution Spec](docs/runtime-resolution-spec.md).

**Unified log and artifact directories:**

```
workspace/
└── .embedded-agent/
    ├── config.json     ← Project config (chip, interface, preferred backends)
    ├── state.json      ← Last build/flash/debug record
    ├── build/          ← Build logs and hex/bin artifacts
    └── logs/
        ├── serial/     ← Serial monitor logs
        ├── can/        ← CAN message logs
        └── net/        ← Network capture files
```

---

## Phase D · Debug & Observe (Implemented)

Phase D answers: **what is the device actually doing**. There are two paths — listen to the device, or connect in and drive it.

### D1 Passive Observation

| Skill | What It Does | Main Subcommands |
|:---:|---|---|
| **d1-serial** | Scan serial ports, real-time monitor, send data, hex view | `scan` `monitor` `send` `hex` `log` |
| **d1-can** | CAN/CAN-FD monitoring, send frames, DBC decode, statistics | `scan` `monitor` `send` `decode` `stats` |
| **d1-net** | Packet capture analysis, connectivity test, port scan, traffic stats | `capture` `analyze` `ping` `scan` `stats` |

**Dependencies**: pyserial + USB-to-serial driver; python-can + cantools; Wireshark (tshark) + Npcap.

### D2 Interactive Access

| Skill | What It Does | Main Subcommands |
|:---:|---|---|
| **d2-ssh** | SSH config, environment resolution, read-only probes, remote commands, transfers, jump hosts, and tunnels | `list` `find` `resolve` `show` `add` + exec/probe/transfer/tunnel |
| **d2-terminal** | Bidirectional serial, SSH, and local shell sessions | `start` `send` `read` `attach` `stop` |

**Dependencies**: OpenSSH client (`ssh` / `scp` / `ssh-keygen`); the serial backend also needs pyserial.

### Scope of Phase D

Phase D currently covers **observation channels**: `d1-*` passive (serial / CAN / packet capture), `d2-*` interactive (SSH / terminal sessions). CPU-level debugging — breakpoints, stepping, registers, stack traces — still lives in `c2-*` and has no directory of its own yet.

---

## Phase E · Verify & Ship (Planned)

**Goal**: turn "it runs" into "it ships" — replace eyeball confirmation with repeatable verification, and manual file copying with an archiving and release process.

**Expected output**:

| Output | Content |
|---|---|
| Host-side unit tests | Application logic runs on PC without the target board |
| Hardware-in-the-loop regression | Test cases run on the target, results collected via serial or probe and asserted |
| Version archiving | Firmware + config + test report packaged, build provenance traceable |
| Release | Version number, changelog, OTA package generation |

**Planned skills** (names reserved, not implemented): `e1-unittest` (host-side tests), `e2-hil` (hardware-in-the-loop regression), `e3-release` (archiving and release).

**What works today**: Phase C's `size` / `verify` performs build-artifact self-checks, and Phase D collects serial and bus data; there is no assertion set, no regression flow, and no archiving or release action.

> Status: ⬜ Planned.

---

## W1 · Orchestration (spans A / B / C / D, Implemented)

| Skill | What It Does | Main Subcommands |
|:---:|---|---|
| **w1-workflow** | Auto-detect project → Select toolchain → Orchestrate full flow | `init` `preflight` `plan` `build` `build-flash` `build-debug` `observe` `verify-hardware` `generate-firmware` `diagnose` |

- **Discovery and selection**: scans the workspace for Keil / GCC / EIDE / Jieli Makefile projects, choosing build and flash backends from config or a single candidate; multiple candidates return a list instead of guessing.
- **A / B chain orchestration**: `verify-hardware` chains a1→a5 to produce `board.yaml`; `generate-firmware` chains b1→b2→b3 to generate the project (`--compile` adds the real build), intercepting early with guidance when a prerequisite artifact is missing.
- **Chaining**: passes artifact paths through `.embedded-agent/state.json` between build, flash, debug, and observe, avoiding repeated parsing.
- **First project setup**: `preflight` performs a read-only check (what's missing, which file to write), `init` generates the config skeleton; `build` runs the check first and refuses to compile when config is incomplete.
- **Aggregation**: collects the JSON results of underlying skills into a per-stage conclusion and reports which stage failed.

AW313 example: `workflow_run.py build-flash --build-backend c1-aw313 --flash-backend c2-jieli-isd`.

A→B→C end-to-end example (schematic to firmware, verified in practice):

```bash
python workflow_run.py verify-hardware   --workspace <workspace>   # a1→a5, produces board.yaml
python workflow_run.py generate-firmware --workspace <workspace> --compile   # b1→b3 + real build
python workflow_run.py build             --workspace <workspace>   # c1 build (size analysis: c1-gcc)
```

---

## Installation

### Method 1: npx (Recommended)

```bash
# One-click install all skills
npx skills add https://github.com/1chuxian1/embedded-agent -g -y

# Install only specific skill
npx skills add https://github.com/1chuxian1/embedded-agent --skill c2-openocd -g -y

# Management
npx skills ls -g        # List installed
npx skills update -g    # Update to latest
npx skills remove -g    # Remove
```

### Method 2: Direct Clone

```bash
# Claude Code (global)
git clone https://github.com/1chuxian1/embedded-agent.git ~/.claude/skills/embedded-agent

# Codex (global)
git clone https://github.com/1chuxian1/embedded-agent.git ~/.codex/skills

# Codex (current project only)
git clone https://github.com/1chuxian1/embedded-agent.git .codex/skills
```

> [!NOTE]
> **[→ Full Installation & Usage Guide](docs/getting-started.en.md)** — includes screenshot demonstrations and configuration instructions.

---

## External Dependencies

The skills themselves are plain Python scripts — the tools below are what actually does the work. **Nothing fails silently**: `w1-workflow`'s preflight lists missing items as a to-confirm checklist before build/flash, or the relevant skill returns `*_not_found`.

| Phase | Skill | Install | Notes |
|:---:|---|---|---|
| A1 | **a1-schematic** | Altium input: `altium-monkey` (AGPL-3.0) · PDF input: `pdfplumber` | Optional; only that format is disabled without it. KiCad input needs nothing |
| A2–A5 | **a2-circuit** / **a3-pinmap** / **a4-power** / **a5-clock** | None (pure standard library) | `chip_pins.json` is hand-maintained |
| B0–B3 | **b0-standard** / **b1-scaffold** / **b2-driver** / **b3-validate** | lint: none (pure standard library) · build integration: arm-none-eabi-gcc + cmake + ninja + STM32CubeF1 | Toolchain and HAL are user-supplied; with STM32CubeIDE installed, all three live under its `plugins/` directory. Put paths in `.embedded-agent/config.json` under `c1-gcc` (`cmake_exe` / `toolchain_path`) plus env var `STM32HAL_DIR`; `--compile` degrades gracefully when unset |
| C1 | **c1-keil** | Keil MDK (`UV4.exe`) | Put the path in `c1-keil/config.json` as `uv4_exe`, or make sure it is on PATH |
| C1 | **c1-gcc** | CMake · Ninja/Make · ARM GNU Toolchain (`arm-none-eabi-`) | Driven by `CMakePresets.json`; `config.json` accepts `toolchain_path` (multiple dirs via `;`) and an `env` passthrough, so PATH changes are not required |
| C1 | **c1-eide** | The EIDE extension plus whichever compiler it is configured with | Uses `unify_builder.exe` |
| C1 | **c1-aw313** | Jieli pi32 toolchain (`C:/JL/pi32/bin`: clang + `q32s-lto-wrapper`) and the SDK's own `tools/utils` (`make.exe` / `true.exe` / `fixbat.exe`) | Ships with the Jieli SDK; works even when not on PATH — the script injects it |
| C2 | **c2-jlink** | SEGGER J-Link Software · `arm-none-eabi-gdb` | On Windows, prefer an absolute path for `JLink.exe`: the name on PATH may resolve to the JDK tool of the same name |
| C2 | **c2-openocd** | OpenOCD · Debugger drivers (ST-Link / CMSIS-DAP / DAPLink / FTDI) | `board` / `target` depend on the OpenOCD scripts |
| C2 | **c2-probe-rs** | probe-rs CLI · `arm-none-eabi-gdb` | |
| C2 | **c2-jieli-isd** | The SDK's own `isd_download.exe` / `ufw_maker.exe` · USB upgrade-tool driver | The target board must be in programming mode |
| D1 | **d1-serial** | pyserial · USB-to-serial driver | |
| D1 | **d1-can** | python-can · cantools · pyserial · USB-CAN driver | |
| D1 | **d1-net** | Wireshark (`tshark`) · Npcap | |
| D2 | **d2-ssh** | OpenSSH client (`ssh` / `scp` / `ssh-keygen`) | |
| D2 | **d2-terminal** | pyserial for the serial backend · OpenSSH client for the SSH backend | |
| W1 | **w1-workflow** | No dependencies of its own; drives the skills above | Orchestration only |

> **Python**: 3.10+. Skill scripts use the standard library only — apart from CAN, serial, terminal's serial backend, and A1's optional format dependencies, no `pip install` is needed. This repository's test suite passes on Python 3.13.

> **Minimum set**: for "build → flash → read logs", one chain is enough. For STM32-class parts use Keil or CMake with J-Link/OpenOCD, then add `pyserial`; for Jieli AW31N / AW313N the SDK's bundled toolchain is all you need.

> [!WARNING]
> On Windows, using `probe-rs` with `J-Link` typically requires switching the probe driver to `WinUSB`, which can break the official SEGGER tooling. If you still rely on the SEGGER toolchain, prefer `c2-jlink`.

---

## How It Works

Three key designs enable true autonomous AI closed-loop:

<details>
<summary><b>① Wrap CLI Tools</b></summary>

Each Skill is a set of Python scripts that convert underlying tools (UV4.exe, cmake, JLink.exe, openocd, probe-rs, tshark, etc.) CLI parameters and interactive flows into structured subcommands, allowing AI to call these tools like functions.

</details>

<details>
<summary><b>② Expose to AI via SKILL.md</b></summary>

Each Skill directory contains a `SKILL.md` that describes capabilities, subcommands, and usage scenarios in natural language. After reading it, AI can invoke correctly — **no additional training or configuration needed**, any AI tool supporting the Skill protocol works out of the box.

</details>

<details>
<summary><b>③ Unified JSON Output Drives Next Decisions</b></summary>

All scripts return a unified JSON structure that AI parses directly for status, summary, and recommendations to autonomously decide next actions:

```json
{
  "status": "ok | error",
  "action": "build",
  "summary": "Build successful, 0 errors, 2 warnings",
  "details": { "warnings": ["unused variable 'x' at main.c:42"] },
  "artifacts": { "hex": ".embedded-agent/build/output.hex" },
  "next_actions": ["flash to device"]
}
```

</details>

---

## Progress

**By phase:**

| Phase | Status | Notes |
|:---:|:---:|---|
| A Hardware | ✅ Implemented | a1–a5 full chain (unit tests + end-to-end verified) |
| B Codegen | ✅ Implemented | b0–b3 pipeline (unit + end-to-end + real-toolchain build integration verified) |
| C Build & Flash | ✅ Implemented | `c1-eide` pending test; `c2-jieli-isd` pending hardware test |
| D Debug & Observe | ✅ Implemented | `d1-can` pending test; `d2-terminal` pending hardware test |
| E Verify & Ship | ⬜ Planned | No skill directory |
| W1 Orchestration | ✅ Implemented | A / B chains (verify-hardware / generate-firmware) and all C / D backends wired in |

**By skill:**

| Phase | Skill | Status |
|:---:|:---:|:---:|
| A1 | **a1-schematic** | ✅ Tested (KiCad/unit tests; Altium pending real schematic; PDF pending manual-review loop) |
| A2 | **a2-circuit** | ✅ Tested |
| A3 | **a3-pinmap** | ✅ Tested |
| A4 | **a4-power** | ✅ Tested |
| A5 | **a5-clock** | ✅ Tested |
| B0 | **b0-standard** | ✅ Tested (knowledge-only skill; standard text + source statement) |
| B1 | **b1-scaffold** | ✅ Tested (unit tests + full-pipeline e2e) |
| B2 | **b2-driver** | ✅ Tested (unit tests + full-pipeline e2e) |
| B3 | **b3-validate** | ✅ Tested (lint unit tests + real-toolchain build integration verified) |
| C1 | **c1-keil** | ✅ Tested |
| C1 | **c1-gcc** | ✅ Tested |
| C1 | **c1-eide** | 🔧 Pending test |
| C1 | **c1-aw313** | ✅ Tested (real build + unit tests) |
| C2 | **c2-jlink** | ✅ Tested |
| C2 | **c2-openocd** | ✅ Tested |
| C2 | **c2-probe-rs** | ✅ Tested |
| C2 | **c2-jieli-isd** | 🔧 Pending hardware test (logic and unit tests verified) |
| D1 | **d1-serial** | ✅ Tested |
| D1 | **d1-can** | 🔧 Pending test |
| D1 | **d1-net** | ✅ Tested |
| D2 | **d2-ssh** | ✅ Tested |
| D2 | **d2-terminal** | 🔧 Pending hardware test |
| W1 | **w1-workflow** | ✅ Tested |

**Backends still to support** (fall under existing phases, not new phases): `platformio` (Phase C build), `pyocd` (Phase C flash / Phase D debug).

---

## Follow the WeChat Official Account

Follow the WeChat Official Account "石头AI工程笔记" (Stone AI Engineering Notes) to discuss embedded AI development and this project:

![WeChat Official Account QR code](./docs/Zassets/wechat-oa-qr.png)

---

> Found an issue? Open a [GitHub Issue](https://github.com/1chuxian1/embedded-agent/issues). PRs are welcome.
