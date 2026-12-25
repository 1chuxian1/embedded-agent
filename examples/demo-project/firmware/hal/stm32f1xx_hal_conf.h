/** HAL 配置: 只启用骨架用到的模块，按需增删模块开关。
 *  时钟频率引用 board_config.h，保持硬件常量单一出口。
 *  注意: stm32f1xx_hal.h 的第一条 include 就是本文件，因此这里必须先引入
 *  CMSIS 设备头与已启用模块的头文件，否则 uint32_t 等类型定义缺失。
 */
#ifndef STM32F1xx_HAL_CONF_H
#define STM32F1xx_HAL_CONF_H

#include "board_config.h"
#include "stm32f1xx.h"

/* ---- 模块开关 ---- */
#define HAL_MODULE_ENABLED
#define HAL_CORTEX_MODULE_ENABLED
#define HAL_RCC_MODULE_ENABLED
#define HAL_FLASH_MODULE_ENABLED
#define HAL_GPIO_MODULE_ENABLED

/* ---- 时钟与系统参数 ---- */
#ifndef HSE_VALUE
#ifdef HSE_FREQ_HZ
#define HSE_VALUE    HSE_FREQ_HZ
#else
#define HSE_VALUE    8000000U /* TODO: board_config.h 未提供 HSE_FREQ_HZ，按默认值占位 */
#endif
#endif
#define HSE_STARTUP_TIMEOUT 100U
#define HSI_VALUE    8000000U
#define HSI_STARTUP_TIMEOUT 80U
#ifndef LSE_VALUE
#ifdef LSE_FREQ_HZ
#define LSE_VALUE    LSE_FREQ_HZ
#else
#define LSE_VALUE    32768U
#endif
#endif
#define LSE_STARTUP_TIMEOUT 5000U
#define LSI_VALUE    40000U
#define VDD_VALUE    3300U
#define TICK_INT_PRIORITY 15U
#define USE_RTOS     0U
#define PREFETCH_ENABLE 1U
#define USE_FULL_ASSERT 0U

/* ---- 已启用模块的头文件 ---- */
#ifdef HAL_CORTEX_MODULE_ENABLED
#include "stm32f1xx_hal_cortex.h"
#endif
#ifdef HAL_RCC_MODULE_ENABLED
#include "stm32f1xx_hal_rcc.h"
#include "stm32f1xx_hal_rcc_ex.h"
#endif
#ifdef HAL_FLASH_MODULE_ENABLED
#include "stm32f1xx_hal_flash.h"
#include "stm32f1xx_hal_flash_ex.h"
#endif
#ifdef HAL_GPIO_MODULE_ENABLED
#include "stm32f1xx_hal_gpio.h"
#endif

/* ---- 断言 ---- */
#ifdef USE_FULL_ASSERT
void assert_failed(uint8_t *file, uint32_t line);
#define assert_param(expr) ((expr) ? (void)0U : assert_failed((uint8_t *)__FILE__, __LINE__))
#else
#define assert_param(expr) ((void)0U)
#endif

#endif /* STM32F1xx_HAL_CONF_H */
