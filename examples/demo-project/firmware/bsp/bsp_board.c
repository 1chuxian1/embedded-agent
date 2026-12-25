#include "stm32f1xx_hal.h"
#include "board_config.h"
#include "bsp_board.h"

static board_tick_cb g_tick_callback = 0;

void bsp_board_set_tick_callback(board_tick_cb cb)
{
    g_tick_callback = cb;
}

void SysTick_Handler(void)
{
    /* 1ms 时基中断：只递增 HAL tick 并通知调度层，不做业务处理 */
    HAL_IncTick();
    if (g_tick_callback) {
        g_tick_callback();
    }
}

void bsp_board_init(void)
{
    /* TODO: HAL_Init、SystemClock_Config（参数来自 board_config.h 的时钟宏） */
}
