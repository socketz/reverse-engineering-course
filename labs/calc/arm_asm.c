#include <stdio.h>

long suma_asm(long a, long b);

int main(void) {
    printf("asm=%ld\n", suma_asm(20, 22));
    return 0;
}
