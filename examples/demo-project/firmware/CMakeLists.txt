cmake_minimum_required(VERSION 3.20)
# 裸机目标: 不套用宿主 CRT；编译器探测用静态库，避免按宿主平台链接测试程序
set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR arm)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
project(firmware C ASM)

# STM32CubeF1 根目录: 传 -DSTM32HAL_DIR=<路径>，或设置同名环境变量
set(STM32HAL_DIR "$ENV{STM32HAL_DIR}" CACHE PATH "STM32CubeF1 根目录")
if(NOT STM32HAL_DIR)
    message(FATAL_ERROR "未指定 STM32HAL_DIR: 传 -DSTM32HAL_DIR=<STM32CubeF1 根目录> 或设置同名环境变量（见 hal/README.md）")
endif()

# 设备宏决定启动文件与链接脚本名；型号不同则改这里
set(STM32_DEVICE "STM32F103xB" CACHE STRING "设备宏")
string(TOLOWER "${STM32_DEVICE}" _dev_lower)
string(TOUPPER "${STM32_DEVICE}" _dev_upper)
set(_cmsis_gcc "${STM32HAL_DIR}/Drivers/CMSIS/Device/ST/STM32F1xx/Source/Templates/gcc")
set(STARTUP_FILE "${_cmsis_gcc}/startup_${_dev_lower}.s" CACHE FILEPATH "启动文件")
set(LDSCRIPT "${_cmsis_gcc}/linker/${_dev_upper}_FLASH.ld" CACHE FILEPATH "链接脚本")
# CMSIS 系统初始化（Reset_Handler 会调用其中的 SystemInit）
set(SYSTEM_FILE "${STM32HAL_DIR}/Drivers/CMSIS/Device/ST/STM32F1xx/Source/Templates/system_stm32f1xx.c" CACHE FILEPATH "CMSIS system 文件")
if(NOT EXISTS "${STARTUP_FILE}")
    message(FATAL_ERROR "启动文件不存在: ${STARTUP_FILE}（核对 STM32HAL_DIR 与 STM32_DEVICE）")
endif()
if(NOT EXISTS "${LDSCRIPT}")
    message(FATAL_ERROR "链接脚本不存在: ${LDSCRIPT}（核对 STM32HAL_DIR 与 STM32_DEVICE）")
endif()
if(NOT EXISTS "${SYSTEM_FILE}")
    message(FATAL_ERROR "SystemInit 源文件不存在: ${SYSTEM_FILE}")
endif()

set(CPU_FLAGS -mcpu=cortex-m3 -mthumb -ffunction-sections -fdata-sections)

file(GLOB HAL_SRC "${STM32HAL_DIR}/Drivers/STM32F1xx_HAL_Driver/Src/*.c")
list(FILTER HAL_SRC EXCLUDE REGEX "_template|_ll_")

add_executable(firmware
    bsp/bsp_gpio.c
    bsp/bsp_board.c
    app/app_example.c
    scheduler/scheduler.c
    scheduler/tasks.c
    scheduler/main.c
    ${HAL_SRC}
    ${SYSTEM_FILE}
    ${STARTUP_FILE}
)

target_include_directories(firmware PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
    bsp interface app scheduler
    ${STM32HAL_DIR}/Drivers/STM32F1xx_HAL_Driver/Inc
    ${STM32HAL_DIR}/Drivers/CMSIS/Device/ST/STM32F1xx/Include
    ${STM32HAL_DIR}/Drivers/CMSIS/Include
    hal
)

target_compile_definitions(firmware PRIVATE ${STM32_DEVICE} USE_HAL_DRIVER)
target_compile_options(firmware PRIVATE ${CPU_FLAGS})
set_target_properties(firmware PROPERTIES SUFFIX ".elf")
target_link_options(firmware PRIVATE -mcpu=cortex-m3 -mthumb --specs=nano.specs
    -T${LDSCRIPT} -Wl,--gc-sections)
