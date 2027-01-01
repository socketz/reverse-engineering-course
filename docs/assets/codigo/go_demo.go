package main

import "fmt"

type Punto struct {
	X, Y int
}

func (p Punto) Suma() int { return p.X + p.Y }

func main() {
	p := Punto{X: 3, Y: 4}
	fmt.Println("suma=", p.Suma())
}
