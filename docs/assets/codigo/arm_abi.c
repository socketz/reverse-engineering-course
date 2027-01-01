#include <stdio.h>

struct par { long a; long b; };
struct grande { long a; long b; long c; };
struct tres { int a; int b; int c; };

__attribute__((noinline)) struct par devolver_par(long a, long b) {
    struct par p = {a, b};
    return p;
}

__attribute__((noinline)) struct grande devolver_grande(long a, long b, long c) {
    struct grande g = {a, b, c};
    return g;
}

__attribute__((noinline)) long ext_u(unsigned char c) { return c; }
__attribute__((noinline)) long ext_s(signed char c) { return c; }

__attribute__((noinline)) struct tres devolver_tres(int a, int b, int c) {
    struct tres t = {a, b, c};
    return t;
}

__attribute__((noinline)) long sumar_grande(struct grande g) {
    return g.a + g.b + g.c;
}

int main(void) {
    struct par p = devolver_par(1, 2);
    struct grande g = devolver_grande(10, 20, 30);
    struct tres t = devolver_tres(7, 8, 9);
    printf("par=%ld,%ld grande=%ld,%ld,%ld sum=%ld ext=%ld,%ld tres=%d,%d,%d\n", p.a, p.b, g.a, g.b, g.c, sumar_grande(g), ext_u(200), ext_s(-56), t.a, t.b, t.c);
    return 0;
}
