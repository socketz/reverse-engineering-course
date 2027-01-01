#include <stdio.h>
#include <string.h>

static const unsigned char enc[] = {0xd3,0x3b,0xf1,0x01,0x15,0xaa,0x02,0xf2,0x66,0x92,0x42,0xa4,0xb9,0x59,0x97,0x1a,0x82,0x67,0xa2,0x40};

int main(void) {
    char out[sizeof enc + 1];
    unsigned char k = 0x37;
    for (size_t i = 0; i < sizeof enc; i++) {
        k = (unsigned char)(k * 31 + 7);
        out[i] = (char)(enc[i] ^ k);
    }
    out[sizeof enc] = 0;
    puts(out);
    return 0;
}
