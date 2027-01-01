CC ?= gcc
CFLAGS ?= -O0 -g -no-pie -fno-pie -Wall

all: crackme crackme2

crackme: crackme.c
	$(CC) $(CFLAGS) crackme.c -o crackme

crackme2: crackme2.c
	$(CC) $(CFLAGS) crackme2.c -o crackme2

clean:
	rm -f crackme crackme2 crackme_patched
