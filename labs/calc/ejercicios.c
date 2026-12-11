#include <stdio.h>
#include <string.h>

int es_par(int x) { return (x & 1) == 0; }

int valor_abs(int x) { return x < 0 ? -x : x; }

int cuenta_atras(int n) {
    int s = 0;
    while (n > 0) { s += n; n--; }
    return s;
}

int suma_digitos(int n) {
    int s = 0;
    while (n > 0) { s += n % 10; n /= 10; }
    return s;
}

int buscar(const int *v, int n, int clave) {
    for (int i = 0; i < n; i++) if (v[i] == clave) return i;
    return -1;
}

void intercambia(int *a, int *b) { int t = *a; *a = *b; *b = t; }

long factorial(int n) { return n <= 1 ? 1 : (long)n * factorial(n - 1); }

size_t longitud(const char *s) {
    size_t n = 0;
    while (s[n] != '\0') n++;
    return n;
}

int max_array(const int *v, int n) {
    int m = v[0];
    for (int i = 1; i < n; i++) if (v[i] > m) m = v[i];
    return m;
}

int main(void) {
    int a = 3, b = 9;
    int v[4] = {4, 8, 15, 16};
    intercambia(&a, &b);
    printf("%d %d %d %d %ld %zu %d %d\n", es_par(4), valor_abs(-7), cuenta_atras(4),
           suma_digitos(1234), factorial(5), longitud("hola"), buscar(v, 4, 15),
           max_array(v, 4));
    return 0;
}
