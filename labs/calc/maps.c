#include <stdio.h>
#include <stdlib.h>

int global_inicializada = 42;
int global_sin_inicializar;
static int estatica = 7;

int main(void) {
    int local = 1;
    int *heap = malloc(64);
    printf("main      %p\n", (void *)main);
    printf("global    %p\n", (void *)&global_inicializada);
    printf("bss       %p\n", (void *)&global_sin_inicializar);
    printf("estatica  %p\n", (void *)&estatica);
    printf("heap      %p\n", (void *)heap);
    printf("pila      %p\n", (void *)&local);
    fflush(stdout);

    FILE *f = fopen("/proc/self/maps", "r");
    char linea[512];
    while (fgets(linea, sizeof linea, f)) fputs(linea, stdout);
    fclose(f);
    free(heap);
    return 0;
}
