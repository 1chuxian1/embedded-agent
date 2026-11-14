<div align="center">

简体中文 | [English](./README.en.md)

# embedded-agent — 嵌入式 AI 开发调试 Skill 集

**让 AI 编码助手直接操控编译器、调试器和通信总线，实现从代码生成到硬件验证的完整闭环。**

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
> **来源说明**：本项目基于 [zhinkgit/embeddedskills](https://github.com/zhinkgit/embeddedskills)（MIT License）二次开发，原作者 [luhao200](https://github.com/zhinkgit)。在此对原作者的完整设计与实现工作表示感谢。
> 本项目为独立维护的衍生版本，与上游仓库**无隶属关系，也未获得上游背书**；本仓库的改动与问题由 [1chuxian1](https://github.com/1chuxian1) 负责，请勿向上游仓库反馈本仓库引入的问题。

## ✨ 三大核心优势

### 🔁 嵌入式 AI 工作流闭环

嵌入式开发有一道纯软件开发没有的鸿沟：写完代码只是开始，编译、烧录、调试每一步都需要人在中间传递信息。

> AI 改完代码 → **你**手动编译 → **你**手动烧录 → **你**把报错复制给 AI → AI 再改 → **你**再编译……

**embedded-agent 把这个循环交给 AI 自己跑：**

```mermaid
flowchart TD
    A["💬 需求沟通"] --> B["✍️ 代码生成与优化"]
    B --> C["🔨 自动编译 c1-keil build / c2-gcc build"]
    C -->|有错误| D["🤖 AI 读取编译错误"]
    D --> B
    C -->|通过| E["⚡ 自动烧录 c5-openocd flash / c4-jlink flash / c6-probe-rs flash"]
    E --> F["🔬 自动调试验证"]
    F -->|异常| G["🤖 AI 读取调试信息"]
    G --> B
    F -->|正常| H["✅ 提交最终代码"]

    style A fill:#4CAF50,color:#fff
    style H fill:#4CAF50,color:#fff
    style C fill:#2196F3,color:#fff
    style E fill:#2196F3,color:#fff
    style F fill:#FF9800,color:#fff
    style D fill:#f44336,color:#fff
    style G fill:#f44336,color:#fff
```

| 环节 | 传统 AI 辅助 | AI + embedded-agent |
|------|------------|-------------------|
| 代码编写 | AI 生成 | AI 生成 |
| 编译构建 | **人工操作** | ✅ AI 调用 Keil / GCC |
| 烧录下载 | **人工操作** | ✅ AI 调用 J-Link / OpenOCD |
| 调试验证 | **人工操作** | ✅ AI 断点 / 寄存器 / 内存 |
| 通信调试 | **人工操作** | ✅ AI 串口 / CAN / 网络 |
| 错误修正 | **人工转述给 AI** | ✅ AI 读取并自主修正 |

---

### 🆓 完全免费，不限 AI 工具

本项目完全开源免费（MIT 协议）。只要 AI 工具支持 Skill / CLAUDE.md / Rules 协议，均可直接使用，包括但不限于：

- **Claude Code**
- **OpenAI Codex CLI**
- **TRAE**
- **Cursor、Kiro、Windsurf** 等其他支持 Skill 协议的工具

无需付费订阅任何附加服务，AI 工具自由切换。

---

### ⚡ 使用简单，无需迁移工程

**直接在现有项目上使用，无需改动任何工程文件。** 支持业界主流工程体系和调试器：

| 维度 | 支持范围 |
|------|---------|
| **构建系统** | Keil MDK 工程、CMake 工程 |
| **调试器** | J-Link（SEGGER）、CMSIS-DAP / DAPLink |
| **烧录框架** | OpenOCD、probe-rs 兼容工具链 |
| **通信总线** | 串口（UART）、CAN / CAN-FD、以太网 |

一条命令安装，AI 即可自动识别工程类型并开始工作：

```bash
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

---

## Skill 一览

| 分类 | Skill | 能做什么 | 主要子命令 |
|:---:|:---:|---|---|
| 🔨 构建 | **c1-keil** | Keil MDK 工程扫描、Target 枚举、编译、重建、清理 | `scan` `targets` `build` `rebuild` `clean` `flash` |
| 🔨 构建 | **c2-gcc** | CMake 型 GCC 工程配置、编译、大小分析 | `scan` `presets` `configure` `build` `rebuild` `size` |
| 🔨 构建 | **c3-eide** | EIDE 工程扫描、配置枚举、构建和大小分析 | `scan` `configs` `build` `rebuild` `clean` `size` |
| 🔬 调试 | **c4-jlink** | 烧录、读写内存/寄存器、RTT/SWO、GDB 调试 | `flash` `read-mem` `write-mem` `regs` `rtt` `swo` + GDB |
| 🔬 调试 | **c5-openocd** | 烧录、擦除、GDB/Telnet、Semihosting/ITM | `flash` `erase` `reset` `gdb-server` `semihosting` `itm` |
| 🔬 调试 | **c6-probe-rs** | 探针发现、烧录、复位、内存读写、GDB 调试、RTT | `list` `info` `flash` `erase` `reset` `read-mem` `write-mem` `gdb` `rtt` |
| 🔌 通信 | **x1-serial** | 扫描串口、实时监控、发送数据、Hex 查看 | `scan` `monitor` `send` `hex` `log` |
| 🔌 通信 | **x2-can** | CAN/CAN-FD 监控、发帧、DBC 解码、统计 | `scan` `monitor` `send` `decode` `stats` |
| 🔌 通信 | **x3-net** | 抓包分析、连通性测试、端口扫描、流量统计 | `capture` `analyze` `ping` `scan` `stats` |
| 🔌 通信 | **x4-ssh** | SSH 配置、环境解析、只读探测、远程命令、上传下载、跳板机和端口转发 | `list` `find` `resolve` `show` `add` + exec/probe/transfer/tunnel |
| 🔌 通信 | **x5-terminal** | 串口、SSH、本地 Shell 双向交互会话 | `start` `send` `read` `attach` `stop` |
| 🎯 编排 | **w1-workflow** | 自动识别工程 → 选择工具链 → 串联全流程 | `plan` `build` `build-flash` `build-debug` `observe` `diagnose` |

> [!TIP]
> `Keil / GCC` 与 `J-Link / OpenOCD / probe-rs` 可自由正交组合，六种搭配均可开箱即用。

---

## 安装

### 方法一：npx（推荐）

```bash
# 一键安装全部 skill
npx skills add https://github.com/1chuxian1/embedded-agent -g -y

# 只安装需要的 skill
npx skills add https://github.com/1chuxian1/embedded-agent --skill c4-jlink -g -y

# 管理
npx skills ls -g        # 查看已安装
npx skills update -g    # 更新
npx skills remove -g    # 移除
```

### 方法二：直接 clone

```bash
# Claude Code（全局）
git clone https://github.com/1chuxian1/embedded-agent ~/.claude/skills/embedded-agent

# 仅当前项目
git clone https://github.com/1chuxian1/embedded-agent .claude/skills/embedded-agent
```

> [!NOTE]
> **[→ 完整安装与使用手册](docs/getting-started.md)**，包含截图演示和配置说明。

---

## 工作原理

三个关键设计让 AI 能真正自主闭环：

<details>
<summary><b>① 封装命令行工具</b></summary>

每个 Skill 是一组 Python 脚本，将底层工具（UV4.exe、cmake、JLink.exe、openocd、probe-rs、tshark 等）的命令行参数和交互流程转化为结构化子命令，AI 可以像调用函数一样调用这些工具。

</details>

<details>
<summary><b>② 通过 SKILL.md 暴露给 AI</b></summary>

每个 Skill 目录下的 `SKILL.md` 以自然语言描述能力、子命令和使用场景。AI 读取后即可正确调用，**无需额外训练或配置**，任何支持 Skill 协议的 AI 工具开箱即用。

</details>

<details>
<summary><b>③ 统一 JSON 输出，驱动下一步决策</b></summary>

所有脚本返回统一结构的 JSON，AI 直接解析状态、摘要和建议，自主决定下一步操作：

```json
{
  "status": "ok | error",
  "action": "build",
  "summary": "编译成功，0 errors，2 warnings",
  "details": { "warnings": ["unused variable 'x' at main.c:42"] },
  "artifacts": { "hex": ".embedded-agent/build/output.hex" },
  "next_actions": ["flash to device"]
}
```

</details>

<br>

**三层配置**，按需覆盖，优先级从高到低：

```
CLI 参数  ──►  skill/config.json（工具路径、硬件参数）
          ──►  .embedded-agent/config.json（目标芯片、接口、日志目录）
          ──►  .embedded-agent/state.json（最近一次构建/烧录/调试记录）
          ──►  默认值
```

> [!NOTE]
> 目录名带阶段前缀（`c` 构建烧录 / `d` 调试 / `x` 横切工具 / `w` 编排），一眼看出执行顺序。
> 但 `.embedded-agent/config.json` 的配置段名与 `--build-backend` 等 CLI 取值仍使用不带前缀的短名
> （`keil`、`jlink`、`probe-rs`…），已有工程配置不需要迁移。

**统一日志目录：**

```
workspace/
└── .embedded-agent/
    ├── build/          ← 编译日志与 hex/bin 产物
    └── logs/
        ├── serial/     ← 串口监控日志
        ├── can/        ← CAN 报文日志
        └── net/        ← 网络抓包文件
```

> [!IMPORTANT]
> 本项目的工程级工作目录为 `.embedded-agent/`，与上游的 `.embeddedskills/` **互不通用**。
> 如从上游版本迁移已有工程，请重命名该目录后再使用：Windows `ren .embeddedskills .embedded-agent`，Linux/macOS `mv .embeddedskills .embedded-agent`。

---

## 外部依赖

<details>
<summary>展开查看各 Skill 所需依赖</summary>

| Skill | 依赖 |
|---|---|
| c1-keil | Keil MDK (UV4.exe) |
| c2-gcc | CMake · Ninja/Make · ARM GNU Toolchain |
| c4-jlink | SEGGER J-Link Software · arm-none-eabi-gdb |
| c5-openocd | OpenOCD · 调试器驱动 (ST-Link / CMSIS-DAP / DAPLink / FTDI) |
| c6-probe-rs | probe-rs CLI · arm-none-eabi-gdb |
| x1-serial | pyserial · USB 转串口驱动 |
| x2-can | python-can · cantools · pyserial · USB-CAN 驱动 |
| x3-net | Wireshark (tshark) · Npcap |
| x4-ssh | OpenSSH 客户端 (`ssh` / `scp` / `ssh-keygen`) |
| x5-terminal | pyserial（串口后端）· OpenSSH 客户端（SSH 后端） |

> 除 CAN、串口和 terminal 的串口后端外，所有 Skill 均基于 Python 标准库实现，无需额外安装 Python 依赖。

> [!WARNING]
> Windows 下若要让 `probe-rs` 驱动 `J-Link`，通常需要把驱动切到 `WinUSB`，这会影响 SEGGER 官方工具继续使用。若你仍依赖 J-Link 官方工具链，优先继续使用现有 `jlink` skill。

</details>

---

## 完成进度

| Skill | 状态 |
|---|:---:|
| c1-keil | ✅ 已完成测试 |
| c2-gcc | ✅ 已完成测试 |
| platformio | 🔧 待支持 |
| c4-jlink | ✅ 已完成测试 |
| c5-openocd | ✅ 已完成测试 |
| c6-probe-rs | ✅ 已完成测试 |
| pyocd | 🔧 待支持 |
| x1-serial | ✅ 已完成测试 |
| x3-net | ✅ 已完成测试 |
| x2-can | 🔧 待测试 |
| x4-ssh | ✅ 已完成测试 |
| x5-terminal | 🔧 待硬件测试 |
| w1-workflow | ✅ 已完成测试 |

---

## Star History

<a href="https://star-history.dera.page/#1chuxian1/embedded-agent&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://star-history.dera.page/svg?repos=1chuxian1/embedded-agent&type=date&legend=top-left" />
 </picture>
</a>

欢迎提 Issue 和 PR。感谢 [Linux.do](https://linux.do/) 社区支持。
