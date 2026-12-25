/** 硬件驱动层: 板级初始化（时钟、HAL、基础外设时钟使能）与 1ms 时基。 */
#ifndef BSP_BOARD_H
#define BSP_BOARD_H

typedef void (*board_tick_cb)(void);

void bsp_board_init(void);
void bsp_board_set_tick_callback(board_tick_cb cb);

#endif /* BSP_BOARD_H */
