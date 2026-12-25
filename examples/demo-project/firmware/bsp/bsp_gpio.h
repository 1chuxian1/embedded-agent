/** 硬件驱动层: GPIO 基础读写。只做硬件控制，不含业务逻辑。 */
#ifndef BSP_GPIO_H
#define BSP_GPIO_H

#include <stdint.h>

int bsp_gpio_init_output(uint32_t port, uint16_t pin, int initial_level);
int bsp_gpio_write(uint32_t port, uint16_t pin, int level);
int bsp_gpio_read(uint32_t port, uint16_t pin);

#endif /* BSP_GPIO_H */
