#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>

extern char **environ;

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "uso: %s <binario>\n", argv[0]); return 1; }
    int src = open(argv[1], O_RDONLY);
    if (src < 0) { perror("open"); return 1; }
    int fd = syscall(SYS_memfd_create, "oculto", 0);
    if (fd < 0) { perror("memfd_create"); return 1; }
    char buf[4096];
    ssize_t n;
    while ((n = read(src, buf, sizeof buf)) > 0) {
        if (write(fd, buf, n) != n) { perror("write"); return 1; }
    }
    close(src);
    lseek(fd, 0, SEEK_SET);
    char *args[] = { argv[1], NULL };
    fexecve(fd, args, environ);
    perror("fexecve");
    return 1;
}
