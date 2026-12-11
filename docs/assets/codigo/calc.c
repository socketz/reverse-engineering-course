#include <stdio.h>
#include <stdlib.h>

static int suma(int a, int b) { return a + b; }
static long resta(long a, long b) { return a - b; }

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "uso: %s <n>\n", argv[0]);
        return 1;
    }
    int n = atoi(argv[1]);
    printf("%d %ld\n", suma(n, 3), resta(n, 7));
    return 0;
}
