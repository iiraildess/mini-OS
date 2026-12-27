#include "process.h"

#include <stdio.h>
#include <string.h>

#define MAX_PROCESSES 32
#define NAME_LEN 31

static Process processes[MAX_PROCESSES];
static int process_count;
static int next_pid = 1;

static const char *state_name(ProcState state)
{
    switch (state) {
    case PROC_READY:   return "READY";
    case PROC_RUNNING: return "RUNNING";
    case PROC_BLOCKED: return "BLOCKED";
    case PROC_DONE:    return "DONE";
    }
    return "?";
}

static void copy_name(char *dst, const char *src)
{
    if (src == NULL || src[0] == '\0') {
        src = "proc";
    }

    strncpy(dst, src, NAME_LEN);
    dst[NAME_LEN] = '\0';
}

int proc_spawn(const char *name, int total_ticks, int mem_kb)
{
    if (process_count >= MAX_PROCESSES) {
        return -1;
    }
    if (total_ticks <= 0) {
        total_ticks = 1;
    }
    if (mem_kb <= 0) {
        mem_kb = 64;
    }

    Process *p = &processes[process_count++];
    p->pid = next_pid++;
    copy_name(p->name, name);
    p->state = PROC_READY;
    p->remaining_ticks = total_ticks;
    p->total_ticks = total_ticks;
    p->mem_kb = mem_kb;
    p->wake_in = 0;

    return p->pid;
}

int proc_find(int pid)
{
    for (int i = 0; i < process_count; i++) {
        if (processes[i].pid == pid) {
            return i;
        }
    }
    return -1;
}

int proc_count(void)
{
    return process_count;
}

Process *proc_at(int index)
{
    if (index < 0 || index >= process_count) {
        return NULL;
    }
    return &processes[index];
}

void proc_block(int pid, int ticks)
{
    int idx = proc_find(pid);
    if (idx < 0) {
        return;
    }

    Process *p = &processes[idx];
    if (p->state == PROC_DONE) {
        return;
    }

    p->state = PROC_BLOCKED;
    p->wake_in = ticks > 0 ? ticks : 1;
}

void proc_wake(int pid)
{
    int idx = proc_find(pid);
    if (idx < 0) {
        return;
    }

    Process *p = &processes[idx];
    if (p->state == PROC_BLOCKED) {
        p->state = PROC_READY;
        p->wake_in = 0;
    }
}

void proc_kill(int pid)
{
    int idx = proc_find(pid);
    if (idx < 0) {
        return;
    }

    processes[idx].state = PROC_DONE;
    processes[idx].remaining_ticks = 0;
}

void proc_print_all(void)
{
    if (process_count == 0) {
        puts("(nenhum processo)");
        return;
    }

    puts("PID  NAME      STATE     REM/TOT  MEM");
    for (int i = 0; i < process_count; i++) {
        const Process *p = &processes[i];
        printf("%-4d %-9s %-8s %3d/%-3d %4dkb\n",
               p->pid,
               p->name,
               state_name(p->state),
               p->remaining_ticks,
               p->total_ticks,
               p->mem_kb);
    }
}
