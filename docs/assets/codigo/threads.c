#include <stdio.h>
#include <pthread.h>
#include <string.h>

static long contador = 0;
static pthread_mutex_t candado = PTHREAD_MUTEX_INITIALIZER;
static __thread int tls = 0;

static void *sumar(void *arg) {
    int con_lock = *(int *)arg;
    tls = (int)(long)pthread_self();
    for (int i = 0; i < 1000000; i++) {
        if (con_lock) pthread_mutex_lock(&candado);
        contador++;
        if (con_lock) pthread_mutex_unlock(&candado);
    }
    printf("hilo %lu tls=%d\n", (unsigned long)pthread_self(), tls);
    return NULL;
}

int main(void) {
    for (int modo = 0; modo < 2; modo++) {
        pthread_t a, b;
        contador = 0;
        pthread_create(&a, NULL, sumar, &modo);
        pthread_create(&b, NULL, sumar, &modo);
        {
            FILE *f = fopen("/proc/self/status", "r");
            char l[256];
            while (f && fgets(l, sizeof l, f))
                if (!strncmp(l, "Threads:", 8)) fputs(l, stdout);
            if (f) fclose(f);
        }
        pthread_join(a, NULL);
        pthread_join(b, NULL);
        printf("modo %s: contador=%ld\n", modo ? "con mutex" : "sin mutex", contador);
    }
    return 0;
}
