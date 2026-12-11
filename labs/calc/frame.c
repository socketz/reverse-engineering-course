#include <stdio.h>

long con_locales(long a, long b, long c, long d,
                 long e, long f, long g, long h) {
    long x = a + b;
    long y = c + d;
    long z = e + f;
    long w = g + h;
    return x + y + z + w;
}

int main(void) {
    printf("%ld\n", con_locales(1, 2, 3, 4, 5, 6, 7, 8));
    return 0;
}
