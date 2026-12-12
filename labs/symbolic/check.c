#include <stdio.h>
#include <stdlib.h>

int check(int pin) {
    if (pin <= 1000) return 0;
    if (pin % 7 != 3) return 0;
    if ((pin * 7 + 13) % 1000 != 421) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc > 1) {
        int p = atoi(argv[1]);
        printf("%d -> %d\n", p, check(p));
        return 0;
    }
    for (int p = 0; p < 100000; p++) {
        if (check(p)) { printf("%d\n", p); return 0; }
    }
    return 1;
}
