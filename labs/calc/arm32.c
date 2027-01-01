#include <stdio.h>

__attribute__((noinline)) int suma(int a, int b) { return a + b; }
__attribute__((noinline)) int maximo(int a, int b) { return a > b ? a : b; }
__attribute__((noinline)) int lee(const int *a, int i) { return a[i]; }
__attribute__((noinline)) int factorial(int n) { return n <= 1 ? 1 : n * factorial(n - 1); }

int main(void) {
    int a[3] = {5, 6, 7};
    printf("suma=%d max=%d lee=%d fact=%d\n", suma(2, 3), maximo(2, 3), lee(a, 2), factorial(5));
    return 0;
}
