#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/wait.h>

static void mem(const char *etiqueta) {
    FILE *f = fopen("/proc/self/status", "r");
    char l[256], vsz[64] = "", rss[64] = "";
    while (f && fgets(l, sizeof l, f)) {
        char *nl = strchr(l, '\n');
        if (nl) *nl = 0;
        if (!strncmp(l, "VmSize:", 7)) strcpy(vsz, l + 7);
        if (!strncmp(l, "VmRSS:", 6)) strcpy(rss, l + 6);
    }
    if (f) fclose(f);
    printf("%-24s VmSize:%-12s VmRSS:%s\n", etiqueta, vsz, rss);
}

int main(void) {
    size_t n = 256UL * 1024 * 1024;
    mem("antes");
    char *p = mmap(NULL, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    mem("tras mmap 256MB");
    for (size_t i = 0; i < n; i += 4096) p[i] = 1;
    mem("tras tocar 1 byte/pag");

    fflush(stdout);
    pid_t h = fork();
    if (h == 0) {
        for (size_t i = 0; i < n; i += 4096) p[i] = 2;
        mem("hijo tras escribir");
        fflush(stdout);
        _exit(0);
    }
    waitpid(h, NULL, 0);
    mem("padre tras escribir hijo");
    munmap(p, n);
    return 0;
}
