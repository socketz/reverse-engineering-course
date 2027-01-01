typedef void *JNIEnv;
typedef void *jclass;

int Java_calc_Suma_sumaNativo(JNIEnv *env, jclass c, int a, int b) {
    (void)env; (void)c;
    return a + b;
}

int Java_calc_Suma_mezcla(JNIEnv *env, jclass c, int acc, int ch) {
    (void)env; (void)c;
    return (acc * 13 + ch) & 0xff;
}
