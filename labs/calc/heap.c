#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>

int main(void) {
    char *a = malloc(16);
    char *b = malloc(16);
    printf("a=%p usable=%zu\n", (void *)a, malloc_usable_size(a));
    printf("b=%p usable=%zu\n", (void *)b, malloc_usable_size(b));
    printf("distancia=%ld\n", (long)(b - a));

    free(a);
    char *c = malloc(16);
    printf("tras free/malloc: c=%p (reutiliza a: %s)\n", (void *)c, c == a ? "si" : "no");
    free(b);
    free(c);
    return 0;
}
