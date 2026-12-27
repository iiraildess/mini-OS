# mini-OS

Sistema operacional didático e simulado, com kernel em C e interface gráfica em Python/Tkinter.

O projeto tem duas partes:

- um **kernel simulado em C** com tabela de processos, escalonador round-robin, sistema de arquivos virtual e shell interativa;
- uma **interface gráfica** com terminal, área de trabalho, dock, tela de bloqueio e aplicativos básicos.

Repositório: https://github.com/iiraildess/mini-OS

## Recursos

### Kernel / terminal

- tabela de processos com estados `READY`, `RUNNING`, `BLOCKED` e `DONE`;
- escalonador round-robin;
- comandos de processo: `spawn`, `kill`, `block`, `wake`, `ps`;
- comandos do sistema: `schedule`, `tick`, `reboot`, `exit`;
- sistema de arquivos virtual com `ls`, `cd`, `pwd`, `cat`, `echo`, `touch`, `mkdir` e `rm`;
- terminal gráfico em Tkinter.

### Área de trabalho

- papel de parede com gradiente e temas;
- ícones de aplicativos na área de trabalho;
- dock inferior com indicador de aplicativos em execução;
- barra superior com menu “Atividades” e relógio/data;
- menu de contexto para trocar papel de parede;
- tela de bloqueio com senha, desbloqueio por teclado e bloqueio automático por inatividade.

### Aplicativos

- Calculadora com parser próprio;
- Calendário mensal;
- Relógio com data;
- Bloco de notas com abrir/salvar;
- Gerenciador de arquivos;
- Monitor do sistema com CPU, memória, disco, uptime, carga e processos;
- Terminal do mini-OS;
- Lançador de aplicativos.

## Requisitos

- `gcc`
- `make`
- Python 3 com Tkinter

No Ubuntu/Debian, se o Tkinter não estiver instalado:

```bash
sudo apt install python3-tk
```

## Como executar

Compile o kernel/simulador:

```bash
make
```

Execute a shell interativa no terminal:

```bash
make run
```

Abra o terminal gráfico do mini-OS:

```bash
make gui
```

Abra o lançador de aplicativos:

```bash
make apps
```

Abra a área de trabalho completa:

```bash
make desktop
```

Também é possível rodar os apps diretamente:

```bash
python3 apps/calculadora.py
python3 apps/calendario.py
python3 apps/relogio.py
python3 apps/bloco_de_notas.py
python3 apps/gerenciador.py
python3 apps/monitor.py
python3 apps/area_de_trabalho.py
python3 apps/iniciar.py
```

## Tela de bloqueio

- Atalho manual: `Ctrl+L`
- Menu: `Atividades > Bloquear` ou menu do desktop > `Bloquear`
- Senha de teste: `1234`
- Bloqueio automático após 180 segundos sem atividade

## Estrutura

```text
.
├── Makefile
├── mini_os_gui.py
├── src/
│   ├── main.c
│   ├── process.c / process.h
│   ├── scheduler.c / scheduler.h
│   ├── vfs.c / vfs.h
│   ├── shell.c / shell.h
│   └── cpu.S
└── apps/
    ├── area_de_trabalho.py
    ├── iniciar.py
    ├── calculadora.py
    ├── calendario.py
    ├── relogio.py
    ├── bloco_de_notas.py
    ├── gerenciador.py
    └── monitor.py
```

## Observações

Este é um projeto educacional. O “sistema operacional” é uma simulação: o kernel em C modela processos e escalonamento, enquanto a interface gráfica é implementada em Tkinter. Não é um kernel bootável para hardware real.
