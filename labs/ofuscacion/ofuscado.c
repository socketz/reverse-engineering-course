#include <stdio.h>
volatile int basura;

int es_par(int x) {
    int estado = 0, r = 0;
    for (;;) {
        switch (estado) {
        case 0:
            basura = x * 3 + 7;
            if (x * 0 == 0) estado = 1; else estado = 2;
            break;
        case 1:
            basura = basura ^ 0x55;
            r = (x & 1) == 0;
            estado = 3;
            break;
        case 2:
            r = 0;
            estado = 3;
            break;
        case 3:
            return r;
        }
    }
}
int main(void) { printf("%d %d\n", es_par(4), es_par(7)); return 0; }
