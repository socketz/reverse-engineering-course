#include <stdio.h>
#include <string.h>

__attribute__((noinline)) int suma_local(int a, int b) {
    int local = a + b;
    return local * 2;
}

__attribute__((noinline)) int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

__attribute__((noinline)) void vulnerable(const char *s) {
    char buf[16];
    strcpy(buf, s);
    printf("buf=%s\n", buf);
}

int main(int argc, char **argv) {
    printf("suma=%d fact=%d\n", suma_local(3, 4), factorial(5));
    vulnerable(argc > 1 ? argv[1] : "hola");
    return 0;
}
