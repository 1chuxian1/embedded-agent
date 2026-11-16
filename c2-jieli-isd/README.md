# c2-jieli-isd

**阶段 C2 · 烧录**

Claude Code / WorkBuddy skill，用于杰理 AW31N / AW313N 的 USB 烧录与固件打包。与 `c2-jlink` / `c2-openocd` / `c2-probe-rs` 并列，但走的是杰理私有 `isd_download.exe` 通道，不依赖 SWD/JTAG。

- 输入：`c1-aw313` 产出的 `sdk.elf` 与 `pre_build` 生成的 `download.bat`
- 输出：`app.bin` / `sdk.bin` / `sdk.lst` / `update.ufw`
- **不重新编译**

## 功能

- `status`：检查烧录前置文件（含从 `download.bat` 解析出的 `-key` 密钥文件）是否齐全
- `plan`：回显完整命令与 `isd_download.exe` 参数，不执行
- `flash`：执行 `download.bat sdk`，带超时、日志、返回码 + `update.ufw` 时间戳双重判定
- 校验 `state.last_build.status`，失败构建后拒绝烧录

## 环境要求

- Windows，杰理 USB 升级工具已连接，**目标板已进入编程模式**
- `post_build/bd47/` 内自带 `isd_download.exe`、`ufw_maker.exe`、`isd_config.ini`、key 文件
- Python 3.x（仅标准库）

## 配置

复制 `config.example.json` 为 `config.json`：

```json
{
  "timeout_sec": 420,
  "wait_sec": 30,
  "operation_mode": 2
}
```

| 字段 | 说明 |
|------|------|
| `timeout_sec` | 默认 420，整体执行超时上限（兜底） |
| `wait_sec` | 默认 30，`isd_download.exe -wait` 秒数（SDK 模板是 300，执行时改写） |
| `operation_mode` | `1` 直接执行 / `2` 执行并回显风险摘要（默认）/ `3` 需 `--force` |

工程级配置在 `workspace/.embedded-agent/config.json` 的 `c2-jieli-isd` 段，字段：`project`、`post_build_dir`、`elf_name`、`log_dir`。

## 使用

日常只需要一条命令（`flash` 自带前置校验，失败会直接返回原因）：

```bash
python <skill-dir>/scripts/isd_flash.py flash --workspace <workspace> --json
```

排障或想先看命令时再用：

```bash
python <skill-dir>/scripts/isd_flash.py status --workspace <workspace> --json   # 前置文件 + prep_mode + wait_sec
python <skill-dir>/scripts/isd_flash.py plan --workspace <workspace> --json     # 展示 isd_download 命令
python <skill-dir>/scripts/isd_flash.py flash --workspace <workspace> --dry-run --json
```

`error.code` 已覆盖常见失败：`device_offline`（没进编程模式，只打包未写板）、`flash_failed`、`no_artifact_update`、`build_not_clean`、`timeout`；`next_actions` 直接给出下一步。

`w1-workflow` 的 `build-flash` 会把 `state.last_build.flash_file`（`sdk.elf`）作为 `--file` 传入，自动推出 `post_build` 目录与 ELF 名。

## 判据与边界

成功 = 返回码 0 **且 `update.ufw` 的 mtime 刷新**。只看返回码会误判，因为 `download.bat` 末尾的 `copy` / `del` / `ping` 可能让整批脚本以 0 结束。

`jl_isd.fw` / `update.ufw` 由 `c1-aw313` 在编译阶段打包，`app.bin` 新鲜且固件已存在时本 skill 默认进入 burn_only：只执行 `isd_download` 一行，不重跑 objcopy，也不重跑 `ufw_maker`。物理写入结果无法在仓库内验证，工具链跑通后仍需人工确认目标板行为。

`download.bat` 逐行说明与排错见 [references/download-notes.md](references/download-notes.md)。
