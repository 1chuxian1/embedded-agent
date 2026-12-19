# b1-scaffold

**阶段 B1 · 代码生成**

工程骨架生成 skill：从 A 阶段硬件事实生成 STM32 HAL 四层架构可编译骨架，
`board_config.h` 把引脚/时钟/波特率事实编译成宏，消灭硬编码。

## 功能

- 四层目录生成：`bsp/`（驱动）、`interface/`（抽象接口）、`app/`（业务占位）、`scheduler/`（空调度）
- `board_config.h`：从 circuit_facts / power / clock 段生成硬件常量宏，`guessed` 引脚带待确认注释
- `ARCHITECTURE.md`：调度档位决策（任务 ≤5 → 超循环+时间片）与分层约束
- `CMakeLists.txt` + `CMakePresets.json` 裸机构建脚本（`--preset default` 直接可构建）
- `hal/` HAL 配置模板（模块开关、时钟宏引用 board_config.h）；HAL 库用户自备，不随仓库分发
- 幂等：已存在文件不覆盖（`--force` 才覆盖）

## 环境要求

- Python 3.10+（生成器只用标准库）
- 编译时需要 arm-none-eabi-gcc + cmake + ninja + STM32CubeF1（用户提供，见生成目录内 `hal/README.md`）
- 启动文件与链接脚本按 `STM32_DEVICE` 自动推导，换型号只改这一个变量

## 输入

| 来源 | 路径 |
|---|---|
| 硬件事实 | `.embedded-agent/schematic/circuit_facts.json`（必需） |
| 电源/时钟段 | `.embedded-agent/schematic/power.section.json` / `clock.section.json` |
| 需求描述 | `.embedded-agent/requirements.md`（影响调度档位） |

## 产物

默认 `firmware/` 目录；`.embedded-agent/state.json` 的 `b1-scaffold` 字段存指针与计数。

## 用法

```bash
python scripts/scaffold_build.py --workspace . [--project-dir firmware] [--force]
```

## 说明

生成前阅读 b0-standard；驱动桩由 b2-driver 补充；校验由 b3-validate 执行。
