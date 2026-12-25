# 架构决策记录（ARCHITECTURE.md）

- 芯片: STM32F103C8
- 生成时间: 2026-12-12T19:36:36+08:00
- 调度档位: 超循环 + 时间片
- 任务数量: 3（来源: requirements.md）

## 分层映射

| 目录 | 层 | 职责 |
|---|---|---|
| bsp/ | 硬件驱动层 | HAL 调用、引脚/外设基础读写，禁业务 |
| interface/ | 设备抽象层 | 统一接口，纯头文件，禁引 HAL |
| app/ | 业务逻辑层 | 产品功能，只调抽象接口 |
| scheduler/ | 应用调度层 | 任务表、时间片、异常兜底 |

## 约束

- 硬件常量唯一出口: board_config.h（改板子重跑 b1-scaffold）
- include 方向只允许自上而下: app -> interface, bsp -> HAL + board_config.h, scheduler -> app
- 中断服务函数只出现在 bsp/，函数体内只投递事件

决策依据见 b0-standard/references/scheduling.md；任务变更后重新评估档位。
