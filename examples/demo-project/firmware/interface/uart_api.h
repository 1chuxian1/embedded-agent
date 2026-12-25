/** 设备抽象层: 串口收发（实例从网络名提取，如 UART1/USART2）。
 *  实例（来源: board.yaml pins 段）: UART1
 *  本层只放头文件，禁止 include HAL 头。
 */
#ifndef UART_API_H
#define UART_API_H

#include <stdint.h>

/* id 取实例编号（1 对应 UART1/USART1，以此类推）。 */
int uart_api_send(uint8_t id, const uint8_t *data, uint16_t len);
int uart_api_recv(uint8_t id, uint8_t *buf, uint16_t len, uint32_t timeout_ms);

#endif /* UART_API_H */
