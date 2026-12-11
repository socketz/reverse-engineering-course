#include <stdio.h>
#include <stdlib.h>

static long suma(long a, long b) { return a + b; }
static long resta(long a, long b) { return a - b; }

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "uso: %s <n>\n", argv[0]);
        return 1;
    }
    long n = atol(argv[1]);
    printf("%ld %ld\n", suma(n, 3), resta(n, 7));
    return 0;
}
