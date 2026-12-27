#include "scheduler.h"
#include "process.h"

#include <stdio.h>

extern void cpu_relax(void);

static int current_idx = -1;
static unsigned long tick_count;

void sched_init(void)
{
    current_idx = -1;
    tick_count = 0;
}

static void update_blocked(void)
{
    for (int i = 0; i < proc_count(); i++) {
        Process *p = proc_at(i);
        if (p != NULL && p->state == PROC_BLOCKED) {
            if (--p->wake_in <= 0) {
                p->wake_in = 0;
                p->state = PROC_READY;
            }
        }
    }
}

static int pick_next_ready(void)
{
    int n = proc_count();
    if (n == 0) {
        return -1;
    }

    for (int i = 1; i <= n; i++) {
        int idx = (current_idx + i) % n;
        if (proc_at(idx)->state == PROC_READY) {
            return idx;
        }
    }
    return -1;
}

void sched_tick(void)
{
    tick_count++;

    if (current_idx >= 0) {
        Process *cur = proc_at(current_idx);
        if (cur != NULL && cur->state == PROC_RUNNING) {
            cur->state = PROC_READY;
        }
    }

    update_blocked();

    int idx = pick_next_ready();
    if (idx < 0) {
        printf("[sched] tick %lu: idle\n", tick_count);
        cpu_relax();
        return;
    }

    Process *p = proc_at(idx);
    current_idx = idx;
    p->state = PROC_RUNNING;
    cpu_relax();
    p->remaining_ticks--;

    if (p->remaining_ticks <= 0) {
        p->remaining_ticks = 0;
        p->state = PROC_DONE;
        printf("[sched] tick %lu: pid=%d %-9s finalizou\n",
               tick_count, p->pid, p->name);
    } else {
        printf("[sched] tick %lu: pid=%d %-9s restam=%d mem=%dkb\n",
               tick_count, p->pid, p->name, p->remaining_ticks, p->mem_kb);
    }
}

void sched_run(int ticks)
{
    if (ticks <= 0) {
        ticks = 1;
    }

    for (int i = 0; i < ticks; i++) {
        sched_tick();
    }
}
