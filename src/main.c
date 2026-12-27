#include "process.h"
#include "scheduler.h"
#include "shell.h"
#include "vfs.h"

#include <stdio.h>

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("========================================");
    puts(" mini-OS didatico");
    puts(" kernel + scheduler + vfs + shell");
    puts("========================================");

    vfs_init();
    sched_init();

    proc_spawn("init", 40, 128);
    proc_spawn("kworker", 80, 256);
    proc_spawn("netd", 30, 512);
    proc_spawn("cron", 60, 64);

    puts("[kernel] 4 processos de sistema criados");
    shell_run();

    puts("[kernel] desligando...");
    return 0;
}
