#include <stdio.h>
#include <stdint.h>

__attribute__((noinline)) int es_mayor(int a, int b) { return a > b; }
__attribute__((noinline)) int maximo(int a, int b) { return a > b ? a : b; }
__attribute__((noinline)) int absoluto(int a) { return a < 0 ? -a : a; }

__attribute__((noinline)) int positivo(int a, int b) { return (a - b) > 0; }
__attribute__((noinline)) int resta(int a, int b) { return a - b; }

__attribute__((noinline)) uint64_t nzcv_de(int a, int b) {
    uint64_t f;
    __asm__ volatile("cmp %w1, %w2\n\tmrs %0, nzcv" : "=r"(f) : "r"(a), "r"(b) : "cc");
    return f;
}

int main(void) {
    printf("es_mayor(5,3)=%d maximo(5,3)=%d absoluto(-7)=%d\n", es_mayor(5, 3), maximo(5, 3), absoluto(-7));
    printf("nzcv(5,3)=0x%llx nzcv(3,5)=0x%llx nzcv(5,5)=0x%llx\n",
           (unsigned long long)nzcv_de(5, 3), (unsigned long long)nzcv_de(3, 5), (unsigned long long)nzcv_de(5, 5));
    return 0;
}
