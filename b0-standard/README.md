# b0-standard

**阶段 B0 · 全生命周期编码约束**

架构与编码规范 skill：定义四层架构边界、编码原则、禁忌清单、命名约定与调度档位决策。
知识型 skill，无脚本；所有嵌入式 C 代码（生成的和手写的）落盘前都以本规范为准。

## 功能

- 四层架构定义（bsp/interface/app/scheduler）与每层允许/禁止清单
- 五条编码原则 + 六个禁忌场景，各配可执行的规则条目
- 命名约定、`board_config.h` 出口规范、调度档位决策表
- 代码落盘自检清单（与 b3-validate 的 lint 规则对应）

## 使用

生成工程骨架、生成驱动、校验代码、手写或修改业务代码前阅读：

- 规范入口见 [SKILL.md](SKILL.md)
- 分层边界见 [references/architecture.md](references/architecture.md)
- 自检清单见 [references/review-checklist.md](references/review-checklist.md)

## 说明

- 校验由 b3-validate 机器执行，本 skill 只提供规范文本
- 架构思想来源与重写声明见 [references/sourcing.md](references/sourcing.md)
