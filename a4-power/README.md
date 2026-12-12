# a4-power

**阶段 A4 · 契约派生**

电源与复位 skill：从 a2 的硬件事实报告提取电源轨与复位源，写入 `board.yaml` 的 `power` 段。

## 功能

- 按网络聚合角色为 `power` 的引脚为电源轨
- 提取复位源
- 汇总进 `board.yaml`

## 环境要求

- Python 3.10+
- 无第三方依赖

## 输入 / 产物

| 项 | 路径 |
|---|---|
| 输入：硬件事实 | `.embedded-agent/schematic/circuit_facts.json` |
| 产物：电源段 | `.embedded-agent/schematic/power.section.json` |
| 产物：板级契约 | `.embedded-agent/board.yaml` |

## 用法

```bash
python scripts/power_build.py --workspace .
```

## 说明

`power` 段结构见 [SKILL.md](SKILL.md)。
