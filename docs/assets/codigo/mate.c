struct Punto { int x; int y; };

int suma(int a, int b) { return a + b; }
long suma_long(long a, long b) { return a + b; }
const char *saludo(void) { return "hola desde C"; }

void llenar(int *arr, int n) {
    for (int i = 0; i < n; i++) arr[i] = i * 10;
}

struct Punto hacer_punto(int x, int y) {
    struct Punto p = {x, y};
    return p;
}
