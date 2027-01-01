#include <poll.h>
#include <stdio.h>
#include <unistd.h>

volatile int salud = 100;
volatile int municion = 30;

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    printf("pid=%d\n", getpid());
    for (;;) {
        printf("salud=%d municion=%d\n", salud, municion);
        struct pollfd p = { .fd = 0, .events = POLLIN };
        if (poll(&p, 1, 300) > 0) {
            char c;
            if (read(0, &c, 1) == 1) {
                if (c == 'd') salud -= 10;
                else if (c == 'r') salud = 100;
                else if (c == 'm') municion -= 5;
            }
        }
    }
    return 0;
}
