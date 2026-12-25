/**
 * board_config.h —— 全工程唯一硬件常量出口（由 b1-scaffold 从 A 阶段产物生成）
 * 芯片: STM32F103C8
 */
#ifndef BOARD_CONFIG_H
#define BOARD_CONFIG_H

/* ---- GPIO 引脚（来源: circuit_facts.json pins 段） ---- */
/* U1.2 PA0 -> LED */
#define PIN_LED_GPIO     GPIOA /* TODO: 按实际端口修正 */
#define PIN_LED_PIN      GPIO_PIN_0 /* TODO: 按实际引脚修正 */

/* ---- 串口参数（来源: pins 段 uart 角色，实例名从网络名提取） ---- */
/* U1.9 -> UART1_TX */
#define UART1_BAUDRATE   115200 /* TODO: 按实际波特率修正 */

/* ---- 时钟（来源: clock.section.json，频率为默认值） ---- */
/* U1.5 -> HSE_IN */
#define HSE_FREQ_HZ   8000000 /* TODO: 按实际晶振修正 */
/* U1.6 -> LSE_IN */
#define LSE_FREQ_HZ   32768 /* TODO: 按实际晶振修正 */

/* ---- 复位（来源: power.section.json） ---- */
/* U1.7 -> RESET */
#define NRST_ACTIVE_LOW   1

#endif /* BOARD_CONFIG_H */
