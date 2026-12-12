# embedded-agent Quick Start Guide

> This guide uses **Keil MDK + DAP Debugger (OpenOCD) + Codex** as an example to demonstrate the complete workflow from installation to closed-loop development.

---

## Table of Contents

- [embedded-agent Quick Start Guide](#embedded-agent-quick-start-guide)
  - [Table of Contents](#table-of-contents)
  - [1. Installation](#1-installation)
    - [Method 1: npx (Recommended)](#method-1-npx-recommended)
    - [Method 2: Manual Clone](#method-2-manual-clone)
  - [2. Verify Installation](#2-verify-installation)
  - [3. Configure Environment Parameters](#3-configure-environment-parameters)
  - [4. Hardware Connection \& Toolchain Verification](#4-hardware-connection--toolchain-verification)
  - [5. Let AI Take Over](#5-let-ai-take-over)
  - [6. Complete Closed-Loop Workflow](#6-complete-closed-loop-workflow)

---

## 1. Installation

### Method 1: npx (Recommended)

Using the [skills](https://skills.sh/) CLI tool, installation is completed with a single command:

```bash
# Install all skills (auto-detects AI tool and installs)
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

![npx skills full installation](Zassets/WindowsTerminal.exe_20260415_220253.png)

> [!NOTE]
> The screenshot above is the original installation demo from the upstream repository; its `Source` line still shows `zhinkgit/embeddedskills`. It is kept only to illustrate the workflow — please use this repository's URL shown above when installing.

```bash
# Install only specific skill (e.g., only c2-openocd)
npx skills add https://github.com/1chuxian1/embedded-agent --skill c2-openocd -g -y

# Management
npx skills ls -g        # List installed
npx skills update -g    # Update to latest version
npx skills remove -g    # Remove
```

---

### Method 2: Manual Clone

If `npx skills` is unavailable, clone directly to the appropriate directory:

```bash
# Claude Code (global)
git clone https://github.com/1chuxian1/embedded-agent.git ~/.claude/skills/embedded-agent

# Codex (global)
git clone https://github.com/1chuxian1/embedded-agent.git ~/.codex/skills

# Codex (current project only)
git clone https://github.com/1chuxian1/embedded-agent.git .codex/skills
```

![Codex manual installation](Zassets/局部截取_20260415_221746.png)

Common Skill directories reference:

| AI Tool | Global Path | Project-level Path |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.codex/skills/` | `.codex/skills/` |
| Generic | `~/.agents/skills/` | `.agents/skills/` |
| Cursor / OpenCode | Refer to corresponding tool documentation | — |

---

## 2. Verify Installation

After installation, type `/` in the AI assistant. If you see command descriptions for OpenOCD (c2-openocd), c1-keil, etc., the installation is successful.

![Slash command verification](Zassets/局部截取_20260415_222146.png)

> [!TIP]
> Don't see slash commands? Troubleshoot in this order:
> - Is the Skill directory path correct (note global vs project-level)
> - Is the `SKILL.md` file complete in each Skill subdirectory
> - Does the AI tool support the Skill protocol or custom instruction loading

---

## 3. Configure Environment Parameters

Skills use a three-layer configuration with priority from high to low:

```
CLI args
  └─► skill/config.json              ← Tool paths, local hardware params (UV4.exe, JLink.exe, etc.)
        └─► .embedded-agent/config.json  ← Project defaults (target chip, interface, log dirs)
              └─► .embedded-agent/state.json  ← Runtime state (last build/flash/debug record)
                    └─► Defaults
```

> [!NOTE]
> **Installing all skills does not configure your machine**: toolchain paths and chip models live on your machine, and `config.json` / `.embedded-agent/` are not committed. On first use of a new project, `build` runs a read-only preflight check; if anything is missing it **does not compile** and returns a structured question list. The AI then asks the developer item by item and writes the config.

You can also initialize explicitly:

```bash
# Preview what would be written (no files created)
python <skill-dir>/w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json
# Generate the config skeleton; chip models still need developer confirmation
python <skill-dir>/w1-workflow/scripts/workflow_init.py --workspace <workspace> --json
```

Chip models, board/interface combinations and flash addresses are never guessed. Suspected name collisions (for example the JDK's `JLink.exe`) only produce a warning and are never written. See [Runtime Resolution Spec](runtime-resolution-spec.md).

---

## 4. Hardware Connection & Toolchain Verification

Use a CMSIS-DAP debugger (such as DAPLink) to connect to the development board.

> [!IMPORTANT]
> Before letting AI take over, it's recommended to manually run a compile and flash once to **confirm the toolchain itself works**. This way, if errors occur later, you can be sure the problem is in the code rather than environment configuration.

**Manual compile verification:**

![Manual compile verification](Zassets/局部截取_20260415_222647.png)

![Keil compile interface](Zassets/UV4.exe_20260415_222708.png)

**Manual flash verification:**

![Manual download verification](Zassets/局部截取_20260415_222727.png)

---

## 5. Let AI Take Over

The Skill's `description` field defines trigger keywords. The AI automatically recognizes intent and invokes the corresponding Skill. **Just speak naturally, no need to memorize commands:**

| You Say | AI Triggered Skill |
|---|:---:|
| "Help me compile" | `c1-keil` or `c1-gcc` |
| "Build the AW313 / Jieli SDK" | `c1-aw313` |
| "Flash the AW313 board" | `c2-jieli-isd` |
| "Flash to the board" | `c2-openocd` or `c2-jlink` |
| "Check serial output" | `d1-serial` |
| "Step through debugging" | `c2-openocd` or `c2-jlink` |
| "Look at registers" | `c2-openocd` or `c2-jlink` |
| "Parse the schematic / generate a board description" | `w1-workflow` (verify-hardware) |
| "Generate a project from the schematic and requirements" | `w1-workflow` (generate-firmware) |
| "One-click compile, flash, and debug" | `w1-workflow` |

<br>

**AI autonomously completes compile and flash:**

![AI compile and flash](Zassets/局部截取_20260415_223149.png)

![AI compile and flash result](Zassets/局部截取_20260415_223212.png)

**AI autonomously debugs:**

![AI debugging](Zassets/局部截取_20260415_225048.png)

<br>

Each invocation result is automatically recorded in the `.embedded-agent/` folder under the project directory for subsequent troubleshooting:

![Log file example](Zassets/局部截取_20260415_225229.png)
![Log content](Zassets/局部截取_20260415_225317.png)
![Log details](Zassets/局部截取_20260415_225336.png)

---

## 6. Complete Closed-Loop Workflow

The loop spans phases A–E: **A (hardware), B (codegen), C (build & flash), and D (debug & observe) are implemented**; E (verify & ship) is planned. Phase responsibilities are described in the root [README](../README.en.md) under "Phase Model: A → E".

```text
💬 Requirements (.embedded-agent/requirements.md)
   │
   ▼
🔎 A Hardware   w1-workflow verify-hardware
   │            schematic → netlist → circuit_facts → board.yaml
   │            (intercepts when chip_pins.json is missing and points to the generator)
   ▼
✍️ B Codegen    w1-workflow generate-firmware [--compile]
   │            board.yaml + requirements → four-layer skeleton + driver stubs
   │            --compile adds the real build   ←── loop back here on any failure
   ▼
🔨 C1 Build   c1-keil / c1-gcc / c1-eide / c1-aw313
   │
   │   build failed → 🤖 AI reads the errors → back to "Codegen"
   ▼
⚡ C2 Flash   c2-jlink / c2-openocd / c2-probe-rs / c2-jieli-isd
   │
   ▼
🔬 D1 Debug & observe   d1-serial logs / c2-jlink breakpoints
   │
   │   anomaly → 🤖 AI reads debug output → back to "Codegen"
   ▼
✅ E Verify & ship (planned)
```

The two orchestration commands for A→B (skills can also be run step by step; see each skill's SKILL.md):

```bash
python w1-workflow/scripts/workflow_run.py verify-hardware  --workspace <workspace>
python w1-workflow/scripts/workflow_run.py generate-firmware --workspace <workspace> --compile
```

When debugging reveals issues, the AI automatically forms a closed loop of **read error → modify code → recompile → reflash → redebug** without human intervention.

<br>

<details>
<summary><b>Typical Example: Serial Baud Rate Debugging Process</b></summary>

1. AI discovers garbled serial output
2. AI reads code and locates baud rate configuration error (`9600` written as `96000`)
3. AI corrects baud rate configuration
4. AI calls `c1-keil build` to recompile
5. AI calls `c2-openocd flash` to reflash
6. AI calls `d1-serial monitor` to verify again
7. Serial output is normal, closed loop complete

</details>

<br>

> From now on, the development mode becomes: **Describe requirements → AI generates code → Auto compile, flash, debug → Iterate until feature complete.**

---

> Questions? Please submit [GitHub Issues](https://github.com/1chuxian1/embedded-agent/issues). PRs welcome.
