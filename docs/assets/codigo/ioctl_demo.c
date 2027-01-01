#include <stdio.h>
#include <string.h>
#include <stdint.h>

#define CTL_CODE(dev, fn, method, access) \
    (((dev) << 16) | ((access) << 14) | ((fn) << 2) | (method))

#define IOCTL_LEER   CTL_CODE(0x8000, 0x800, 0, 0)
#define IOCTL_ESCRIBIR CTL_CODE(0x8000, 0x801, 0, 0)

struct peticion {
    uint32_t codigo;
    uint32_t longitud;
    uint8_t  datos[16];
};

static int despachar(struct peticion *p)
{
    switch (p->codigo) {
    case IOCTL_LEER:
        if (p->longitud > sizeof p->datos)
            return -1;
        memset(p->datos, 0x41, p->longitud);
        return (int)p->longitud;
    case IOCTL_ESCRIBIR:
        if (p->longitud > sizeof p->datos)
            return -2;
        printf("escrito %u bytes: %.16s\n", p->longitud, (char *)p->datos);
        return 0;
    default:
        return -3;
    }
}

int main(void)
{
    struct peticion p;
    memset(&p, 0, sizeof p);

    p.codigo = IOCTL_LEER; p.longitud = 8;
    printf("leer  -> %d\n", despachar(&p));
    printf("datos -> %.8s\n", (char *)p.datos);

    p.codigo = IOCTL_LEER; p.longitud = 64;
    printf("leer64-> %d\n", despachar(&p));

    p.codigo = IOCTL_ESCRIBIR; p.longitud = 5; memcpy(p.datos, "hola!", 5);
    printf("escribir -> %d\n", despachar(&p));

    p.codigo = 0x1234;
    printf("raro  -> %d\n", despachar(&p));
    return 0;
}
