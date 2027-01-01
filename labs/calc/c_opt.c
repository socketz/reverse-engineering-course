#include <stdio.h>

int mul3(int x) { return x * 3; }
unsigned entre10(unsigned x) { return x / 10; }

static int doble(int x) { return x * 2; }

int encadena(int x) { return doble(doble(doble(x))) + 1; }

int suma(const int *a, int n) {
    int s = 0;
    for (int i = 0; i < n; i++) s += a[i];
    return s;
}

int main(void) {
    int v[4] = {1, 2, 3, 4};
    printf("%d %u %d %d\n", mul3(7), entre10(1234), encadena(5), suma(v, 4));
    return 0;
}
