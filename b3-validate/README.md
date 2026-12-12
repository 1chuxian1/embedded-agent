# b3-validate

**阶段 B3 · 生成即校验**

生成代码校验 skill：对四层架构工程执行机器可查的架构 lint（从 b0-standard 规则派生），
可选触发 c1-gcc 编译联调；错误回灌给 b1/b2 修正。

## 功能

- 六条架构 lint：分层越界（error）、接口纯净（error）、驱动层边界（error）、
  中断黑名单（error）、魔法数字（warning）、include 环（error）
- `--compile` 触发 c1-gcc 编译联调：依次 configure、build（preset 默认 `default`）；
  工具链不可用或未配置时优雅降级为 skipped + 指引
- 有 error 返回码 1，通过返回码 0；结果写入 state 供 w1 编排读取

## 环境要求

- Python 3.10+（lint 只用标准库）
- 编译联调（可选）：arm-none-eabi-gcc + cmake + ninja + STM32CubeF1（用户提供）
- 工具链路径优先读工程级 `c1-gcc.toolchain_path`，其次看 PATH；HAL 根目录用 `STM32HAL_DIR`

## 输入

| 来源 | 路径 |
|---|---|
| 生成工程 | `<工程目录>`（默认 firmware） |

## 产物

校验结果 JSON（stdout）与 `.embedded-agent/state.json` 的 `b3-validate` 字段。

## 用法

```bash
python scripts/validate_build.py --workspace . [--project-dir firmware] [--compile]
```

## 说明

规则文本见 b0-standard；分层/中断/硬编码三类条目与本 skill 的 lint 一一对应。
