#include "stm32f1xx_hal.h"
#include "board_config.h"
#include "bsp_uart.h"

/* 引脚来源（A 阶段事实）:
/* U1.9 PA9 -> UART1_TX */
/* U1.10 PA10 -> UART1_RX */
 */

int uart_api_send(uint8_t id, const uint8_t *data, uint16_t len)
{
    /* TODO: 按 id 选择 UART/USART 实例，HAL_UART_Transmit 发送 */
    (void)id; (void)data; (void)len;
    return -1;
}

int uart_api_recv(uint8_t id, uint8_t *buf, uint16_t len, uint32_t timeout_ms)
{
    /* TODO: HAL_UART_Receive 或中断+环形缓冲接收 */
    (void)id; (void)buf; (void)len; (void)timeout_ms;
    return -1;
}
