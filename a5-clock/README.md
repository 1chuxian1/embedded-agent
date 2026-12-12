# a5-clock

**阶段 A5 · 契约派生**

时钟树 skill：从 a2 的硬件事实报告识别 HSE/LSE 与时钟引脚，写入 `board.yaml` 的 `clock` 段。

## 功能

- 识别高速晶振（HSE / XTAL / OSC）
- 识别低速晶振（LSE / RTC）
- 汇总进 `board.yaml`

## 环境要求

- Python 3.10+
- 无第三方依赖

## 输入 / 产物

| 项 | 路径 |
|---|---|
| 输入：硬件事实 | `.embedded-agent/schematic/circuit_facts.json` |
| 产物：时钟段 | `.embedded-agent/schematic/clock.section.json` |
| 产物：板级契约 | `.embedded-agent/board.yaml` |

## 用法

```bash
python scripts/clock_build.py --workspace .
```

## 说明

`clock` 段结构见 [SKILL.md](SKILL.md)。
