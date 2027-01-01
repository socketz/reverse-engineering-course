#include <stdio.h>

struct punto { int x; int y; long z; };
int global = 7;

__attribute__((noinline)) long sumar_array(const int *a, int n) {
    long s = 0;
    for (int i = 0; i < n; i++) s += a[i];
    return s;
}

__attribute__((noinline)) long leer_punto(const struct punto *p) {
    return p->x + p->y + p->z;
}

__attribute__((noinline)) void mover_punto(struct punto *p, int dx) {
    p->x += dx;
}

__attribute__((noinline)) int leer_indice(const int *a, int i) { return a[i]; }
__attribute__((noinline)) int leer_global(void) { return global; }

int main(void) {
    int a[4] = {10, 20, 30, 40};
    struct punto p = {1, 2, 3};
    printf("suma=%ld punto=%ld global=%d\n", sumar_array(a, 4), leer_punto(&p), leer_global());
    mover_punto(&p, 5);
    printf("x=%d idx=%d\n", p.x, leer_indice(a, 2));
    return 0;
}
