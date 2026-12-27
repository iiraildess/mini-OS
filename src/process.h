#ifndef PROCESS_H
#define PROCESS_H

typedef enum {
    PROC_READY,
    PROC_RUNNING,
    PROC_BLOCKED,
    PROC_DONE
} ProcState;

typedef struct {
    int pid;
    char name[32];
    ProcState state;
    int remaining_ticks;
    int total_ticks;
    int mem_kb;
    int wake_in;
} Process;

int proc_spawn(const char *name, int total_ticks, int mem_kb);
int proc_find(int pid);
int proc_count(void);
Process *proc_at(int index);
void proc_block(int pid, int ticks);
void proc_wake(int pid);
void proc_kill(int pid);
void proc_print_all(void);

#endif
