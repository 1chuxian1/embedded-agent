# w1-workflow

**阶段 W1 · 流程编排**

`w1-workflow` 是一个薄编排层，只负责：

- 发现当前 workspace 中的 Keil / GCC / EIDE 工程
- 选择构建、烧录、调试、观测后端
- 串联 `.embedded-agent/state.json`
- 聚合底层脚本输出

当前 `observe` 阶段会返回 `c2-jlink:rtt`、`c2-jlink:swo`、`c2-openocd:semihosting`、`c2-openocd:itm`、`c2-probe-rs:rtt` 这几类候选观测后端。

它不会重写底层构建器、烧录器或 GDB 解析逻辑。

## 命令

```bash
python w1-workflow/scripts/workflow_plan.py --json
python w1-workflow/scripts/workflow_run.py plan --json
python w1-workflow/scripts/workflow_run.py build --json
python w1-workflow/scripts/workflow_run.py build-flash --json
python w1-workflow/scripts/workflow_run.py build-debug --json
python w1-workflow/scripts/workflow_run.py observe --json
python w1-workflow/scripts/workflow_run.py diagnose --json
```

## 配置

w1-workflow 不再维护独立的工程配置结构，所有工程参数统一从 `.embedded-agent/config.json` 读取。

### 工程级共享配置

在 `.embedded-agent/config.json` 中，`w1-workflow` 段仅包含首选后端配置：

```json
{
  "w1-workflow": {
    "preferred_build": "auto",
    "preferred_flash": "auto",
    "preferred_debug": "auto",
    "preferred_observe": "auto"
  },
  "c1-keil": { "project": "...", "target": "..." },
  "c1-gcc": { "project": "...", "preset": "..." },
  "c1-eide": { "project": "...", "config": "..." },
  "c2-jlink": { "device": "...", "interface": "SWD" },
  "c2-openocd": { "board": "...", "interface": "..." },
  "c2-probe-rs": { "chip": "...", "protocol": "swd" }
}
```

### 参数解析顺序

1. **CLI 参数**（如 `--build-backend=c1-keil`）优先级最高
2. **`.embedded-agent/config.json`** 中的 `w1-workflow` 段配置
3. **自动发现**（当 `preferred_*` 为 `"auto"` 时）

成功执行后，实际使用的后端会自动写回 `.embedded-agent/config.json` 的 `w1-workflow` 段，供下次使用。

### 与其他 Skill 的协同

w1-workflow 与其他 Skill 的协同只通过以下方式：
- `.embedded-agent/config.json`：读取各 Skill 的工程配置
- `.embedded-agent/state.json`：读取/写入运行状态
- 子进程调用底层 Skill 脚本
