# Payload mínimo: escribe "hola\n" y termina.
# Todo es posición-independiente: no hay direcciones absolutas.
    .global _start
_start:
    mov  $1, %rax          # syscall write
    mov  $1, %rdi          # fd = stdout
    lea  msg(%rip), %rsi   # dirección del mensaje, relativa a rip
    mov  $5, %rdx          # longitud
    syscall

    ret                      # vuelve al cargador

msg:
    .ascii "hola\n"
