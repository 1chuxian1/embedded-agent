#include "tasks.h"
#include "app_example.h"

/* 任务表: 周期与入口集中一处。新增任务在此追加，并更新 ARCHITECTURE.md。 */
#define TASK_EXAMPLE_PERIOD_MS 100
const task_t TASK_TABLE[] = {
    { TASK_EXAMPLE_PERIOD_MS, app_example_task },
};
const uint32_t TASK_COUNT = sizeof(TASK_TABLE) / sizeof(TASK_TABLE[0]);
