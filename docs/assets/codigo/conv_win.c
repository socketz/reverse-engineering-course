__attribute__((stdcall)) int s2(int a, int b) { return a + b; }
__attribute__((fastcall)) int f2(int a, int b) { return a + b; }
int c2(int a, int b) { return a + b; }

int main(void) {
    return s2(2, 3) + f2(4, 5) + c2(6, 7);
}
