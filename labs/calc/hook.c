#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>

int atoi(const char *s) {
    static int (*real)(const char *) = NULL;
    if (!real) real = dlsym(RTLD_NEXT, "atoi");
    fprintf(stderr, "[hook] atoi(\"%s\")\n", s);
    return real(s);
}
