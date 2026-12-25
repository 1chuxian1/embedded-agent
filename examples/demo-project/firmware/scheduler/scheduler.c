#include "scheduler.h"
#include "tasks.h"

static volatile uint32_t g_tick_ms = 0;
/* 计数器与任务表分离：任务表是 const，运行期计数据放本文件 */
static uint32_t g_counters[TASK_MAX];

void scheduler_tick(void)
{
    /* 由 1ms 时基中断调用，只做计数 */
    g_tick_ms++;
}

void scheduler_run(void)
{
    uint32_t last_tick = g_tick_ms;
    while (1) {
        uint32_t now = g_tick_ms;
        uint32_t elapsed = now - last_tick;
        if (elapsed == 0) {
            /* TODO: 低功耗挂起（WFI），按目标芯片特性实现 */
            continue;
        }
        last_tick = now;
        for (uint32_t i = 0; i < TASK_COUNT && i < TASK_MAX; i++) {
            g_counters[i] += elapsed;
            if (g_counters[i] >= TASK_TABLE[i].period_ms) {
                g_counters[i] = 0;
                TASK_TABLE[i].run();
            }
        }
    }
}
