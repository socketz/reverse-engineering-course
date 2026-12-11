# Plantilla de writeup de laboratorio

Estructura obligatoria para los writeups de los módulos 07, 11, 12 y 13 y para el capstone.

````markdown
# Writeup — <nombre del reto>

- **Autor:**
- **Fecha:**
- **Binario / muestra:** <nombre> — SHA-256: `<hash>`
- **Procedencia y licencia:** <url> — <licencia>
- **Dificultad:** 1–5 · **Tiempo invertido:**

## 1. Triaje

| Campo | Valor |
|---|---|
| Formato | PE / ELF / APK / otro |
| Arquitectura | |
| Compilador probable | |
| Entropía / secciones raras | |
| Imports relevantes | |
| Cadenas clave | |

## 2. Hipótesis inicial

## 3. Análisis estático

- Funciones renombradas y por qué:
- Punto de decisión:
- Evidencia (direcciones, capturas):

## 4. Análisis dinámico

- Breakpoints:
- Discrepancias con lo estático:

## 5. Reconstrucción

```c
// pseudocódigo propio
```

## 6. Solución

- Método:
- Validación (10 entradas):

## 7. Qué falló y qué aprendí

## 8. Declaración ética

Todo el análisis se ha realizado sobre un binario propio / publicado para práctica,
en una VM aislada, sin afectar a sistemas de terceros.
````
