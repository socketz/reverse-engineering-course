#include <cstdio>
#include <typeinfo>

struct Animal {
    virtual ~Animal() {}
    virtual const char *nombre() const { return "animal"; }
    int patas() const { return 4; }
};

struct Perro : Animal {
    const char *nombre() const override { return "perro"; }
    virtual int ladridos() const { return 3; }
};

struct Gato : Animal {
    const char *nombre() const override { return "gato"; }
};

int main(void) {
    Animal *a = new Perro();
    Animal *g = new Gato();
    std::printf("%s %s patas=%d ladridos=%d\n", a->nombre(), g->nombre(), a->patas(),
                static_cast<Perro *>(a)->ladridos());
    std::printf("tipo=%s\n", typeid(*a).name());
    delete a;
    delete g;
    return 0;
}
