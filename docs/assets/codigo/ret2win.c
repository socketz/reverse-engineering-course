#include <stdio.h>
#include <string.h>

void win(void) {
    puts("Ganaste: flag{ret2win_propio}");
}

void vulnerable(void) {
    char buf[32];
    puts("Introduce texto:");
    fgets(buf, 256, stdin);
    printf("Recibido: %s", buf);
}

int main(void) {
    vulnerable();
    puts("Fin");
    return 0;
}
