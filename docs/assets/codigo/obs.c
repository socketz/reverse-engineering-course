#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/socket.h>
#include <sys/mman.h>
#include <netinet/in.h>

int main(void) {
    int f1 = open("/etc/hostname", O_RDONLY);
    int f2 = open("/tmp/obs.log", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int tubo[2]; pipe(tubo);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in dir = {0};
    dir.sin_family = AF_INET;
    dir.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    dir.sin_port = 0;
    bind(s, (struct sockaddr *)&dir, sizeof dir);
    listen(s, 4);
    socklen_t dl = sizeof dir;
    getsockname(s, (struct sockaddr *)&dir, &dl);
    printf("escuchando en 127.0.0.1:%d\n", ntohs(dir.sin_port));
    char *m = mmap(NULL, 1 << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    m[0] = 'x';
    printf("pid=%d fds abiertos: %d %d %d %d %d, mmap=%p\n", getpid(), f1, f2, tubo[0], tubo[1], s, (void *)m);
    fflush(stdout);
    sleep(20);
    return 0;
}
