#define _GNU_SOURCE
#include <unistd.h>
#include <stdio.h>
#include <dlfcn.h>

ssize_t write(int fd, const void *buf, size_t n) {
    static ssize_t (*real)(int, const void *, size_t) = NULL;
    if (!real) real = dlsym(RTLD_NEXT, "write");
    char aviso[96];
    int k = snprintf(aviso, sizeof aviso, "[hook] write(fd=%d, %zu bytes)\n", fd, n);
    real(2, aviso, (size_t)k);
    return real(fd, buf, n);
}
