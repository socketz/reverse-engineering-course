#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    pid_t p = fork();
    if (p == 0) _exit(0);
    sleep(1);
    char ruta[64], linea[128];
    snprintf(ruta, sizeof ruta, "/proc/%d/status", p);
    FILE *f = fopen(ruta, "r");
    while (f && fgets(linea, sizeof linea, f))
        if (!strncmp(linea, "State:", 6) || !strncmp(linea, "Name:", 5)) fputs(linea, stdout);
    if (f) fclose(f);
    printf("padre: hijo %d sigue sin recolectar\n", p);
    waitpid(p, NULL, 0);
    return 0;
}
