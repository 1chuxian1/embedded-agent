# HAL 库来源说明

本仓库不分发 ST HAL 库（版权归 ST）。编译前需要用户自备：

1. STM32CubeF1（或 CubeMX 生成的工程）中的 HAL 驱动源码与 CMSIS 头文件；
2. 对应型号的启动文件与链接脚本（STM32CubeF1 的 `Source/Templates/gcc` 下已自带）。

编译时只需告诉构建系统一个路径：

```bash
export STM32HAL_DIR=<STM32CubeF1 根目录>
cmake --preset default && cmake --build --preset default
```

启动文件与链接脚本会按 `STM32_DEVICE` 自动推导（如 `STM32F103xB` →
`startup_stm32f103xb.s` + `STM32F103XB_FLASH.ld`）；换型号只改 `STM32_DEVICE`。
欲指向自定义文件，覆盖 `-DSTARTUP_FILE=` / `-DLDSCRIPT=` 即可。

`arm-none-eabi-gcc` 与 `ninja` 需在 PATH 中；装了 STM32CubeIDE 的话，
工具链在 IDE 安装目录的 `plugins/com.st.stm32cube.ide.mcu.externaltools.*` 下。
