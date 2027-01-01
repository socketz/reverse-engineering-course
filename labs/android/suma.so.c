typedef void *JNIEnv;
typedef void *jclass;

int Java_calc_Suma_sumaNativo(JNIEnv *env, jclass c, int a, int b) {
    (void)env; (void)c;
    return a + b;
}
