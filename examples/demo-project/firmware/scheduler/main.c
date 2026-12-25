#include "bsp_board.h"
#include "scheduler.h"

/* 装配根：唯一的系统组装点，调用板级初始化并注册时基回调。 */
int main(void)
{
    bsp_board_init();
    bsp_board_set_tick_callback(scheduler_tick);
    scheduler_run();
    return 0;
}
