#include <stdio.h>
#include <errno.h>
#include <string.h>
#include <sys/ptrace.h>

int main(void) {
    if (ptrace(PTRACE_TRACEME, 0, 0, 0) == -1)
        printf("trazado: errno=%d (%s)\n", errno, strerror(errno));
    else
        printf("libre: TRACEME concedido\n");
    return 0;
}
