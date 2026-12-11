#include <stdio.h>

struct Punto {
    int x;
    int y;
};

int max3(int a, int b, int c) {
    if (a >= b && a >= c) {
        return a;
    } else if (b >= c) {
        return b;
    }
    return c;
}

int suma_array(const int *p, int n) {
    int s = 0;
    for (int i = 0; i < n; i++) {
        s += p[i];
    }
    return s;
}

int suma_punto(const struct Punto *p) {
    return p->x + p->y;
}

int aplica(int (*op)(int, int), int a, int b) {
    return op(a, b);
}

static int suma(int a, int b) { return a + b; }

int main(void) {
    struct Punto p = {3, 4};
    int v[4] = {1, 2, 3, 4};
    printf("%d %d %d %d\n", max3(1, 5, 3), suma_array(v, 4), suma_punto(&p),
           aplica(suma, 2, 3));
    return 0;
}
