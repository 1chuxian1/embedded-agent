#include "stm32f1xx_hal.h"
#include "board_config.h"
#include "bsp_gpio.h"

int bsp_gpio_init_output(uint32_t port, uint16_t pin, int initial_level)
{
    /* TODO: 使能端口时钟，配置为推挽输出并写入初始电平 */
    (void)port; (void)pin; (void)initial_level;
    return -1;
}

int bsp_gpio_write(uint32_t port, uint16_t pin, int level)
{
    /* TODO: 调用 HAL_GPIO_WritePin 写电平 */
    (void)port; (void)pin; (void)level;
    return -1;
}

int bsp_gpio_read(uint32_t port, uint16_t pin)
{
    /* TODO: 调用 HAL_GPIO_ReadPin 读电平 */
    (void)port; (void)pin;
    return -1;
}
