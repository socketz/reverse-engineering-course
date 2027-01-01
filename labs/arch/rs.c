#include <stdio.h>

static int suma(int a, int b)
{
    return a + b;
}

static int doble(int x)
{
    return x * 2;
}

int main(void)
{
    int a = 3, b = 4;
    printf("suma=%d doble=%d\n", suma(a, b), doble(suma(a, b)));
    return 0;
}
