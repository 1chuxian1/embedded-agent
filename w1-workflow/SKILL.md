---
name: w1-workflow
description: >-
  embedded-agent 的薄编排层，用于在当前 workspace 中发现工程、选择 build/flash/debug/observe
  后端、串联 .embedded-agent/state.json，并聚合底层 skill 的结果。
  当用户明确输入以下命令之一："一键构建烧录"、"自动诊断"、"串起 build -> flash -> debug -> observe" 或显式调用 /w1-workflow 时触发。
argument-hint: "[plan|build|build-flash|build-debug|observe|diagnose] ..."
---

# w1-workflow · 流程编排

> 阶段 W1 · 流程编排

本 skill 不重复实现底层逻辑，只做发现、选择、串联和聚合。

支持 **c1-keil** / **c1-gcc** / **c1-eide** 三种构建后端，以及 **c2-jlink** / **c2-openocd** / **c2-probe-rs** 三种 flash/debug/observe 后端。

`observe` 阶段当前会给出 `c2-jlink:rtt`、`c2-jlink:swo`、`c2-openocd:semihosting`、`c2-openocd:itm`、`c2-probe-rs:rtt` 这几类候选观测后端。

## 命令

```bash
python <skill-dir>/scripts/workflow_plan.py --json
python <skill-dir>/scripts/workflow_run.py plan --json
python <skill-dir>/scripts/workflow_run.py build --json
python <skill-dir>/scripts/workflow_run.py build-flash --json
python <skill-dir>/scripts/workflow_run.py build-debug --json
python <skill-dir>/scripts/workflow_run.py observe --json
python <skill-dir>/scripts/workflow_run.py diagnose --json
```

## 配置说明

w1-workflow 不再维护独立的工程配置结构，所有工程参数统一从 `.embedded-agent/config.json` 读取。

### 配置结构

`.embedded-agent/config.json` 中的 `w1-workflow` 段仅包含首选后端配置：

```json
{
  "w1-workflow": {
    "preferred_build": "auto",
    "preferred_flash": "auto",
    "preferred_debug": "auto",
    "preferred_observe": "auto"
  }
}
```

w1-workflow 通过读取 `.embedded-agent/config.json` 中其他 skill 的配置段来获取工程参数（如 `c1-keil.project`、`c1-eide.project`、`c1-eide.config`、`c2-jlink.device`、`c2-probe-rs.chip` 等）。

### 参数解析顺序

按以下决策树依次判断，命中即停止：

1. **CLI 参数**（优先级最高）
   - 条件：用户在命令行传入 `--build-backend`、`--flash-backend` 等参数
   - 示例：`workflow_run.py build-flash --build-backend=c1-keil --flash-backend=c2-jlink`
   - `--build-backend` 可选值：`auto` / `c1-keil` / `c1-gcc` / `c1-eide`
   - 行为：直接使用该参数指定的后端，跳过后续步骤

2. **配置文件**（次优先）
   - 条件：CLI 未指定，且 `.embedded-agent/config.json` 的 `w1-workflow` 段中对应 `preferred_*` 字段不为 `"auto"`
   - 示例：`"preferred_build": "c1-keil"` → 使用 c1-keil 作为构建后端
   - 行为：读取配置值并使用，跳过自动发现

3. **自动发现**（兜底）
   - 条件：CLI 未指定，且配置中 `preferred_*` 为 `"auto"` 或字段缺失
   - 示例：`"preferred_flash": "auto"` → 扫描 workspace 自动推断可用 flash 后端
   - 行为：枚举候选后端列表；若唯一则直接使用，若多个则返回列表请用户确认

成功执行后，实际使用的后端会自动写回 `.embedded-agent/config.json` 的 `w1-workflow` 段。

## 规则

- 发现多个工程或多个候选后端时，只返回候选列表，不自动猜测
- 构建、烧录、调试、观测之间优先通过 `.embedded-agent/state.json` 串联
- `observe` 只生成推荐命令，不在 workflow 内直接长时间占用观测通道
- 失败时优先返回哪个阶段失败，以及底层脚本的结构化错误
- w1-workflow 与其他 Skill 的协同只通过 `.embedded-agent/config.json`、`.embedded-agent/state.json` 和子进程调用底层 Skill
