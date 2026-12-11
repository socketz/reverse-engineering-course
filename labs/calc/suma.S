# suma_asm: implementación correcta en 64 bits.
# Los argumentos llegan en rdi y rsi; el resultado vuelve en rax.
.text
.globl suma_asm
suma_asm:
    lea (%rdi,%rsi), %rax
    ret

# suma_asm32: la misma suma usando solo la mitad baja de los registros.
# Sirve para comprobar qué se pierde al trabajar con 32 bits.
.globl suma_asm32
suma_asm32:
    mov %edi, %eax
    add %esi, %eax
    ret
