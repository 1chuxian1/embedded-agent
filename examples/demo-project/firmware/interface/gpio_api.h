/** 设备抽象层: GPIO 统一接口。本层只放头文件，禁止 include HAL 头。 */
#ifndef GPIO_API_H
#define GPIO_API_H

#include <stdint.h>

int gpio_api_init_output(uint32_t port, uint16_t pin, int initial_level);
int gpio_api_write(uint32_t port, uint16_t pin, int level);
int gpio_api_read(uint32_t port, uint16_t pin);

#endif /* GPIO_API_H */
