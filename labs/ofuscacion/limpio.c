#include <stdio.h>
int es_par(int x) { return (x & 1) == 0; }
int main(void) { printf("%d %d\n", es_par(4), es_par(7)); return 0; }
