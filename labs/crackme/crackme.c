#include <stdio.h>
#include <string.h>

static int clave(const char *s) {
    static const char esperada[] = "s3cr3t!";
    return strcmp(s, esperada) == 0;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        printf("uso: %s <clave>\n", argv[0]);
        return 1;
    }
    if (clave(argv[1])) {
        puts("Correcto: bienvenido");
        return 0;
    }
    puts("Incorrecto");
    return 1;
}
