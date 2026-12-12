# a3-pinmap

**阶段 A3 · 契约派生**

引脚映射 skill：从 a2 的硬件事实报告派生 `board.yaml` 的 `pins` 段，并汇总完整 `board.yaml`。

## 功能

- 把每个引脚的位号、引脚号、名称、网络、角色、证据等级写入 `pins` 段
- 汇总 `pins` / `power` / `clock` 三段生成 `.embedded-agent/board.yaml`

## 环境要求

- Python 3.10+
- 无第三方依赖（YAML 为内置最小发射器）

## 输入 / 产物

| 项 | 路径 |
|---|---|
| 输入：硬件事实 | `.embedded-agent/schematic/circuit_facts.json` |
| 产物：引脚段 | `.embedded-agent/schematic/pins.section.json` |
| 产物：引脚表 Excel | `.embedded-agent/schematic/pin_map.xlsx`（openpyxl 可选） |
| 产物：板级契约 | `.embedded-agent/board.yaml` |

## 用法

```bash
python scripts/pinmap_build.py --workspace .
```

## 说明

`board.yaml` 结构见 [SKILL.md](SKILL.md)。
