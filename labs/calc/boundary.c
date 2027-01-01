#include <stdio.h>
#include <errno.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/ioctl.h>
#include <sys/io.h>

static void informe(const char *que, long r) {
    printf("%-28s -> %ld (%s)\n", que, r, r < 0 ? strerror(errno) : "ok");
}

int main(void) {
    informe("iopl(3)", iopl(3));
    struct winsize ws;
    informe("ioctl(1, TIOCGWINSZ)", ioctl(1, TIOCGWINSZ, &ws));
    informe("open(/dev/mem, O_RDONLY)", open("/dev/mem", O_RDONLY));
    informe("open(/proc/kcore, O_RDONLY)", open("/proc/kcore", O_RDONLY));
    return 0;
}
