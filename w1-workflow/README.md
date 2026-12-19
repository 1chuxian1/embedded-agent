# w1-workflow

**阶段 W1 · 流程编排（横跨 A / B / C / D）**

`w1-workflow` 是一个薄编排层，只负责：

- 发现当前 workspace 中的 Keil / GCC / EIDE / AW313 Makefile SDK 工程
- 选择构建、烧录、调试、观测后端
- 串联 `.embedded-agent/state.json`
- 聚合底层脚本输出

当前 `observe` 阶段会返回 `c2-jlink:rtt`、`c2-jlink:swo`、`c2-openocd:semihosting`、`c2-openocd:itm`、`c2-probe-rs:rtt` 这几类候选观测后端。

它不会重写底层构建器、烧录器或 GDB 解析逻辑。

## 命令

```bash
# 首次接入：生成配置骨架 / 只读体检
python w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json
python w1-workflow/scripts/workflow_preflight.py --workspace <workspace> --action build-flash --json

python w1-workflow/scripts/workflow_plan.py --json
python w1-workflow/scripts/workflow_run.py plan --json

# A / B 阶段链：原理图 → board.yaml；board.yaml + 需求 → 四层工程
python w1-workflow/scripts/workflow_run.py verify-hardware --json
python w1-workflow/scripts/workflow_run.py generate-firmware --json
# generate-firmware 加 --compile 时由 b3 追加真实编译联调（需工具链与 HAL 就绪）
python w1-workflow/scripts/workflow_run.py generate-firmware --compile --json

python w1-workflow/scripts/workflow_run.py build --json
python w1-workflow/scripts/workflow_run.py build-flash --json
python w1-workflow/scripts/workflow_run.py build-debug --json
python w1-workflow/scripts/workflow_run.py observe --json
python w1-workflow/scripts/workflow_run.py diagnose --json
```

## 首次接入：初始化与前置体检

全量安装 skill 只装了脚本，不知道本机的 IDE 工具链路径与芯片型号。`build` / `build-flash` / `build-debug` 会先做只读前置体检，缺项时**不编译**，返回 `config_required` 与 `details.missing[]` 待问清单（每项含 `question`、`target_file`、`reason`）。

```bash
# 1. 看还缺什么（纯只读）
python w1-workflow/scripts/workflow_preflight.py --workspace <workspace> --action build-flash --json

# 2. 生成配置骨架：只写已探明的工程路径、首选后端、通过校验的工具路径，不覆盖已有值
python w1-workflow/scripts/workflow_init.py --workspace <workspace> --dry-run --json
python w1-workflow/scripts/workflow_init.py --workspace <workspace> --json

# 3. 芯片型号等必填项按 missing[].question 向开发者确认后写入，再重跑 build
```

- 工具路径解析：`skill/config.json` → 系统 `PATH` → 常见安装路径；疑似误命中（如 JDK 的 `JLink.exe`）只告警不写入。
- `device` / `chip` / `board` / `preset` / `config` 一律不代填，禁止自动猜测。
- `plan` / `diagnose` / `observe` 不拦截；老工程或 CI 可给 `workflow_run.py` 追加 `--no-preflight`。
- AI 会话层收到 `config_required` 时应按清单一次问齐，规则见 `SKILL.md` 的「配置询问协议」。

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
  "c1-aw313": { "project": "...", "target": "aw31n_transfer" },
  "c2-jlink": { "device": "...", "interface": "SWD" },
  "c2-openocd": { "board": "...", "interface": "..." },
  "c2-probe-rs": { "chip": "...", "protocol": "swd" },
  "c2-jieli-isd": { "post_build_dir": "apps/app/post_build/bd47" }
}
```

AW313 工程建议固定 `"preferred_build": "c1-aw313"` 与 `"preferred_flash": "c2-jieli-isd"`；`build-flash` 会先由 `c1-aw313` 编译、生成镜像并打包 `jl_isd.fw` / `update.ufw`，再由 `c2-jieli-isd` 只执行烧录命令完成 USB 烧写。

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
