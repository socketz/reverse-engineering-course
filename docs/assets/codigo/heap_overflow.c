#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *a = malloc(16);
    char *b = malloc(16);
    printf("a=%p b=%p\n", (void *)a, (void *)b);
    memset(a, 'A', 40);          /* escribe 24 bytes de mas */
    printf("b sigue en %p\n", (void *)b);
    free(a);
    free(b);
    return 0;
}
