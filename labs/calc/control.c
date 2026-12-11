#include <stdio.h>

int max(int a, int b) {
    if (a > b) {
        return a;
    }
    return b;
}

int sumar_hasta(int n) {
    int s = 0;
    for (int i = 0; i < n; i++) {
        s += i;
    }
    return s;
}

int clasificar(int x) {
    switch (x) {
        case 0: return 10;
        case 1: return 20;
        case 2: return 30;
        case 3: return 40;
        default: return -1;
    }
}

/* volatile evita que el compilador pliegue las funciones a constantes. */
static volatile int semilla = 7;

static int h0(int x) { return semilla + x; }
static int h1(int x) { return semilla * 2 + x; }
static int h2(int x) { return semilla * 3 + x; }
static int h3(int x) { return semilla * 4 + x; }
static int h4(int x) { return semilla * 5 + x; }
static int h5(int x) { return semilla * 6 + x; }
static int h6(int x) { return semilla * 7 + x; }
static int h7(int x) { return semilla * 8 + x; }

int dispatcher(int x) {
    switch (x) {
        case 0: return h0(x);
        case 1: return h1(x);
        case 2: return h2(x);
        case 3: return h3(x);
        case 4: return h4(x);
        case 5: return h5(x);
        case 6: return h6(x);
        case 7: return h7(x);
        default: return -1;
    }
}

int main(void) {
    printf("%d %d %d %d\n", max(3, 7), sumar_hasta(5), clasificar(2), dispatcher(5));
    return 0;
}
