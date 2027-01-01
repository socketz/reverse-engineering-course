class Animal {
    public String nombre() { return "animal"; }
}

class Perro extends Animal {
    @Override public String nombre() { return "perro"; }
    public int ladridos() { return 3; }
}

public class JavaDemo {
    public static void main(String[] args) {
        Animal a = new Perro();
        System.out.println(a.nombre() + " " + ((Perro) a).ladridos());
    }
}
