# embedded-agent 快速上手

> 本手册以 **Keil MDK + DAP 调试器（OpenOCD）+ Codex** 为例，演示从安装到闭环开发的完整流程。

---

## 目录

- [embedded-agent 快速上手](#embedded-agent-快速上手)
  - [目录](#目录)
  - [1. 安装](#1-安装)
    - [方式一：npx（推荐）](#方式一npx推荐)
    - [方式二：手动 clone](#方式二手动-clone)
  - [2. 验证安装](#2-验证安装)
  - [3. 配置环境参数](#3-配置环境参数)
  - [4. 硬件连接 \& 工具链验证](#4-硬件连接--工具链验证)
  - [5. 让 AI 接管](#5-让-ai-接管)
  - [6. 完整闭环流程](#6-完整闭环流程)

---

## 1. 安装

### 方式一：npx（推荐）

借助 [skills](https://skills.sh/) CLI 工具，一条命令即可完成安装：

```bash
# 安装全部 skill（自动检测 AI 工具并安装）
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

![npx skills 全量安装](Zassets/WindowsTerminal.exe_20260415_220253.png)

> [!NOTE]
> 上图为上游仓库的原始安装演示截图，画面中的 `Source` 仍显示 `zhinkgit/embeddedskills`，仅用于说明操作流程。实际安装请使用上方给出的本仓库地址。

```bash
# 只安装某个 skill（如只需要 c2-openocd）
npx skills add https://github.com/1chuxian1/embedded-agent --skill c2-openocd -g -y

# 管理
npx skills ls -g        # 查看已安装列表
npx skills update -g    # 更新到最新版本
npx skills remove -g    # 移除
```

---

### 方式二：手动 clone

若 `npx skills` 不可用，直接 clone 到对应目录：

```bash
# Claude Code（全局生效）
git clone https://github.com/1chuxian1/embedded-agent.git ~/.claude/skills/embedded-agent

# Codex（全局）
git clone https://github.com/1chuxian1/embedded-agent.git ~/.codex/skills

# Codex（仅当前项目）
git clone https://github.com/1chuxian1/embedded-agent.git .codex/skills
```

![Codex 手动安装](Zassets/局部截取_20260415_221746.png)

常见 Skill 目录参考：

| AI 工具 | 全局路径 | 项目级路径 |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.codex/skills/` | `.codex/skills/` |
| 通用 | `~/.agents/skills/` | `.agents/skills/` |
| Cursor / OpenCode | 参考对应工具文档 | — |

---

## 2. 验证安装

安装完成后，在 AI 助手中输入 `/`，能看到 OpenOCD（c2-openocd）、c1-keil 等命令描述即为成功。

![斜杠命令验证](Zassets/局部截取_20260415_222146.png)

> [!TIP]
> 看不到斜杠命令？按以下顺序排查：
> - Skill 目录路径是否正确（注意全局 vs 项目级）
> - `SKILL.md` 文件是否完整存在于每个 Skill 子目录下
> - AI 工具是否支持 Skill 协议或自定义指令加载

---

## 3. 配置环境参数

Skill 采用三层配置，优先级从高到低：

```
CLI 参数
  └─► skill/config.json              ← 工具路径、本机硬件参数（UV4.exe、JLink.exe 等）
        └─► .embedded-agent/config.json  ← 工程默认配置（目标芯片、接口、日志目录）
              └─► .embedded-agent/state.json  ← 运行状态（上次构建/烧录/调试记录）
                    └─► 默认值
```

> [!NOTE]
> **全量安装 skill 不等于配置好了本机环境**：工具链路径、芯片型号都在你的机器上，`config.json` 与 `.embedded-agent/` 也不进版本库。首次接入新工程时，`build` 前会自动做一次只读前置体检，缺项时**不编译**，直接返回一份待问清单；AI 会按清单逐项询问并写入配置。

首次接入也可以主动跑一次初始化，把已探明的工程路径和首选后端写好：

```bash
# 预览将写入的内容（不落盘）
python <skill-dir>/w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json
# 确认后生成配置骨架；芯片型号等必填项仍由开发者确认
python <skill-dir>/w1-workflow/scripts/workflow_init.py --workspace <workspace> --json
```

芯片型号、板级组合、烧录地址一律不代猜；疑似同名误命中的工具（如 JDK 自带的 `JLink.exe`）只告警不写入。详见 [运行环境读取统一规范](runtime-resolution-spec.md)。

---

## 4. 硬件连接 & 工具链验证

使用 CMSIS-DAP 调试器（如 DAPLink）连接开发板。

> [!IMPORTANT]
> 建议在让 AI 接管之前，先手动跑一次编译和烧录，**确认工具链本身没问题**。这样后续如果出错，可以确定问题在代码而不在环境配置。

**手动验证编译：**

![手动编译验证](Zassets/局部截取_20260415_222647.png)

![Keil 编译界面](Zassets/UV4.exe_20260415_222708.png)

**手动验证烧录：**

![手动下载验证](Zassets/局部截取_20260415_222727.png)

---

## 5. 让 AI 接管

Skill 的 `description` 字段定义了触发关键词，AI 会自动识别意图并调用对应 Skill。**说人话就够了，不需要记命令：**

| 你说 | AI 触发的 Skill |
|---|:---:|
| "帮我编译一下" | `c1-keil` 或 `c1-gcc` |
| "编译一下 AW313 / 杰理 SDK" | `c1-aw313` |
| "烧录到 AW313 板子" | `c2-jieli-isd` |
| "烧录到板子上" | `c2-openocd` 或 `c2-jlink` |
| "看看串口输出" | `d1-serial` |
| "单步调试一下" | `c2-openocd` 或 `c2-jlink` |
| "看看寄存器" | `c2-openocd` 或 `c2-jlink` |
| "帮我解析原理图 / 生成板级描述" | `w1-workflow`（verify-hardware） |
| "根据原理图和需求生成工程" | `w1-workflow`（generate-firmware） |
| "一键编译烧录调试" | `w1-workflow` |

<br>

**AI 自主完成编译下载：**

![AI 编译下载](Zassets/局部截取_20260415_223149.png)

![AI 编译下载结果](Zassets/局部截取_20260415_223212.png)

**AI 自主调试：**

![AI 调试](Zassets/局部截取_20260415_225048.png)

<br>

每次调用结果自动记录到项目目录下的 `.embedded-agent/` 文件夹，方便后续排查问题：

![日志文件示例](Zassets/局部截取_20260415_225229.png)
![日志内容](Zassets/局部截取_20260415_225317.png)
![日志详情](Zassets/局部截取_20260415_225336.png)

---

## 6. 完整闭环流程

闭环覆盖 A–E 五个阶段：**A（硬件理解）、B（代码生成）、C（构建烧录）、D（调试观测）已实现**，E（验证交付）规划中。各阶段职责见根 [README](../README.md) 的「阶段体系：A → E」。

```text
💬 需求沟通（.embedded-agent/requirements.md）
   │
   ▼
🔎 A 硬件理解   w1-workflow verify-hardware
   │            原理图 → netlist → circuit_facts → board.yaml
   │            （缺 chip_pins.json 时会拦截，指引先生成并人工核对）
   ▼
✍️ B 代码生成   w1-workflow generate-firmware [--compile]
   │            board.yaml + 需求 → 四层架构工程骨架 + 驱动桩
   │            --compile 时追加真实编译联调   ←── 出问题时回到这一步
   ▼
🔨 C1 构建   c1-keil / c1-gcc / c1-eide / c1-aw313
   │
   │   编译失败 → 🤖 AI 读取编译错误 → 回到「代码生成」
   ▼
⚡ C2 烧录   c2-jlink / c2-openocd / c2-probe-rs / c2-jieli-isd
   │
   ▼
🔬 D1 调试观测   d1-serial 看日志 / c2-jlink 断点单步
   │
   │   调试异常 → 🤖 AI 读取调试信息 → 回到「代码生成」
   ▼
✅ E 验证交付（规划中）
```

A→B 的两条编排命令（也可按 skill 分步执行，见各 skill 的 SKILL.md）：

```bash
python w1-workflow/scripts/workflow_run.py verify-hardware  --workspace <工作区>
python w1-workflow/scripts/workflow_run.py generate-firmware --workspace <工作区> --compile
```

当调试发现问题时，AI 会自动形成 **读取错误 → 修改代码 → 重新编译 → 重新烧录 → 重新调试** 的闭环，无需人工干预。

<br>

<details>
<summary><b>典型例子：串口波特率调试全过程</b></summary>

1. AI 发现串口输出乱码
2. AI 读代码，定位到波特率配置错误（`9600` 写成了 `96000`）
3. AI 修正波特率配置
4. AI 调用 `c1-keil build` 重新编译
5. AI 调用 `c2-openocd flash` 重新烧录
6. AI 调用 `d1-serial monitor` 再次验证
7. 串口输出正常，闭环完成

</details>

<br>

> 此后的开发模式变为：**描述需求 → AI 生成代码 → 自动编译烧录调试 → 迭代修改，直到功能完成。**

---

> 有问题请提 [GitHub Issues](https://github.com/1chuxian1/embedded-agent/issues)，欢迎贡献 PR。
