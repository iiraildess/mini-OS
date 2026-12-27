CC = gcc
CFLAGS = -std=c11 -Wall -Wextra -Wpedantic -O2
SRC = src/main.c src/process.c src/scheduler.c src/shell.c src/vfs.c src/cpu.S
BIN = mini_os

all: $(BIN)

$(BIN): $(SRC)
	$(CC) $(CFLAGS) -o $@ $^

run: $(BIN)
	./$(BIN)

gui: all
	python3 mini_os_gui.py

apps: all
	python3 apps/iniciar.py

desktop: all
	python3 apps/area_de_trabalho.py

clean:
	rm -f $(BIN)

.PHONY: all run gui apps desktop clean
