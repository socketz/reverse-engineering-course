#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/mman.h>

#include "payload_blob.h"

typedef void (*payload_fn)(void);

int main(int argc, char **argv) {
    const char *modo = argc > 1 ? argv[1] : "mmap";
    payload_fn fn;

    if (strcmp(modo, "stack") == 0) {
        unsigned char buf[sizeof(payload_bin)];
        memcpy(buf, payload_bin, sizeof(payload_bin));
        printf("buffer en pila: %p\n", (void *)buf);
        fflush(stdout);
        fn = (payload_fn)(void *)buf;
    } else {
        int prot = PROT_READ | PROT_WRITE;
        if (strcmp(modo, "rwx") == 0) {
            prot |= PROT_EXEC;
        }
        void *mem = mmap(NULL, sizeof(payload_bin), prot,
                         MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (mem == MAP_FAILED) {
            perror("mmap");
            return 1;
        }
        memcpy(mem, payload_bin, sizeof(payload_bin));
        if (strcmp(modo, "mmap") == 0) {
            if (mprotect(mem, sizeof(payload_bin), PROT_READ | PROT_EXEC) != 0) {
                perror("mprotect");
                return 1;
            }
        }
        printf("payload en %p (%zu bytes, modo %s)\n",
               mem, sizeof(payload_bin), modo);
        fflush(stdout);
        fn = (payload_fn)mem;
    }

    fn();
    printf("\n[loader] el payload devolvió el control\n");
    return 0;
}
