# a2-circuit

**阶段 A2 · 质量门禁**

电路核验 skill：读取 a1 的网表与手动维护的芯片引脚定义，做引脚覆盖门禁、电路不变量校验和
角色推断，产出硬件事实报告与待确认清单。

## 功能

- 引脚覆盖门禁：芯片每个引脚都有记录，缺失按 NC 补齐
- 电路不变量校验：单驱动冲突（error）、电源特征缺失（warning）、三态共网（info）
- 引脚角色推断：电气拓扑传播优先、芯片定义其次、网络名语义兜底，标注三档证据
  （verified / derived / guessed），每条结论带依据链与推翻条件
- 待确认清单：推断不了的引脚落 `open_questions.json`，补充证据后重跑收敛

## 环境要求

- Python 3.10+
- `jsonschema`（可选，缺失时仍有内置结构校验）

## 输入

| 来源 | 路径 |
|---|---|
| 网表 | `.embedded-agent/schematic/netlist.json`（a1 产出） |
| 芯片引脚定义 | `.embedded-agent/schematic/chip_pins.json`（手动维护） |
| 推断规则 | `a2-circuit/rules.json`（外置可改） |

`chip_pins.json`：

```json
{
  "designator": "U1",
  "pins": [
    { "pin": "1", "name": "VDD" },
    { "pin": "2", "name": "PA0" }
  ]
}
```

可用生成器从网表自动生成骨架（生成后需人工核对）：

```bash
python scripts/chip_pins_generate.py --workspace . [--mcu-designator U1] [--force]
python scripts/chip_pins_generate.py --workspace . --from csv --csv pins.csv
```

## 产物

- `.embedded-agent/schematic/circuit_facts.json`（结构见 [schemas/circuit_facts.schema.json](schemas/circuit_facts.schema.json)）
- `.embedded-agent/schematic/open_questions.json`（待人工/AI 补充的判定）
- `.embedded-agent/state.json` 的 `a2-circuit` 字段

## 用法

```bash
python scripts/circuit_build.py --workspace .
```

## 说明

推断理论与核验规则见 [SKILL.md](SKILL.md)。
