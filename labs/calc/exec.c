#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
int main(void) {
    printf("padre pid=%d\n", getpid());
    pid_t p = fork();
    if (p == 0) { execl("/bin/echo", "echo", "hola desde exec", NULL); _exit(127); }
    int e; waitpid(p, &e, 0);
    printf("hijo %d termino con %d\n", p, WEXITSTATUS(e));
    return 0;
}
