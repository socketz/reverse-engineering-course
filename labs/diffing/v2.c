#include <stdio.h>
#include <string.h>

static int procesar(const char *entrada)
{
    char buf[32];
    if (strlen(entrada) > 31)
        return -1;
    strcpy(buf, entrada);
    return (int)strlen(buf);
}

int main(int argc, char **argv)
{
    if (argc < 2)
        return 1;
    printf("longitud %d\n", procesar(argv[1]));
    return 0;
}
