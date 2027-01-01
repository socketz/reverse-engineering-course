#include <stdio.h>
#include <unistd.h>
#include <sys/syscall.h>

int main(void) {
    long w = syscall(SYS_write, 1, "hola syscall\n", 13);
    long p1 = syscall(SYS_getpid);
    long p2;
    __asm__ volatile("syscall" : "=a"(p2) : "a"(39) : "rcx", "r11", "memory");
    printf("write=%ld getpid=%ld asm_getpid=%ld\n", w, p1, p2);
    return 0;
}
