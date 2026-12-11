CC = gcc
CFLAGS = -O0 -g -no-pie -fno-pie -Wall

all: calc probe calc_long insn control args frame

calc: calc.c
	$(CC) $(CFLAGS) calc.c -o calc

probe: probe.c suma.S
	$(CC) $(CFLAGS) probe.c suma.S -o probe

calc_long: calc_long.c
	$(CC) $(CFLAGS) calc_long.c -o calc_long

insn: insn.c
	$(CC) $(CFLAGS) insn.c -o insn

control: control.c
	$(CC) $(CFLAGS) control.c -o control

args: args.c
	$(CC) $(CFLAGS) args.c -o args

frame: frame.c
	$(CC) $(CFLAGS) frame.c -o frame

clean:
	rm -f calc probe calc_long insn control control_o2 args args_o2 frame
