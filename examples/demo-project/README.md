# demo-project — 可复现的最小示例

一块只有 1 颗 MCU（STM32F103C8）的 demo 板：从 KiCad 原理图开始，走完 A → B → C 三段——
读原理图 → 出板级事实 → 生成四层架构固件 → 编译出 ELF。

这份目录**既是预期结果的存档，也是自己跑一遍的起点**：输入只有一张原理图和一份需求，其余文件都是技能产物。

## 三步复现

前置：一个 AI 编码工具（Claude Code / Codex CLI / TRAE / Cursor，或 embedded-agent Desktop）。

**第 1 步 · 装技能**

```bash
npx skills add https://github.com/1chuxian1/embedded-agent -g -y
```

用 embedded-agent Desktop 的话跳过这步，23 个技能已内置。

**第 2 步 · 搭一个干净的工作区**（只放输入，不带参考产物）

```bash
mkdir -p ~/demo-repro/hardware ~/demo-repro/.embedded-agent
cp examples/demo-project/hardware/demo_board.kicad_sch ~/demo-repro/hardware/
cp examples/demo-project/.embedded-agent/requirements.md ~/demo-repro/.embedded-agent/
cp examples/demo-project/.embedded-agent/config.json ~/demo-repro/.embedded-agent/
cd ~/demo-repro
```

在该目录里打开 AI 会话（工作区指向它）。**不要**把本目录整个复制过去——`state.json` 已记录各阶段产物，再跑会走「已生成、跳过」路径，看不到真实生成过程。

**第 3 步 · 两句话跑完 A、B、C 三段**

```
/w1-workflow verify-hardware
/w1-workflow generate-firmware --compile
```

| 一句话 | 实际做的事 | 产物 |
|---|---|---|
| `verify-hardware` | a1 → a2 → a3 → a4 → a5 | `.embedded-agent/board.yaml` |
| `generate-firmware --compile` | b1 骨架 → b2 驱动桩 → b3 校验 + 真实编译 | `firmware/`、`firmware/build/firmware.elf` |

- 只想验证 A / B 两段，不碰编译：把 `--compile` 去掉。
- 加 `--compile` 需要 `arm-none-eabi-gcc`、`cmake`、`ninja` 在 PATH，并设置 `STM32HAL_DIR`（ST HAL 库不分发，来源见 [`firmware/hal/README.md`](./firmware/hal/README.md)）。
- 工具链不在 PATH 时，`c1-gcc` 会返回 `config_required` 与待填清单，按提示填工具路径即可。

## 预期结果

| 检查点 | 预期 |
|---|---|
| `a1-schematic` | 3 元件 / 8 网络 / 12 引脚，解析状态 `success` |
| `a2-circuit` | 8 个引脚全部给出角色，0 冲突、0 待确认问题 |
| `a3-pinmap` / `a4-power` / `a5-clock` | `board.yaml` 写入 8 个引脚、1 条电源轨、HSE + LSE |
| `b1-scaffold` | 18 个文件：`bsp/`、`interface/`、`app/`、`scheduler/` 四层 + 构建脚手架 |
| `b2-driver` | 按 `board.yaml` 的 uart 角色生成 3 个驱动文件 |
| `b3-validate` | 0 error / 0 warning，含 configure + build |
| `c1-gcc build` | `firmware/build/firmware.elf`，Flash 1.32% / RAM 7.93% |

其中两个 UART 引脚（PA9 / PA10）的角色在 `board.yaml` 里标为 `guessed`，芯片手册核对前属于待确认项；`/w1-workflow build-flash` 会在烧录前停在确认闸门（`needs_confirm` + 尺寸百分比），不接线不会真烧。

## 目录

| 路径 | 内容 | 谁产出的 |
|---|---|---|
| [`hardware/demo_board.kicad_sch`](./hardware/demo_board.kicad_sch) | 输入：KiCad 原理图 | 手写 |
| [`.embedded-agent/requirements.md`](./.embedded-agent/requirements.md) | 输入：需求（LED 500ms 翻转 / UART1 115200 日志 / 上电初始化时钟与 GPIO） | 手写 |
| [`.embedded-agent/config.json`](./.embedded-agent/config.json) | 输入：工程配置（原理图路径、`c1-gcc` preset 与尺寸上限、烧录设备） | 手写 |
| `.embedded-agent/schematic/netlist.json` | 网表 | a1-schematic |
| `.embedded-agent/schematic/circuit_facts.json` | 引脚角色推导与理由 | a2-circuit |
| `.embedded-agent/schematic/{pins,power,clock}.section.json`、`pin_map.xlsx`、`chip_pins.json`、`open_questions.json` | 板级事实分段与引脚表 | a2 / a3 / a4 / a5 |
| `.embedded-agent/board.yaml` | 汇总后的板级事实 | a3 / a4 / a5 |
| `firmware/ARCHITECTURE.md` | 分层映射与 include 约束 | b1-scaffold |
| `firmware/{bsp,interface,app,scheduler}/`、`board_config.h`、`CMakeLists.txt`、`CMakePresets.json`、`hal/` | 四层架构固件与构建配置 | b1-scaffold / b2-driver |
| `.embedded-agent/state.json` | 各阶段执行记录（状态、产物路径、时间戳） | 各技能追加 |

## 整理说明

本目录取自本机实跑结果，入库时只做了两处整理：

1. 产物里的本机绝对路径改成相对路径（`state.json`、`netlist.json`、`circuit_facts.json` 的路径字段），其余字段原样保留；
2. `firmware/build/` 与 `.embedded-agent/build/` 属构建产物（含本机工具链路径），不入库，按第 3 步重新生成。
