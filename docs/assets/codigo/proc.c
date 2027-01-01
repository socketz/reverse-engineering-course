#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <string.h>

static void mostrar_status(const char *quien) {
    FILE *f = fopen("/proc/self/status", "r");
    char linea[256];
    printf("--- %s (pid=%d ppid=%d)\n", quien, getpid(), getppid());
    while (f && fgets(linea, sizeof linea, f)) {
        if (!strncmp(linea, "Name:", 5) || !strncmp(linea, "Pid:", 4) ||
            !strncmp(linea, "PPid:", 5) || !strncmp(linea, "State:", 6) ||
            !strncmp(linea, "Threads:", 8))
            fputs(linea, stdout);
    }
    if (f) fclose(f);
}

int main(void) {
    printf("padre antes: pid=%d\n", getpid());
    fflush(stdout);
    pid_t hijo = fork();
    if (hijo == 0) {
        mostrar_status("hijo");
        fflush(stdout);
        _exit(0);
    }
    int estado = 0;
    waitpid(hijo, &estado, 0);
    printf("el hijo %d termino con estado %d\n", hijo, WEXITSTATUS(estado));
    mostrar_status("padre");
    return 0;
}
