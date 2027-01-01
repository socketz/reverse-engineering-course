#include <stdio.h>
#include <unistd.h>
#include <sys/syscall.h>

int main(void) {
    long por_int80, por_syscall;
    __asm__ volatile("int $0x80" : "=a"(por_int80) : "a"(20) : "memory");
    por_syscall = syscall(SYS_getpid);
    printf("int80=%ld syscall=%ld getpid()=%ld\n", por_int80, por_syscall, (long)getpid());
    return 0;
}
