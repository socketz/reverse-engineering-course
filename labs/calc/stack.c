#include <stdio.h>
#include <string.h>

void vuln(const char *entrada) {
    char buf[16];
    strcpy(buf, entrada);
    printf("%s\n", buf);
}

int main(int argc, char **argv) {
    if (argc > 1) vuln(argv[1]);
    return 0;
}
