# b2-driver

**阶段 B2 · 代码生成**

外设驱动桩生成 skill：按硬件事实中的外设角色生成"抽象接口 + BSP 驱动桩"，
桩函数只有 TODO 与错误码，保证可编译。

## 功能

- 角色映射：`uart_tx/uart_rx → uart`（同实例合并）、`spi`、`i2c`、`can`、`adc`、`pwm`
- 每个设备生成三件套：`interface/<设备>_api.h`（纯接口）+ `bsp/bsp_<设备>.h` + `bsp/bsp_<设备>.c`（桩）
- 桩内引脚来源注释回链 A 阶段事实；接口头文件禁引 HAL
- `gpio` 驱动对由 b1-scaffold 生成；其余角色（电源/时钟等）不生成驱动
- 幂等：已存在文件不覆盖（`--force` 才覆盖）

## 环境要求

- Python 3.10+（只用标准库）

## 输入

| 来源 | 路径 |
|---|---|
| 硬件事实 | `.embedded-agent/schematic/circuit_facts.json` |
| 工程骨架 | `<工程目录>/board_config.h`（b1-scaffold 产物） |

## 产物

`interface/` 与 `bsp/` 下的驱动对文件；`.embedded-agent/state.json` 的 `b2-driver` 字段。

## 用法

```bash
python scripts/driver_build.py --workspace . [--project-dir firmware] [--force]
```

## 说明

生成前阅读 b0-standard；校验由 b3-validate 执行。
