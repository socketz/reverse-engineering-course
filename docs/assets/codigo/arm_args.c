#include <stdio.h>

__attribute__((noinline)) long sum6(long a, long b, long c, long d, long e, long f) {
    return a + b + c + d + e + f;
}

__attribute__((noinline)) long sum9(long a, long b, long c, long d, long e, long f, long g, long h, long i) {
    return a + b + c + d + e + f + g + h + i;
}

int main(void) {
    printf("sum6=%ld\n", sum6(1, 2, 3, 4, 5, 6));
    printf("sum9=%ld\n", sum9(1, 2, 3, 4, 5, 6, 7, 8, 9));
    return 0;
}
