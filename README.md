<!-- 三选一入口，与个人主页 1chuxian1/1chuxian1 保持一致 -->

## 🧭 第一次来？三选一

| 你是谁 | 直接去哪 |
|:--|:--|
| **只想用，不想折腾** | **[embedded-agent Desktop](https://github.com/1chuxian1/embedded-agent-desktop/releases/latest)** → 下载 `embedded-agent-Desktop-*-x64-Setup.exe`，双击安装即用，23 个技能已内置 |
| **已有自己的 Agent 框架** | **[embedded-agent](https://github.com/1chuxian1/embedded-agent)**（就是这里）→ 23 个 Skill，`npx skills add https://github.com/1chuxian1/embedded-agent -g -y` 装进 Claude Code / Codex / TRAE / Cursor |
| **想二次开发 / 自己打包** | **[embedded-agent-dsh](https://github.com/1chuxian1/embedded-agent-dsh)** → DSH 插件包（`plugin/`）与品牌/人格外观层（`overlay/`）；偏离账单 `FORK.md` 暂未公开，可提 Issue 索取 |

你现在在 **embedded-agent** —— 三个仓库里的「技能源」，其余两个都从这里的技能出发。

<img src="./docs/assets/four-stage-loop.svg" alt="A 硬件理解 → B 代码生成 → C 构建烧录 → D 调试观测，四阶段闭环" width="680">

三个仓库是同一套东西的三种交付形态：**技能是唯一事实源**，插件是 DeepSeek Harness 的打包形态，Desktop 是插件 + 桌面壳的成品安装包。
四阶段跑通的最小示例见 **[examples/demo-project](./examples/demo-project/README.md)**：一块 STM32F103C8 demo 板，从原理图到 ELF 三步复现。

以上全部设计思路与实际产品演示，都更新在公众号「**石头AI工程笔记**」——微信搜一搜同名公众号，或扫文末二维码。

---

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

## 为什么做这个项目

大模型已经能读懂工程结构、写出可用的驱动和业务代码，也能读懂编译报错并自行修正。嵌入式开发真正的瓶颈不在"写代码"，而在代码之外：编译、烧录、调试、验证要在编译器、烧录器、串口工具之间反复搬运信息，这些动作至今仍靠人完成。

embedded-agent 要解决的就是这一段——让 AI 直接操控这些工具，把整条链路串起来，形成从硬件理解到验证交付的完整闭环。整条链路拆成 5 个阶段：

| 阶段 | 现状 | 当前缺口 |
|:---:|---|---|
| **A** 硬件理解 | ✅ 已实现 | — |
| **B** 代码生成 | ✅ 已实现 | — |
| **C** 构建烧录 | ✅ 已实现 | — |
| **D** 调试观测 | ✅ 已实现 | — |
| **E** 验证交付 | ⬜ 待实现 | 断言集、回归流程、发布动作 |

**A、B、C、D 四段均已可用**，覆盖「读原理图 → 生成工程 → 编译烧录 → 调试观测」的完整链路；E 阶段只有设计目标。各阶段的职责边界、预留 skill 与参与方式见下文「阶段体系：A → E」。

---

## ✨ 核心优势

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
| **构建系统** | Keil MDK 工程、CMake 工程、EIDE 工程、杰理 Makefile SDK |
| **调试器** | J-Link（SEGGER）、CMSIS-DAP / DAPLink |
| **烧录框架** | OpenOCD、probe-rs 兼容工具链、杰理 USB 升级工具 |
| **通信总线** | 串口（UART）、CAN / CAN-FD、以太网 |

一条命令安装，AI 即可自动识别工程类型并开始工作：

```bash
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

---

### 🔌 支持的芯片

构建、烧录、调试三类后端与芯片**解耦**：具体型号由你的工程、本机工具链和探针决定，不由本仓库内置。所以下面区分「怎么支持」和「验证到什么程度」。

| 后端 | 芯片支持方式 | 覆盖范围 | 验证情况 |
|---|---|---|---|
| **c1-keil** | 读 `.uvprojx` 里的 Device，调用本机 `UV4.exe` | 本机已安装 DFP 覆盖的全部 ARM 器件 | 仓库内无具体型号样本 |
| **c1-gcc** | CMake + `arm-none-eabi-` 工具链 | ARM Cortex-M / R / A，取决于工具链与链接脚本 | 同上 |
| **c1-eide** | EIDE 工程 + 配置的构建器 | 取决于 EIDE 中选择的编译器 | 同上 |
| **c1-aw313** | 专用，芯片固定在杰理 SDK 内 | 杰理 AW31X 系列：**AW31N**（BLE 5.4）/ **AW313N**，板型 `bd47`，`CHIP_NAME=AW31N` | ✅ 实体 SDK 实测编译通过 |
| **c2-jlink** | `device` 名称透传给 J-Link | SEGGER 支持列表内的全部器件 | — |
| **c2-openocd** | `board` / `interface` + `target` 透传 | OpenOCD target 脚本覆盖的器件 | — |
| **c2-probe-rs** | `chip` 名称透传给 probe-rs | probe-rs 目标列表内的器件 | — |

换句话说：STM32、GD32、N32、CH32、AT32、nRF、ESP32 等芯片，只要本机工具链、DFP 或 OpenOCD target 齐全，就能通过对应的构建与烧录后端接入。本仓库不维护芯片清单，也不做芯片级适配——这既是它通用性的来源，也意味着具体芯片能否跑通取决于你的环境。

杰理 AW31X 是唯一例外：工具链、make 封装、烧录 key 都由官方 SDK 固定，因此 `c1-aw313` / `c2-jieli-isd` 只服务这一系列。各后端分别要装哪些外部工具，见下文「外部依赖」。

---

## 阶段体系：A → E

这个仓库按嵌入式开发的完整闭环组织 skill。**字母是阶段，数字是阶段内的功能动作**；同一个动作有多种工具实现时，共享编号、并列可选。编排层用 `W` 前缀，横跨 A / B / C / D。

```text
A   硬件理解   读原理图 / 网表 → 板级描述                    a1 → a5 串联
B   代码生成   板级描述 + 需求 → 可编译工程                   b0 → b3 串联
C1  构建       c1-keil / c1-gcc / c1-eide / c1-aw313        四选一
C2  烧录       c2-jlink / c2-openocd / c2-probe-rs / c2-jieli-isd   四选一
D1  被动观测   d1-serial / d1-can / d1-net                  听设备在说什么
D2  交互访问   d2-ssh / d2-terminal                         连进去操作
E   验证交付   单测 / HIL 回归 / 归档 / 发布                 规划中
W1  编排       w1-workflow                                  串联 A / B / C / D
```

| 阶段 | 目标 | 产出 | 状态 |
|:---:|---|---|:---:|
| **A** 硬件理解 | 读原理图，识别器件、引脚复用、电源与复位时序 | 板级描述（引脚 / 外设 / 时钟） | ✅ 已实现 |
| **B** 代码生成 | 依据板级描述与需求生成工程骨架、外设驱动、业务逻辑 | 可编译的工程 | ✅ 已实现 |
| **C** 构建烧录 | 编译、链接、产出镜像、烧进设备 | 固件镜像 + 烧录结果 | ✅ 已实现 |
| **D** 调试与观测 | 定位设备行为：探针调试、串口日志、总线报文、抓包、远程现场 | 缺陷定位或验证结论 | ✅ 已实现 |
| **E** 验证交付 | 主机侧单测、硬件在环回归、版本归档与发布 | 可交付固件与报告 | ⬜ 待实现 |

各阶段的目录命名、`SKILL.md` 约定与 CI 校验规则见 [Skill 模板参考](docs/skill-template-reference.md)；具体 skill 的能力与子命令见下文章节。

---

## A 阶段 · 硬件理解

**目标**：让 AI 先读懂板子再动代码——从原理图、网表、引脚表中提取板级事实，形成后续代码生成和调试都依赖的"板级描述"。

**预期产出**：

| 产出 | 内容 |
|---|---|
| 引脚复用表 | 每个引脚的外设功能、上下拉、复用冲突、默认电平 |
| 外设清单 | 器件型号、总线地址、中断号、关键时序参数 |
| 电源与复位 | 供电域、上电时序、复位源、启动模式 |
| 时钟树 | 晶振频率、PLL 配置、各总线时钟 |

**A 阶段 skill**（a1 → a5 串联，产物逐层收敛到 `board.yaml`）：

| 编号 | Skill | 职责 | 产物 |
|:---:|---|---|---|
| A1 | **a1-schematic** | 原理图 / 网表解析（Altium / KiCad / PDF 三格式） | `.embedded-agent/schematic/netlist.json` |
| A2 | **a2-circuit** | 覆盖门禁、电路不变量校验、引脚角色推断（电气拓扑优先）+ 待确认清单 | `.embedded-agent/schematic/circuit_facts.json`、`open_questions.json` |
| A3 | **a3-pinmap** | 引脚映射，汇总 `board.yaml` | `.embedded-agent/board.yaml` 的 `pins` 段 |
| A4 | **a4-power** | 电源轨与复位源 | `.embedded-agent/board.yaml` 的 `power` 段 |
| A5 | **a5-clock** | 时钟树（HSE / LSE） | `.embedded-agent/board.yaml` 的 `clock` 段 |

**输入格式**：Altium `.SchDoc`/`.PrjPcb`、KiCad `.kicad_sch`、PDF 原理图。Altium 解析经可选的 `altium-monkey`（AGPL-3.0，不随仓库分发）；KiCad 为纯标准库解析；PDF 为文字层推断式提取。

**芯片引脚定义**：A2 读取手动维护的 `.embedded-agent/schematic/chip_pins.json`，用于覆盖门禁与冲突核对；推断规则外置在 `a2-circuit/rules.json`，可按板子命名习惯修改。

> 状态：✅ 已实现（a1–a5）。`board.yaml` 为 A 阶段的汇总产物，位于 `.embedded-agent/board.yaml`。

---

## B 阶段 · 代码生成

**目标**：把"板级描述 + 需求"变成可编译工程，而不是让 AI 从零猜寄存器地址和时钟配置。

**skill 列表**：

| 阶段 | Skill | 职责 | 产物 |
|:---:|---|---|---|
| B0 | **b0-standard** | 架构与编码规范（知识型，**贯穿整个编码生命周期**） | 四层架构边界、五条编码原则、禁忌清单、命名约定、调度档位决策 |
| B1 | **b1-scaffold** | 工程骨架生成 | 四层目录、`board_config.h`（硬件常量唯一出口）、空调度、`ARCHITECTURE.md`、CMakeLists |
| B2 | **b2-driver** | 外设驱动桩生成 | 按角色生成 `interface/<设备>_api.h` + `bsp/bsp_<设备>.c/.h` 驱动对（uart/spi/i2c/can/adc/pwm） |
| B3 | **b3-validate** | 生成即校验 | 六条架构 lint（分层越界/接口纯净/驱动边界/中断黑名单/魔法数字/include 环）+ 可选 c1-gcc 编译联调 |

**编排**：`w1-workflow generate-firmware` 一条命令串联 b1→b2→b3（缺 circuit_facts.json 时提前拦截并指向 verify-hardware）；加 `--compile` 则 b3 追加真实编译联调。

**生成即合规**：b1/b2 产出的代码遵循 b0-standard——四层架构（bsp/interface/app/scheduler）、
硬件常量只走 `board_config.h`、中断只投递事件；b3 用机器 lint 复查，业务逻辑留给
AI 对话生成（同样受 b0 约束，落盘前过 [review-checklist](b0-standard/references/review-checklist.md)）。

**首批范围**：STM32（F1/F103 + HAL）。HAL 库版权归 ST，不随仓库分发，用户自备
（生成目录内 `hal/README.md` 有指引）。编译联调需 arm-none-eabi-gcc + CMake + Ninja；
装了 STM32CubeIDE 的话三者都在其安装目录的 `plugins/` 下，路径写进 c1-gcc 配置即可
（`toolchain_path` 支持 `;` 分隔多目录，`env` 可透传 `STM32HAL_DIR`），真实编译联调已实测。

> 状态：✅ 已实现。交付边界为"骨架可编译 + 驱动桩 + 空调度"，业务逻辑实现与 RTOS 档位按需在对话中完成。

---

## C 阶段 · 构建与烧录（已实现）

C 阶段回答两个问题：**代码能不能编过**、**编出来的东西能不能进板子**。对应 C1 构建与 C2 烧录两个功能动作，每个动作有多个并列的工具后端。

### C1 构建

| Skill | 能做什么 | 主要子命令 |
|:---:|---|---|
| **c1-keil** | Keil MDK 工程扫描、Target 枚举、编译、重建、清理 | `scan` `targets` `build` `rebuild` `clean` `flash` |
| **c1-gcc** | CMake 型 GCC 工程配置、编译、大小分析 | `scan` `presets` `configure` `build` `rebuild` `size` |
| **c1-eide** | EIDE 工程扫描、配置枚举、构建和大小分析 | `scan` `configs` `build` `rebuild` `clean` `size` |
| **c1-aw313** | 杰理 AW31N/AW313N Makefile SDK 编译 + 生成烧录镜像 `app.bin` + 打包固件 `jl_isd.fw` / `update.ufw`、日志解析与体积分析 | `scan` `targets` `build` `clean` `size` `verify` |

覆盖的构建系统：Keil MDK 工程、CMake 工程、EIDE 工程、杰理私有工具链的纯 Makefile SDK。

**依赖**：Keil MDK（`UV4.exe`）；CMake + Ninja/Make + ARM GNU Toolchain；EIDE 扩展；杰理 pi32 工具链（`C:/JL/pi32/bin`）与 SDK 自带 `tools/utils`。

### C2 烧录

| Skill | 能做什么 | 主要子命令 |
|:---:|---|---|
| **c2-jlink** | 烧录、读写内存/寄存器、RTT/SWO、GDB 调试 | `flash` `read-mem` `write-mem` `regs` `rtt` `swo` + GDB |
| **c2-openocd** | 烧录、擦除、GDB/Telnet、Semihosting/ITM | `flash` `erase` `reset` `gdb-server` `semihosting` `itm` |
| **c2-probe-rs** | 探针发现、烧录、复位、内存读写、GDB 调试、RTT | `list` `info` `flash` `erase` `reset` `read-mem` `write-mem` `gdb` `rtt` |
| **c2-jieli-isd** | 杰理 USB 升级工具烧录与固件打包（AW31N 专用，仅 flash） | `status` `plan` `flash` |

**依赖**：SEGGER J-Link Software + `arm-none-eabi-gdb`；OpenOCD + 调试器驱动（ST-Link / CMSIS-DAP / DAPLink / FTDI）；probe-rs CLI；杰理 USB 升级工具与 SDK 自带 `isd_download.exe` / `ufw_maker.exe`。

> [!TIP]
> `Keil / GCC / EIDE` 与 `J-Link / OpenOCD / probe-rs` 可自由正交组合，多种搭配均可开箱即用。杰理 AW313 是固定组合：`c1-aw313`（编译 + 镜像 + 固件打包）→ `c2-jieli-isd`（只烧录），由 `w1-workflow` 串联。

> [!WARNING]
> Windows 下若要让 `probe-rs` 驱动 `J-Link`，通常需要把驱动切到 `WinUSB`，这会影响 SEGGER 官方工具继续使用。若你仍依赖 J-Link 官方工具链，优先使用 `c2-jlink`。

### C 阶段的配置与产物

**三层配置**，按需覆盖，优先级从高到低：

```
CLI 参数  ──►  skill/config.json（工具路径、本机硬件参数）
          ──►  .embedded-agent/config.json（目标芯片、接口、日志目录）
          ──►  .embedded-agent/state.json（最近一次构建/烧录/调试记录）
          ──►  默认值
```

> [!NOTE]
> 目录名、`SKILL.md` 的 `name`、`.embedded-agent/config.json` 的配置段名、以及 `--build-backend`
> 等 CLI 取值，全部使用同一套带阶段前缀的名字（`c` 构建烧录 / `d` 调试与观测 / `w` 编排），
> 只有一套命名，不存在别名或映射表。

**首次接入新工程**：全量安装只装了脚本，本机工具链路径与芯片型号仍需提供。`build` 前会自动做只读前置体检，缺项时**不编译**并返回 `config_required` 待问清单（每项含要问的问题、该写到哪个文件）；也可先跑 `w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json` 预览配置骨架。芯片型号、板级组合、烧录地址一律不代猜，详见 [快速上手](docs/getting-started.md) 与 [运行环境读取统一规范](docs/runtime-resolution-spec.md)。

**统一日志与产物目录：**

```
workspace/
└── .embedded-agent/
    ├── config.json     ← 工程级配置（芯片、接口、首选后端）
    ├── state.json      ← 最近一次构建/烧录/调试记录
    ├── build/          ← 编译日志与 hex/bin 产物
    └── logs/
        ├── serial/     ← 串口监控日志
        ├── can/        ← CAN 报文日志
        └── net/        ← 网络抓包文件
```

---

## D 阶段 · 调试与观测（已实现）

D 阶段回答：**设备实际在干什么**。分两条路径——被动听设备输出，主动连进去操作。

### D1 被动观测

| Skill | 能做什么 | 主要子命令 |
|:---:|---|---|
| **d1-serial** | 扫描串口、实时监控、发送数据、Hex 查看 | `scan` `monitor` `send` `hex` `log` |
| **d1-can** | CAN/CAN-FD 监控、发帧、DBC 解码、统计 | `scan` `monitor` `send` `decode` `stats` |
| **d1-net** | 抓包分析、连通性测试、端口扫描、流量统计 | `capture` `analyze` `ping` `scan` `stats` |

**依赖**：pyserial + USB 转串口驱动；python-can + cantools；Wireshark（tshark）+ Npcap。

### D2 交互访问

| Skill | 能做什么 | 主要子命令 |
|:---:|---|---|
| **d2-ssh** | SSH 配置、环境解析、只读探测、远程命令、上传下载、跳板机和端口转发 | `list` `find` `resolve` `show` `add` + exec/probe/transfer/tunnel |
| **d2-terminal** | 串口、SSH、本地 Shell 双向交互会话 | `start` `send` `read` `attach` `stop` |

**依赖**：OpenSSH 客户端（`ssh` / `scp` / `ssh-keygen`）；串口后端还需 pyserial。

### D 阶段的边界

D 阶段目前覆盖的是**观测通道**：`d1-*` 被动接收（串口 / CAN / 抓包），`d2-*` 主动交互（SSH / 终端会话）。CPU 级调试——断点、单步、寄存器、栈回溯——仍由 `c2-*` 提供，尚未独立成目录。

---

## E 阶段 · 验证交付（待实现）

**目标**：把"能跑"变成"可交付"——用可重复的验证替代人眼确认，用归档和发布流程替代手工拷文件。

**预期产出**：

| 产出 | 内容 |
|---|---|
| 主机侧单测 | 业务逻辑在 PC 上运行，不依赖目标板 |
| 硬件在环回归 | 目标板跑用例，经串口 / 探针采集并断言结果 |
| 版本归档 | 固件 + 配置 + 测试报告打包，可追溯构建来源 |
| 发布 | 版本号、变更记录、OTA 包生成 |

**计划中的 skill**（命名预留，尚未实现）：`e1-unittest`（主机侧单测）、`e2-hil`（硬件在环回归）、`e3-release`（归档与发布）。

**现在能做到什么**：C 阶段的 `size` / `verify` 能做构建产物自检，D 阶段能采集串口与总线数据；但没有断言集、没有回归流程、没有归档和发布动作。

> 状态：⬜ 待实现。

---

## W1 · 流程编排（横跨 A / B / C / D，已实现）

| Skill | 能做什么 | 主要子命令 |
|:---:|---|---|
| **w1-workflow** | 自动识别工程 → 选择工具链 → 串联全流程 | `init` `preflight` `plan` `build` `build-flash` `build-debug` `observe` `verify-hardware` `generate-firmware` `diagnose` |

- **发现与选择**：扫描 workspace 中的 Keil / GCC / EIDE / 杰理 Makefile 工程，按配置或唯一候选选择构建与烧录后端；多候选时只返回列表，不自动猜测。
- **A / B 链编排**：`verify-hardware` 串联 a1→a5 产出 `board.yaml`；`generate-firmware` 串联 b1→b2→b3 生成工程（`--compile` 时追加真实编译联调），缺前置产物时提前拦截并指引。
- **串联**：通过 `.embedded-agent/state.json` 在构建、烧录、调试、观测之间传递产物路径，不重复解析中间结果。
- **首次接入**：`preflight` 做只读体检（缺什么、该写哪个文件），`init` 生成配置骨架；`build` 前自动体检，缺配置时不启动编译。
- **聚合**：把底层 skill 的 JSON 结果收拢成一份阶段性结论，失败时指出断在哪个阶段。

AW313 组合示例：`workflow_run.py build-flash --build-backend c1-aw313 --flash-backend c2-jieli-isd`。

A→B→C 全链示例（原理图到固件，已实测）：

```bash
python workflow_run.py verify-hardware   --workspace <工作区>   # a1→a5，产出 board.yaml
python workflow_run.py generate-firmware --workspace <工作区> --compile   # b1→b3 + 真实编译
python workflow_run.py build             --workspace <工作区>   # c1 构建（size 分析见 c1-gcc）
```

---

## 安装

### 方法一：npx（推荐）

```bash
# 一键安装全部 skill
npx skills add https://github.com/1chuxian1/embedded-agent -g -y

# 只安装需要的 skill
npx skills add https://github.com/1chuxian1/embedded-agent --skill c2-jlink -g -y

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

## 外部依赖

Skill 本身只是 Python 脚本，真正干活的是下面这些外部工具。**缺哪个都不会静默失败**：`w1-workflow` 的前置体检会在编译/烧录前把缺项列成待确认清单，或者由对应 skill 直接报 `*_not_found`。

| 阶段 | Skill | 需要安装 | 备注 |
|:---:|---|---|---|
| A1 | **a1-schematic** | Altium 输入：`altium-monkey`（AGPL-3.0）· PDF 输入：`pdfplumber` | 可选依赖，不装只用不了对应格式；KiCad 输入零依赖 |
| A2–A5 | **a2-circuit** / **a3-pinmap** / **a4-power** / **a5-clock** | 无（纯标准库） | `chip_pins.json` 由用户手动维护 |
| B0–B3 | **b0-standard** / **b1-scaffold** / **b2-driver** / **b3-validate** | lint 无（纯标准库）· 编译联调：arm-none-eabi-gcc + cmake + ninja + STM32CubeF1 | 工具链与 HAL 用户自备；装了 STM32CubeIDE 的话三者都在其安装目录的 `plugins/` 下。路径写进 `.embedded-agent/config.json` 的 `c1-gcc`（`cmake_exe` / `toolchain_path`）+ 环境变量 `STM32HAL_DIR`；未配置时 `--compile` 优雅跳过 |
| C1 | **c1-keil** | Keil MDK（`UV4.exe`） | 路径写 `c1-keil/config.json` 的 `uv4_exe`，或保证在 PATH |
| C1 | **c1-gcc** | CMake · Ninja/Make · ARM GNU Toolchain（`arm-none-eabi-`） | 以 `CMakePresets.json` 驱动；`config.json` 支持 `toolchain_path`（`;` 分隔多目录）与 `env` 透传，不在 PATH 也能用 |
| C1 | **c1-eide** | EIDE 扩展及其中选定的编译器 | 走 `unify_builder.exe` |
| C1 | **c1-aw313** | 杰理 pi32 工具链（`C:/JL/pi32/bin`：clang + `q32s-lto-wrapper`）+ SDK 自带 `tools/utils`（`make.exe` / `true.exe` / `fixbat.exe`） | 工具链随杰理 SDK 提供；不在 PATH 也能用，脚本自行注入 |
| C2 | **c2-jlink** | SEGGER J-Link Software · `arm-none-eabi-gdb` | Windows 上 `JLink.exe` 建议写绝对路径：PATH 里可能命中的是 JDK 的同名工具 |
| C2 | **c2-openocd** | OpenOCD · 调试器驱动（ST-Link / CMSIS-DAP / DAPLink / FTDI） | `board` / `target` 取决于 OpenOCD 脚本 |
| C2 | **c2-probe-rs** | probe-rs CLI · `arm-none-eabi-gdb` | |
| C2 | **c2-jieli-isd** | 杰理 SDK 自带 `isd_download.exe` / `ufw_maker.exe` · USB 升级工具驱动 | 目标板需进入编程模式 |
| D1 | **d1-serial** | pyserial · USB 转串口驱动 | |
| D1 | **d1-can** | python-can · cantools · pyserial · USB-CAN 驱动 | |
| D1 | **d1-net** | Wireshark（`tshark`）· Npcap | |
| D2 | **d2-ssh** | OpenSSH 客户端（`ssh` / `scp` / `ssh-keygen`） | |
| D2 | **d2-terminal** | pyserial（串口后端）· OpenSSH 客户端（SSH 后端） | |
| W1 | **w1-workflow** | 无独立依赖，调用上表各 skill | 只负责编排 |

> **Python**：3.10+。skill 脚本只用标准库，除 CAN、串口、terminal 的串口后端与 A1 的可选格式依赖外无需 `pip install`；本仓库单测在 Python 3.13 上全量通过。

> **最小集合**：只做「编译 → 烧录 → 看日志」时，装一条链就行。STM32 这类用 Keil 或 CMake + J-Link/OpenOCD，再补 `pyserial`；杰理 AW31N / AW313N 只需官方 SDK 自带的工具链，不用额外装任何东西。

> [!WARNING]
> Windows 下若要让 `probe-rs` 驱动 `J-Link`，通常需要把驱动切到 `WinUSB`，这会影响 SEGGER 官方工具继续使用。若你仍依赖 J-Link 官方工具链，优先使用 `c2-jlink`。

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

---

## 完成进度

**按阶段：**

| 阶段 | 状态 | 说明 |
|:---:|:---:|---|
| A 硬件理解 | ✅ 已实现 | a1–a5 全链路（单测 + 端到端验证） |
| B 代码生成 | ✅ 已实现 | b0–b3 全链路（单测 + 端到端 + 真实工具链编译联调实测） |
| C 构建与烧录 | ✅ 已实现 | `c1-eide` 待测试；`c2-jieli-isd` 待硬件验证 |
| D 调试与观测 | ✅ 已实现 | `d1-can` 待测试；`d2-terminal` 待硬件验证 |
| E 验证交付 | ⬜ 待实现 | 无 skill 目录 |
| W1 编排 | ✅ 已实现 | 已接入 A / B（verify-hardware / generate-firmware）与 C / D 全部后端 |

**按 skill：**

| 阶段 | Skill | 状态 |
|:---:|:---:|:---:|
| A1 | **a1-schematic** | ✅ 已完成测试（KiCad/单测；Altium 待真机原理图验证；PDF 待人工核对闭环） |
| A2 | **a2-circuit** | ✅ 已完成测试 |
| A3 | **a3-pinmap** | ✅ 已完成测试 |
| A4 | **a4-power** | ✅ 已完成测试 |
| A5 | **a5-clock** | ✅ 已完成测试 |
| B0 | **b0-standard** | ✅ 已完成测试（知识型 skill，规范文本 + 来源声明） |
| B1 | **b1-scaffold** | ✅ 已完成测试（单测 + 全链路端到端） |
| B2 | **b2-driver** | ✅ 已完成测试（单测 + 全链路端到端） |
| B3 | **b3-validate** | ✅ 已完成测试（lint 单测 + 真实工具链编译联调实测） |
| C1 | **c1-keil** | ✅ 已完成测试 |
| C1 | **c1-gcc** | ✅ 已完成测试 |
| C1 | **c1-eide** | 🔧 待测试 |
| C1 | **c1-aw313** | ✅ 已完成测试（真实编译 + 单测） |
| C2 | **c2-jlink** | ✅ 已完成测试 |
| C2 | **c2-openocd** | ✅ 已完成测试 |
| C2 | **c2-probe-rs** | ✅ 已完成测试 |
| C2 | **c2-jieli-isd** | 🔧 待硬件测试（逻辑与单测已验证） |
| D1 | **d1-serial** | ✅ 已完成测试 |
| D1 | **d1-can** | 🔧 待测试 |
| D1 | **d1-net** | ✅ 已完成测试 |
| D2 | **d2-ssh** | ✅ 已完成测试 |
| D2 | **d2-terminal** | 🔧 待硬件测试 |
| W1 | **w1-workflow** | ✅ 已完成测试 |

**待支持的后端**（归入现有阶段，不属于新阶段）：`platformio`（C 阶段构建）、`pyocd`（C 阶段烧录 / D 阶段调试）。

---

## 关注公众号

关注公众号「石头AI工程笔记」，一起交流嵌入式 AI 开发与本项目实践：

![石头AI工程笔记公众号二维码](./docs/Zassets/wechat-oa-qr.png)

---

> 有问题请提 [GitHub Issues](https://github.com/1chuxian1/embedded-agent/issues)，欢迎贡献 PR。
