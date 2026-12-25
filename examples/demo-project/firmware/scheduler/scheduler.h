/** 应用调度层: 超循环+时间片调度器。 */
#ifndef SCHEDULER_H
#define SCHEDULER_H

#include <stdint.h>

void scheduler_tick(void);
void scheduler_run(void);

#endif /* SCHEDULER_H */
