#include <stdio.h>
#include <string.h>

static const unsigned char objetivo[] = {0x61, 0x13, 0xec, 0xe3, 0xa7, 0xfa, 0x4a, 0x73, 0x94};

static int valida(const char *s) {
    size_t n = strlen(s);
    if (n != sizeof objetivo) return 0;
    unsigned char acc = 0;
    for (size_t i = 0; i < n; i++) {
        acc = (unsigned char)(acc * 7 + (unsigned char)s[i]);
        if (acc != objetivo[i]) return 0;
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
