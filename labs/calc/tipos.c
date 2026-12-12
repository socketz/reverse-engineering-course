#include <stdio.h>
#include <stddef.h>

struct A { char c; int i; };
struct B { int i; char c; };

static void bytes(const char *etiqueta, const void *p, size_t n) {
    const unsigned char *b = p;
    printf("%-10s", etiqueta);
    for (size_t k = 0; k < n; k++) printf("%02x ", b[k]);
    printf("\n");
}

int main(void) {
    struct A a = {'A', 0x11223344};
    int menos_uno = -1;
    float f = 1.5f;
    char texto[] = "AB";

    printf("sizeof A=%zu B=%zu offset i en A=%zu\n",
           sizeof(struct A), sizeof(struct B), offsetof(struct A, i));
    bytes("int", &a.i, 4);
    bytes("-1", &menos_uno, 4);
    bytes("float 1.5", &f, 4);
    bytes("texto", texto, 3);
    return 0;
}
