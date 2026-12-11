#include <stdio.h>

long sum6(long a, long b, long c, long d, long e, long f) {
    return a + b + c + d + e + f;
}

long sum8(long a, long b, long c, long d, long e, long f, long g, long h) {
    return a + b + c + d + e + f + g + h;
}

/* Función hoja: no llama a nadie y usa la red zone. */
long doble(long x) {
    volatile long t = x * 2;
    return t;
}

/* Muchas variables locales: obliga a usar registros preservados. */
long pesada(long x) {
    long a = x + 1, b = x + 2, c = x + 3, d = x + 4;
    long e = a * b, f = c * d, g = a + c, h = b + d;
    long i = e + f, j = g + h;
    return i + j + a + b + c + d + e + f + g + h;
}

int main(void) {
    printf("%ld %ld %ld %ld\n", sum6(1, 2, 3, 4, 5, 6), sum8(1, 2, 3, 4, 5, 6, 7, 8),
           doble(21), pesada(10));
    return 0;
}
