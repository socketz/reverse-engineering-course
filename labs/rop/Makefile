CC ?= gcc
CFLAGS ?= -O0 -g -no-pie -fno-pie -fno-stack-protector -Wall

all: ret2win

ret2win: ret2win.c
	$(CC) $(CFLAGS) ret2win.c -o ret2win

clean:
	rm -f ret2win payload
