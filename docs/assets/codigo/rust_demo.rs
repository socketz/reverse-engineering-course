struct Punto { x: i32, y: i32 }

impl Punto {
    fn suma(&self) -> i32 { self.x + self.y }
}

fn main() {
    let p = Punto { x: 3, y: 4 };
    println!("suma={}", p.suma());
}
