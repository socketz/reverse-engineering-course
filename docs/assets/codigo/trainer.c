#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <sys/wait.h>
#include <unistd.h>

static int leer_linea(int fd, char *buf, size_t n) {
    size_t i = 0;
    while (i + 1 < n) {
        char c;
        if (read(fd, &c, 1) != 1) return -1;
        if (c == '\n') break;
        buf[i++] = c;
    }
    buf[i] = 0;
    return (int)i;
}

int main(void) {
    int p_hijo[2], p_padre[2];
    pipe(p_hijo); pipe(p_padre);
    pid_t pid = fork();
    if (pid == 0) {
        dup2(p_hijo[0], 0); dup2(p_padre[1], 1);
        close(p_hijo[0]); close(p_hijo[1]); close(p_padre[0]); close(p_padre[1]);
        execl("./objetivo", "objetivo", NULL);
        _exit(127);
    }
    close(p_hijo[0]); close(p_padre[1]);
    char linea[256];
    leer_linea(p_padre[0], linea, sizeof linea);
    printf("hijo: %s\n", linea);
    leer_linea(p_padre[0], linea, sizeof linea);
    printf("estado inicial: %s\n", linea);

    char ruta[64];
    snprintf(ruta, sizeof ruta, "/proc/%d/maps", pid);
    FILE *m = fopen(ruta, "r");
    if (!m) { perror("maps"); return 1; }
    unsigned long inicio = 0, fin = 0;
    while (fgets(linea, sizeof linea, m)) {
        if (strstr(linea, "objetivo") && strstr(linea, "rw-p")) {
            sscanf(linea, "%lx-%lx", &inicio, &fin);
            break;
        }
    }
    fclose(m);
    printf("region=0x%lx-0x%lx\n", inicio, fin);

    snprintf(ruta, sizeof ruta, "/proc/%d/mem", pid);
    int fd = open(ruta, O_RDWR);
    if (fd < 0) { perror("mem"); return 1; }
    unsigned char buf[4096];
    int hallados = 0;
    unsigned long hallado = 0;
    for (unsigned long a = inicio; a < fin; a += sizeof buf) {
        size_t n = fin - a < sizeof buf ? fin - a : sizeof buf;
        if (pread(fd, buf, n, a) != (ssize_t)n) break;
        for (size_t i = 0; i + 4 <= n; i += 4) {
            int v;
            memcpy(&v, buf + i, 4);
            if (v == 100) {
                printf("encontrado 100 en 0x%lx\n", a + i);
                hallado = a + i;
                hallados++;
            }
        }
    }
    printf("hallados=%d\n", hallados);
    if (hallados == 1) {
        int nuevo = 999;
        if (pwrite(fd, &nuevo, 4, hallado) != 4) { perror("pwrite"); return 1; }
        printf("escrito 999 en 0x%lx\n", hallado);
    }
    close(fd);
    leer_linea(p_padre[0], linea, sizeof linea);
    printf("estado tras parche: %s\n", linea);
    kill(pid, 9);
    waitpid(pid, NULL, 0);
    return 0;
}
