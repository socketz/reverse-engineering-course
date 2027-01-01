#include <stdio.h>
#include <string.h>

static const unsigned char cifrada[] = {0x29, 0x69, 0x39, 0x28, 0x69, 0x2e, 0x7b};

static int valida(const char *s) {
    if (strlen(s) != sizeof cifrada) return 0;
    for (size_t i = 0; i < sizeof cifrada; i++) {
        if ((unsigned char)(s[i] ^ 0x5a) != cifrada[i]) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        printf("uso: %s <clave>\n", argv[0]);
        return 1;
    }
    if (valida(argv[1])) {
        puts("Correcto: bienvenido");
        return 0;
    }
    puts("Incorrecto");
    return 1;
}
