CC = gcc
CFLAGS = -O0 -g -Wall

all: hello payload.bin payload_blob.h loader

hello: hello.S
	$(CC) -nostdlib -static -no-pie -o hello hello.S

payload.bin: hello
	objcopy -O binary --only-section=.text hello payload.bin

payload_blob.h: payload.bin
	xxd -i payload.bin | sed 's/^unsigned char/static const unsigned char/; s/^unsigned int/static const unsigned int/' > payload_blob.h

loader: loader.c payload_blob.h
	$(CC) $(CFLAGS) loader.c -o loader

clean:
	rm -f hello payload.bin payload_blob.h loader
