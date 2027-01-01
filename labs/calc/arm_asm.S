.text
.global suma_asm
.type suma_asm, %function
suma_asm:
    add x0, x0, x1
    ret
.size suma_asm, .-suma_asm
