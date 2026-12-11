#include <stdio.h>

long suma_asm(long a, long b);
long suma_asm32(long a, long b);

int main(void) {
    unsigned long v, f;

    /* Escribir 32 bits: la mitad alta se pone a cero. */
    __asm__ volatile("movl $0xffffffff, %%eax\n\tmovq %%rax, %0"
                     : "=r"(v) : : "rax");
    printf("tras movl $0xffffffff,%%eax -> rax = 0x%016lx\n", v);

    /* Escribir 64 bits: se conserva el valor completo. */
    __asm__ volatile("movq $-1, %%rax\n\tmovq %%rax, %0" : "=r"(v) : : "rax");
    printf("tras movq $-1,%%rax           -> rax = 0x%016lx\n", v);

    /* cmp con operandos iguales: ZF=1. */
    __asm__ volatile("movl $5, %%eax\n\tcmpl $5, %%eax\n\tpushfq\n\tpopq %0"
                     : "=r"(f) : : "rax", "cc");
    printf("cmp 5,5  -> ZF=%lu CF=%lu OF=%lu\n", (f >> 6) & 1, f & 1, (f >> 11) & 1);

    /* cmp con el primero mayor: ni ZF ni CF. */
    __asm__ volatile("movl $5, %%eax\n\tcmpl $3, %%eax\n\tpushfq\n\tpopq %0"
                     : "=r"(f) : : "rax", "cc");
    printf("cmp 3,5  -> ZF=%lu CF=%lu OF=%lu\n", (f >> 6) & 1, f & 1, (f >> 11) & 1);

    /* Desbordamiento con signo: 0x7fffffff + 1. */
    __asm__ volatile("movl $0x7fffffff, %%eax\n\taddl $1, %%eax\n\tpushfq\n\tpopq %0"
                     : "=r"(f) : : "rax", "cc");
    printf("0x7fffffff+1 -> SF=%lu OF=%lu CF=%lu\n", (f >> 7) & 1, (f >> 11) & 1, f & 1);

    /* El mismo cálculo con 64 bits y con 32 bits. */
    printf("suma_asm  (rax) = %ld\n", suma_asm(0x100000003L, 4));
    printf("suma_asm32(eax) = %ld\n", suma_asm32(0x100000003L, 4));
    return 0;
}
