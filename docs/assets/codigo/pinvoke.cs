using System;
using System.Runtime.InteropServices;

class Program {
    [DllImport("libmate.so", EntryPoint = "suma")]
    static extern int Suma(int a, int b);

    [DllImport("libmate.so", EntryPoint = "saludo")]
    static extern IntPtr Saludo();

    static void Main() {
        Console.WriteLine("suma=" + Suma(20, 22));
        Console.WriteLine("saludo=" + Marshal.PtrToStringAnsi(Saludo()));
    }
}
