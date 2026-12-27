#include "shell.h"

#include "process.h"
#include "scheduler.h"
#include "vfs.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define LINE_MAX 1024
#define ARGS_MAX 16
#define CWD_MAX 1024

static char cwd[CWD_MAX] = "/home/user";

static char *trim(char *s)
{
    while (isspace((unsigned char)*s)) {
        s++;
    }

    char *end = s + strlen(s);
    while (end > s && isspace((unsigned char)end[-1])) {
        *--end = '\0';
    }
    return s;
}

static int parse_int(const char *s, int *out)
{
    if (s == NULL || *s == '\0') {
        return -1;
    }

    char *end = NULL;
    long value = strtol(s, &end, 10);
    if (end == s || *end != '\0') {
        return -1;
    }

    *out = (int)value;
    return 0;
}

static int split_args(char *text, char **argv, int max_args)
{
    int argc = 0;
    char *tok = strtok(text, " \t");
    while (tok != NULL && argc < max_args) {
        argv[argc++] = tok;
        tok = strtok(NULL, " \t");
    }
    return argc;
}

static void print_help(void)
{
    puts("comandos:");
    puts("  help                    mostra esta ajuda");
    puts("  ps                      lista processos");
    puts("  spawn <nome> [ticks] [mem]  cria processo");
    puts("  kill <pid>              encerra processo");
    puts("  block <pid> [ticks]     bloqueia processo");
    puts("  wake <pid>              acorda processo");
    puts("  tick                    executa 1 tick do escalonador");
    puts("  schedule <ticks>        executa N ticks");
    puts("  ls [path]               lista diretorio");
    puts("  cd <path>               muda diretorio");
    puts("  pwd                     mostra diretorio atual");
    puts("  cat <arquivo>           mostra arquivo");
    puts("  echo <texto> [> arq]    imprime ou grava arquivo");
    puts("  touch <arquivo>         cria arquivo vazio");
    puts("  mkdir <path>            cria diretorio");
    puts("  rm <path>               remove arquivo/diretorio");
    puts("  clear                   limpa tela");
    puts("  reboot                  reinicia o kernel (simulado)");
    puts("  exit                    desliga o sistema");
}

static void cmd_echo(char *rest)
{
    if (rest == NULL || *rest == '\0') {
        putchar('\n');
        return;
    }

    char *gt = strchr(rest, '>');
    if (gt == NULL) {
        puts(rest);
        return;
    }

    *gt = '\0';
    char *left = trim(rest);
    char *right = trim(gt + 1);
    if (*right == '\0') {
        puts("uso: echo <texto> > <arquivo>");
        return;
    }

    char args_copy[LINE_MAX];
    snprintf(args_copy, sizeof(args_copy), "%s", right);
    char *argv[ARGS_MAX];
    int argc = split_args(args_copy, argv, ARGS_MAX);
    if (argc == 0) {
        puts("uso: echo <texto> > <arquivo>");
        return;
    }

    char text[LINE_MAX];
    snprintf(text, sizeof(text), "%s", left);
    size_t len = strlen(text);
    if (len == 0 || text[len - 1] != '\n') {
        if (len + 1 < sizeof(text)) {
            text[len] = '\n';
            text[len + 1] = '\0';
        }
    }

    if (vfs_write(cwd, argv[0], text) == 0) {
        printf("gravado em %s\n", argv[0]);
    } else {
        puts("erro ao gravar arquivo");
    }
}

static int execute_line(char *line)
{
    char *p = trim(line);
    if (*p == '\0') {
        return 1;
    }

    char cmd[64];
    int i = 0;
    while (p[i] != '\0' && !isspace((unsigned char)p[i]) && i < (int)sizeof(cmd) - 1) {
        cmd[i] = p[i];
        i++;
    }
    cmd[i] = '\0';
    char *rest = trim(p + i);

    if (strcmp(cmd, "exit") == 0 || strcmp(cmd, "quit") == 0 ||
        strcmp(cmd, "logout") == 0 || strcmp(cmd, "shutdown") == 0) {
        return 0;
    }

    if (strcmp(cmd, "help") == 0 || strcmp(cmd, "?") == 0) {
        print_help();
        return 1;
    }

    if (strcmp(cmd, "clear") == 0) {
        puts("\033[2J\033[H");
        return 1;
    }

    if (strcmp(cmd, "pwd") == 0) {
        printf("%s\n", cwd);
        return 1;
    }

    if (strcmp(cmd, "cd") == 0) {
        const char *target = *rest != '\0' ? rest : "/home/user";
        int is_dir = vfs_is_dir(cwd, target);
        if (is_dir == 1) {
            char resolved[CWD_MAX];
            if (vfs_canonical(cwd, target, resolved, sizeof(resolved)) == 0) {
                snprintf(cwd, sizeof(cwd), "%s", resolved);
            }
        } else if (is_dir == 0) {
            puts("erro: nao e um diretorio");
        } else {
            puts("erro: diretorio nao encontrado");
        }
        return 1;
    }

    if (strcmp(cmd, "ls") == 0) {
        vfs_list(cwd, *rest != '\0' ? rest : ".");
        return 1;
    }

    if (strcmp(cmd, "cat") == 0) {
        char args_copy[LINE_MAX];
        snprintf(args_copy, sizeof(args_copy), "%s", rest);
        char *argv[ARGS_MAX];
        int argc = split_args(args_copy, argv, ARGS_MAX);
        if (argc == 0) {
            puts("uso: cat <arquivo>");
            return 1;
        }

        char *data = vfs_read(cwd, argv[0]);
        if (data == NULL) {
            puts("erro: arquivo nao encontrado");
        } else {
            fputs(data, stdout);
            free(data);
        }
        return 1;
    }

    if (strcmp(cmd, "echo") == 0) {
        cmd_echo(rest);
        return 1;
    }

    if (strcmp(cmd, "touch") == 0 || strcmp(cmd, "mkdir") == 0 || strcmp(cmd, "rm") == 0) {
        int is_mkdir = strcmp(cmd, "mkdir") == 0;
        int is_rm = strcmp(cmd, "rm") == 0;
        char args_copy[LINE_MAX];
        snprintf(args_copy, sizeof(args_copy), "%s", rest);
        char *argv[ARGS_MAX];
        int argc = split_args(args_copy, argv, ARGS_MAX);
        if (argc == 0) {
            printf("uso: %s <path>\n", cmd);
            return 1;
        }

        int rc;
        if (is_mkdir) {
            rc = vfs_mkdir(cwd, argv[0]);
        } else if (is_rm) {
            rc = vfs_remove(cwd, argv[0]);
        } else {
            rc = vfs_touch(cwd, argv[0]);
        }

        if (rc != 0) {
            printf("erro ao executar %s\n", cmd);
        }
        return 1;
    }

    if (strcmp(cmd, "ps") == 0) {
        proc_print_all();
        return 1;
    }

    if (strcmp(cmd, "spawn") == 0) {
        char args_copy[LINE_MAX];
        snprintf(args_copy, sizeof(args_copy), "%s", rest);
        char *argv[ARGS_MAX];
        int argc = split_args(args_copy, argv, ARGS_MAX);
        if (argc == 0) {
            puts("uso: spawn <nome> [ticks] [mem]");
            return 1;
        }

        int ticks = 20;
        int mem = 128;
        if (argc > 1) {
            parse_int(argv[1], &ticks);
        }
        if (argc > 2) {
            parse_int(argv[2], &mem);
        }

        int pid = proc_spawn(argv[0], ticks, mem);
        if (pid < 0) {
            puts("erro: tabela de processos cheia");
        } else {
            printf("processo criado: pid=%d\n", pid);
        }
        return 1;
    }

    if (strcmp(cmd, "kill") == 0 || strcmp(cmd, "block") == 0 || strcmp(cmd, "wake") == 0) {
        char args_copy[LINE_MAX];
        snprintf(args_copy, sizeof(args_copy), "%s", rest);
        char *argv[ARGS_MAX];
        int argc = split_args(args_copy, argv, ARGS_MAX);
        if (argc == 0) {
            printf("uso: %s <pid> [ticks]\n", cmd);
            return 1;
        }

        int pid = 0;
        if (parse_int(argv[0], &pid) != 0 || proc_find(pid) < 0) {
            puts("erro: pid invalido");
            return 1;
        }

        if (strcmp(cmd, "kill") == 0) {
            proc_kill(pid);
            printf("pid %d encerrado\n", pid);
        } else if (strcmp(cmd, "wake") == 0) {
            proc_wake(pid);
            printf("pid %d acordado\n", pid);
        } else {
            int ticks = 5;
            if (argc > 1) {
                parse_int(argv[1], &ticks);
            }
            proc_block(pid, ticks);
            printf("pid %d bloqueado\n", pid);
        }
        return 1;
    }

    if (strcmp(cmd, "tick") == 0) {
        sched_tick();
        return 1;
    }

    if (strcmp(cmd, "schedule") == 0 || strcmp(cmd, "run") == 0) {
        char args_copy[LINE_MAX];
        snprintf(args_copy, sizeof(args_copy), "%s", rest);
        char *argv[ARGS_MAX];
        int argc = split_args(args_copy, argv, ARGS_MAX);
        int ticks = 1;
        if (argc > 0) {
            parse_int(argv[0], &ticks);
        }
        sched_run(ticks);
        return 1;
    }

    if (strcmp(cmd, "reboot") == 0) {
        puts("reiniciando kernel...");
        puts("[kernel] memoria ok, vfs ok, escalonador ok");
        return 1;
    }

    printf("comando desconhecido: %s (digite 'help')\n", cmd);
    return 1;
}

void shell_run(void)
{
    char line[LINE_MAX];

    puts("[kernel] shell interativa iniciada");
    while (1) {
        printf("%s$ ", cwd);
        if (fgets(line, sizeof(line), stdin) == NULL) {
            putchar('\n');
            break;
        }
        if (!execute_line(line)) {
            break;
        }
    }
}
