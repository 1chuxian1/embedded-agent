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

## ✨ Three Core Advantages

### 🔁 Embedded AI Workflow Closed Loop

Embedded development has a gap that pure software development doesn't have: writing code is just the beginning — compiling, flashing, and debugging all require human intervention at every step.

> AI modifies code → **You** manually compile → **You** manually flash → **You** copy errors to AI → AI fixes → **You** compile again...

**embedded-agent hands this loop over to AI:**

```mermaid
flowchart TD
    A["💬 Requirements Discussion"] --> B["✍️ Code Generation & Optimization"]
    B --> C["🔨 Auto Compile c1-keil build / c2-gcc build"]
    C -->|Errors| D["🤖 AI Reads Compiler Errors"]
    D --> B
    C -->|Success| E["⚡ Auto Flash c5-openocd flash / c4-jlink flash / c6-probe-rs flash"]
    E --> F["🔬 Auto Debug & Verify"]
    F -->|Anomaly| G["🤖 AI Reads Debug Info"]
    G --> B
    F -->|Normal| H["✅ Submit Final Code"]

    style A fill:#4CAF50,color:#fff
    style H fill:#4CAF50,color:#fff
    style C fill:#2196F3,color:#fff
    style E fill:#2196F3,color:#fff
    style F fill:#FF9800,color:#fff
    style D fill:#f44336,color:#fff
    style G fill:#f44336,color:#fff
```

| Stage | Traditional AI Assistance | AI + embedded-agent |
|------|------------|-------------------|
| Code Writing | AI generates | AI generates |
| Compile/Build | **Manual** | ✅ AI invokes Keil / GCC |
| Flash/Download | **Manual** | ✅ AI invokes J-Link / OpenOCD |
| Debug/Verify | **Manual** | ✅ AI breakpoints / registers / memory |
| Communication Debug | **Manual** | ✅ AI serial / CAN / network |
| Error Fixing | **Manually paste errors to AI** | ✅ AI reads and fixes autonomously |

---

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
| **Build Systems** | Keil MDK projects, CMake projects |
| **Debuggers** | J-Link (SEGGER), CMSIS-DAP / DAPLink |
| **Flash Frameworks** | OpenOCD, probe-rs compatible toolchain |
| **Communication Buses** | Serial (UART), CAN / CAN-FD, Ethernet |

One-command install, AI automatically detects project type and starts working:

```bash
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

---

## Skill Overview

| Category | Skill | What It Does | Main Subcommands |
|:---:|:---:|---|---|
| 🔨 Build | **c1-keil** | Keil MDK project scan, Target enumeration, compile, rebuild, clean | `scan` `targets` `build` `rebuild` `clean` `flash` |
| 🔨 Build | **c2-gcc** | CMake-based GCC project configuration, compile, size analysis | `scan` `presets` `configure` `build` `rebuild` `size` |
| 🔨 Build | **c3-eide** | EIDE project scan, configuration discovery, build, and size analysis | `scan` `configs` `build` `rebuild` `clean` `size` |
| 🔬 Debug | **c4-jlink** | Flash, read/write memory/registers, RTT/SWO, GDB debug | `flash` `read-mem` `write-mem` `regs` `rtt` `swo` + GDB |
| 🔬 Debug | **c5-openocd** | Flash, erase, GDB/Telnet, Semihosting/ITM | `flash` `erase` `reset` `gdb-server` `semihosting` `itm` |
| 🔬 Debug | **c6-probe-rs** | Probe discovery, flashing, reset, memory access, GDB debug, RTT | `list` `info` `flash` `erase` `reset` `read-mem` `write-mem` `gdb` `rtt` |
| 🔌 Communication | **x1-serial** | Scan serial ports, real-time monitor, send data, hex view | `scan` `monitor` `send` `hex` `log` |
| 🔌 Communication | **x2-can** | CAN/CAN-FD monitoring, send frames, DBC decode, statistics | `scan` `monitor` `send` `decode` `stats` |
| 🔌 Communication | **x3-net** | Packet capture analysis, connectivity test, port scan, traffic stats | `capture` `analyze` `ping` `scan` `stats` |
| 🔌 Communication | **x4-ssh** | SSH config, environment resolution, read-only probes, remote commands, transfers, jump hosts, and tunnels | `list` `find` `resolve` `show` `add` + exec/probe/transfer/tunnel |
| 🔌 Communication | **x5-terminal** | Bidirectional serial, SSH, and local shell sessions | `start` `send` `read` `attach` `stop` |
| 🎯 Orchestration | **w1-workflow** | Auto-detect project → Select toolchain → Orchestrate full flow | `plan` `build` `build-flash` `build-debug` `observe` `diagnose` |

> [!TIP]
> `Keil / GCC` and `J-Link / OpenOCD / probe-rs` can be freely combined orthogonally — all six combinations work out of the box.

---

## Installation

### Method 1: npx (Recommended)

```bash
# One-click install all skills
npx skills add https://github.com/1chuxian1/embedded-agent -g -y

# Install only specific skill (e.g., only openocd)
npx skills add https://github.com/1chuxian1/embedded-agent --skill c5-openocd -g -y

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

<br>

**Three-layer configuration**, override as needed, priority from high to low:

```
CLI args  ──►  skill/config.json (tool paths, hardware params)
          ──►  .embedded-agent/config.json (target chip, interface, log dirs)
          ──►  .embedded-agent/state.json (last build/flash/debug record)
          ──►  Defaults
```

> [!NOTE]
> Directory names carry a phase prefix (`c` build/flash, `d` debug, `x` cross-cutting tools, `w` orchestration)
> so the execution order is visible at a glance. Config section names in `.embedded-agent/config.json` and
> CLI values such as `--build-backend` still use the short unprefixed names (`keil`, `jlink`, `probe-rs`…),
> so existing project configs need no migration.

**Unified Log Directories:**

```
workspace/
└── .embedded-agent/
    ├── build/          ← Build logs and hex/bin artifacts
    └── logs/
        ├── serial/     ← Serial monitor logs
        ├── can/        ← CAN message logs
        └── net/        ← Network capture files
```

> [!IMPORTANT]
> This project uses `.embedded-agent/` as its workspace-level directory, which is **not interchangeable** with the upstream `.embeddedskills/`.
> When migrating an existing project from the upstream version, rename the directory first: Windows `ren .embeddedskills .embedded-agent`, Linux/macOS `mv .embeddedskills .embedded-agent`.

---

## External Dependencies

<details>
<summary>Expand to view dependencies for each Skill</summary>

| Skill | Dependencies |
|---|---|
| c1-keil | Keil MDK (UV4.exe) |
| c2-gcc | CMake · Ninja/Make · ARM GNU Toolchain |
| c4-jlink | SEGGER J-Link Software · arm-none-eabi-gdb |
| c5-openocd | OpenOCD · Debugger drivers (ST-Link / CMSIS-DAP / DAPLink / FTDI) |
| c6-probe-rs | probe-rs CLI · arm-none-eabi-gdb |
| x1-serial | pyserial · USB-to-serial driver |
| x2-can | python-can · cantools · pyserial · USB-CAN driver |
| x3-net | Wireshark (tshark) · Npcap |
| x4-ssh | OpenSSH client (`ssh` / `scp` / `ssh-keygen`) |
| x5-terminal | pyserial for serial backend · OpenSSH client for SSH backend |

> Except for CAN, serial, and terminal's serial backend, all Skills are implemented using Python standard library — no additional Python dependencies needed.

> [!WARNING]
> On Windows, using `probe-rs` with `J-Link` typically requires switching the probe driver to `WinUSB`, which can break the official SEGGER tooling. If you still rely on the SEGGER toolchain, prefer the existing `jlink` skill.

</details>

---

## Progress

| Skill | Status |
|---|:---:|
| c1-keil | ✅ Tested |
| c2-gcc | ✅ Tested |
| platformio | 🔧 To be supported |
| c4-jlink | ✅ Tested |
| c5-openocd | ✅ Tested |
| c6-probe-rs | ✅ Tested |
| pyocd | 🔧 To be supported |
| x1-serial | ✅ Tested |
| x3-net | ✅ Tested |
| x2-can | 🔧 Pending test |
| x4-ssh | ✅ Tested |
| x5-terminal | 🔧 Pending hardware test |
| w1-workflow | ✅ Tested |

---

## Star History

<a href="https://star-history.dera.page/#1chuxian1/embedded-agent&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&legend=top-left" />
 </picture>
</a>

Welcome to submit Issues and PRs. Thanks to the [Linux.do](https://linux.do/) community for their support.
