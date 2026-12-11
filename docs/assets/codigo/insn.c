#include <stdio.h>

int g_int = 0x11223344;
long g_long = 0x1122334455667788L;
char g_char = -1;
unsigned char g_uchar = 0xff;
int arr[8] = {10, 20, 30, 40, 50, 60, 70, 80};

int ensanchar_con_signo(char c) { return c; }
unsigned ensanchar_sin_signo(unsigned char c) { return c; }
int por_indice(int i) { return arr[i]; }
int por_puntero(int *p, int i) { return p[i]; }
long direccion_de(void) { return (long)&g_int; }

int main(void) {
    printf("%d %u %d %d %ld\n",
           ensanchar_con_signo(g_char), ensanchar_sin_signo(g_uchar),
           por_indice(3), por_puntero(arr, 5), direccion_de());
    return 0;
}
