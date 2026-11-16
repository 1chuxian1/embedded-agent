# c1-aw313

**阶段 C1 · 构建**

Claude Code / WorkBuddy skill，用于杰理 AW31N / AW313N 系列 **Makefile SDK** 的工程发现、目标枚举、编译、清理、日志解析与固件体积分析。

- 工具链：杰理私有 `clang` + `q32s-lto-wrapper`（Windows 下路径由 board Makefile 硬编码为 `C:/JL/pi32/bin`）
- 定位：补齐 `c1-gcc` 明确不覆盖的纯 Makefile 工程
- **编译 + 生成镜像 + 打包固件**：覆盖 `RUN_POST_SCRIPT` 跳过烧录，再回放 `download.bat` 的 objcopy 段产出 `app.bin`，最后用 `isd_download -wait 0` 离线打包出 `jl_isd.fw` 与 `update.ufw`；烧录请使用 `c2-jieli-isd`（只烧，不重编也不重打包）

## 功能

- 扫描 workspace 下的 AW31N SDK 根，枚举根 Makefile 构建目标
- 执行 `make -j8 <target>`（默认 `aw31n_transfer`）、`make clean_<target>`
- 等价复现 `make_prompt.bat` 的 PATH 准备，但不启动交互式 cmd
- L1：编译 errors/warnings 解析 + 产物存在性与新鲜度校验
- L2：`app.bin` / `sdk.elf` 的 section 体积汇总（flash / ram 口径回显）
- 返回 `elf_file` / `flash_file` / `debug_file` / `log_file`，供 `c2-jieli-isd` 与 `w1-workflow` 串联

## 环境要求

- Windows（`OS=Windows_NT` 分支），杰理工具链已安装到 `C:/JL/pi32/bin`
- SDK 自带 `tools/utils/make.exe`（GNU Make 4.1）及 `true.exe`、`fixbat.exe`、`mkdir_win.exe`
- Python 3.x（仅标准库）

## 配置

### 环境级配置（skill/config.json）

复制 `config.example.json` 为 `config.json`：

```json
{
  "make_exe": "",
  "toolchain_dir": "C:/JL/pi32/bin",
  "objdump_exe": "",
  "jobs": 8,
  "timeout_sec": 900,
  "operation_mode": 1
}
```

| 字段 | 说明 |
|------|------|
| `make_exe` | 留空优先使用 `<SDK>/tools/utils/make.exe` |
| `toolchain_dir` / `objdump_exe` | 供 `size` 定位 `llvm-objdump.exe` |
| `jobs` | 并行数，默认 8 |
| `timeout_sec` | 默认 900；实测全量编译约 5 分钟 |
| `operation_mode` | `1` 直接执行 / `2` 风险摘要 / `3` 需 `--force` |

### 工程级配置（workspace/.embedded-agent/config.json）

```json
{
  "c1-aw313": {
    "project": ".",
    "target": "aw31n_transfer",
    "post_build_dir": "apps/app/post_build/bd47",
    "log_dir": ".embedded-agent/build"
  }
}
```

优先级：`CLI > 工程级配置 > 环境级配置 > state.json > 默认值/自动发现`。

## 子命令

| 脚本 | 子命令 | 用途 |
|------|--------|------|
| `aw313_project.py` | `scan` / `targets` | 发现 SDK 根 / 枚举目标 |
| `aw313_build.py` | `build` / `rebuild` / `clean` / `size` / `verify` | 增量编译 / 全量重编（clean+build）/ 清理 / 体积分析 / 产物校验 |

```bash
python <skill-dir>/scripts/aw313_build.py build --project <SDK根> --json
python <skill-dir>/scripts/aw313_build.py rebuild --project <SDK根> --json
python <skill-dir>/scripts/aw313_build.py build --dry-run --json
python <skill-dir>/scripts/aw313_build.py size --json
```

## 使用说明

- `build` 成功后写回工程配置与 `state.json:last_build`，`flash_file` 指向 `sdk.elf`
- 发现多个 SDK 工程时只返回候选，不自动猜测
- 用户说「全量编译 / 重新编译 / clean build」时用 `rebuild`（先 `clean_<target>` 再 build）；普通 `build` 不隐式清理
- 烧录不需要重新编译：`c2-jieli-isd` 会对已有 `sdk.elf` 执行 `download.bat`

链路细节与排错见 [references/build-notes.md](references/build-notes.md)。
