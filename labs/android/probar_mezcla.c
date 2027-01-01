#include <stdio.h>

int Java_calc_Suma_mezcla(void *env, void *c, int acc, int ch);

int main(void) {
    int obj[6] = {0x70, 0x29, 0x87, 0x40, 0xb6, 0x5f};
    int acc = 0;
    char clave[7];
    for (int i = 0; i < 6; i++) {
        int c = (obj[i] - 13 * acc) & 0xff;
        clave[i] = (char)c;
        acc = Java_calc_Suma_mezcla(0, 0, acc, c);
        printf("i=%d c=%c acc=0x%02x\n", i, c, acc);
    }
    clave[6] = 0;
    printf("clave=%s\n", clave);
    return 0;
}
