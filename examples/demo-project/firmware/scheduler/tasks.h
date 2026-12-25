/** 应用调度层: 任务表。每个任务声明周期毫秒数与入口函数。 */
#ifndef TASKS_H
#define TASKS_H

#include <stdint.h>

/* 任务数上限：调度器的计数器数组按此容量分配，TASK_COUNT 不得超过它。 */
#define TASK_MAX 8

typedef struct {
    uint32_t period_ms;
    void (*run)(void);
} task_t;

extern const task_t TASK_TABLE[];
extern const uint32_t TASK_COUNT;

#endif /* TASKS_H */
