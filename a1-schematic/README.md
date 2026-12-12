# a1-schematic

**阶段 A1 · 数据输入**

原理图读取 skill：把 Altium、KiCad 或 PDF 原理图解析成 EDA 无关的通用网表。

## 功能

- 解析 Altium `.SchDoc` / `.PrjPcb`（经 `altium-monkey`）
- 解析 KiCad `.kicad_sch`（纯标准库，无需第三方依赖）
- 解析 PDF 原理图（文字层推断，带置信度与人工核对提示）
- 统一输出元件 / 网络 / 引脚级连接的通用网表

## 环境要求

- Python 3.10+
- Altium 输入：`altium-monkey`（AGPL-3.0，可选，不随仓库分发）
- PDF 输入：`pdfplumber`（可选）
- 契约校验：`jsonschema`（可选，缺失时跳过校验并告警）

## 配置

工程级配置在 `.embedded-agent/config.json`：

```json
{
  "a1-schematic": {
    "schematic_path": "hardware/board.SchDoc",
    "eda_tool": "altium",
    "output_dir": ".embedded-agent/schematic"
  }
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `schematic_path` | 是 | 原理图路径 |
| `eda_tool` | 否 | `altium` / `kicad` / `pdf`，缺省按扩展名推断 |
| `output_dir` | 否 | 产物目录，默认 `.embedded-agent/schematic` |

## 产物

- `.embedded-agent/schematic/netlist.json`：通用网表（结构见 [schemas/netlist.schema.json](schemas/netlist.schema.json)）
- `.embedded-agent/state.json` 的 `a1-schematic` 字段：只存路径与统计

## 用法

```bash
python scripts/schematic_build.py --workspace .
```

## 说明

通用网表契约定义见 [SKILL.md](SKILL.md)。
