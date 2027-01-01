using System;

class Animal {
    public virtual string Nombre() { return "animal"; }
}

class Perro : Animal {
    public override string Nombre() { return "perro"; }
    public int Ladridos() { return 3; }
}

class Program {
    static void Main() {
        Animal a = new Perro();
        Console.WriteLine(a.Nombre() + " " + ((Perro)a).Ladridos());
    }
}
