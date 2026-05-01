# 📖 PokeScript — Manual de Usuario

**Universidad Mariano Gálvez de Guatemala**
**Ingeniería en Sistemas de Información y Ciencias de la Computación**
**Randy Alexander López Flores 0905-20-8464**
**Curso: Compiladores — Catedrática: Inga. M.A. Sheyla Esquivel**
**Campus Jutiapa, 2026**

---

## 1. ¿Qué es PokeScript?

PokeScript es un lenguaje de programación educativo inspirado en la primera generación de videojuegos Pokémon. Su sintaxis está escrita completamente en inglés, y cada elemento del lenguaje hace referencia directa al universo Pokémon.

El compilador funciona 100% en terminal y produce salida con colores, tablas estructuradas y árboles de derivación visuales.

---

## 2. Instalación y Requisitos

### Requisitos del sistema

- Python 3.10 o superior
- Sistema operativo: Windows, Linux o macOS
- Librería: `colorama`

### Instalación de dependencias

```bash
pip install colorama
```

### Estructura del proyecto

```
pokescript/
├── pokescript.py        ← Punto de entrada principal
├── run_tests.py         ← Suite de pruebas
├── src/
│   ├── lexer.py         ← Analizador léxico
│   ├── parser.py        ← Analizador sintáctico
│   └── display.py       ← Renderizado de terminal con colores
└── tests/
    ├── valid/           ← Programas válidos de ejemplo
    └── invalid/         ← Programas con errores de ejemplo
```

---

## 3. Cómo ejecutar el compilador

### Compilar un archivo `.ps`

```bash
python3 pokescript.py mi_programa.ps
```

### Opciones de línea de comandos

| Opción          | Descripción                          |
|-----------------|--------------------------------------|
| `--no-tokens`   | Oculta la tabla de tokens            |
| `--no-symbols`  | Oculta la tabla de símbolos          |
| `--no-ast`      | Oculta el árbol sintáctico           |
| `--quiet`       | Muestra solo errores                 |

**Ejemplo:**
```bash
python3 pokescript.py test.ps --no-ast --quiet
```

### Ejecutar la suite de pruebas completa

```bash
python3 run_tests.py
```

---

## 4. Estructura General de un Programa PokeScript

Todo programa PokeScript debe iniciar con la declaración `trainer` seguida de un nombre y un bloque `{ }`:

```pokescript
trainer NombreDelPrograma {
    // instrucciones aquí
}
```

**Reglas de escritura:**
- El lenguaje es **case-sensitive** (minúsculas/mayúsculas importan).
- Todas las palabras reservadas van en **minúsculas**.
- Los identificadores pueden contener letras, números y guión bajo `_`, pero deben empezar con letra.
- Cada instrucción termina en **punto y coma** `;`.
- Los bloques se delimitan con `{` y `}`.
- Los comentarios usan `//` (una línea) o `/* */` (bloque).

---

## 5. Palabras Reservadas

| Palabra Reservada | Referencia Pokémon | Uso en PokeScript                |
|-------------------|--------------------|----------------------------------|
| `trainer`         | Entrenador Pokémon | Declara el bloque principal      |
| `heal`            | Poción de cura     | Declara variable entera/float    |
| `item`            | Item del juego     | Declara variable de texto        |
| `badge`           | Medalla gimnasio   | Declara variable booleana        |
| `battle`          | Batalla Pokémon    | Condicional (`if`)               |
| `else`            | —                  | Rama alternativa del condicional |
| `victory`         | Victoria en batalla| Ciclo `while`                    |
| `run`             | Huir de batalla    | Ciclo `for`                      |
| `catch`           | Atrapar Pokémon    | Declara una función              |
| `release`         | Liberar Pokémon    | Retorno de función (`return`)    |
| `faint`           | Pokémon se desmaya | Rompe un ciclo (`break`)         |
| `evolve`          | Evolución          | Continúa ciclo (`continue`)      |
| `pokedex`         | Pokédex            | Imprime en pantalla (`print`)    |
| `rival`           | Rival del juego    | Leer entrada del usuario         |
| `true`            | —                  | Valor booleano verdadero         |
| `false`           | —                  | Valor booleano falso             |
| `and`             | —                  | Operador lógico AND              |
| `or`              | —                  | Operador lógico OR               |
| `not`             | —                  | Operador lógico NOT              |
| `in`              | —                  | Palabra clave del ciclo `run`    |
| `range`           | —                  | Rango de iteración               |

---

## 6. Tipos de Datos

| Tipo      | Palabra clave | Ejemplo de declaración              |
|-----------|---------------|-------------------------------------|
| Entero/Float | `heal`     | `heal vida = 100;`                  |
| Texto     | `item`        | `item nombre = "Pikachu";`          |
| Booleano  | `badge`       | `badge activo = true;`              |

---

## 7. Operadores

### Aritméticos

| Operador | Descripción    | Ejemplo        |
|----------|----------------|----------------|
| `+`      | Suma           | `hp + 10`      |
| `-`      | Resta          | `hp - damage`  |
| `*`      | Multiplicación | `atk * 2`      |
| `/`      | División       | `xp / 4`       |
| `%`      | Módulo         | `turns % 2`    |

### Comparación

| Operador | Descripción       |
|----------|-------------------|
| `==`     | Igual a           |
| `!=`     | Diferente de      |
| `<`      | Menor que         |
| `>`      | Mayor que         |
| `<=`     | Menor o igual que |
| `>=`     | Mayor o igual que |

### Lógicos

| Operador | Descripción    |
|----------|----------------|
| `and`    | AND lógico     |
| `or`     | OR lógico      |
| `not`    | Negación       |

### Asignación

```pokescript
heal nivel = 5;      // Declaración con asignación
nivel = nivel + 1;   // Reasignación
```

---

## 8. Estructuras de Control

### Condicional — `battle` / `else`

```pokescript
battle (condicion) {
    // si es verdadero
} else {
    // si es falso
}
```

**Ejemplo:**
```pokescript
heal hp = 45;
battle (hp > 0) {
    pokedex("Pokemon sigue en pie!");
} else {
    pokedex("Pokemon se ha desmayado.");
}
```

### Ciclo mientras — `victory`

```pokescript
victory (condicion) {
    // cuerpo del ciclo
}
```

**Ejemplo:**
```pokescript
heal level = 1;
victory (level <= 100) {
    pokedex("Level: ", level);
    level = level + 1;
}
```

### Ciclo para — `run` ... `in range`

```pokescript
run variable in range(inicio, fin) {
    // cuerpo del ciclo
}
```

**Ejemplo:**
```pokescript
run i in range(1, 8) {
    pokedex("Gym Badge #", i);
}
```

### Control de ciclo

```pokescript
faint;    // break — detiene el ciclo
evolve;   // continue — salta a la siguiente iteración
```

---

## 9. Funciones — `catch` y `release`

```pokescript
catch nombreFuncion(param1, param2) {
    // cuerpo
    release valorRetorno;
}
```

**Ejemplo:**
```pokescript
catch calcularDano(atk, def) {
    heal result = atk - def;
    release result;
}
```

---

## 10. Entrada y Salida

### Imprimir — `pokedex`

```pokescript
pokedex("Texto aquí");
pokedex("HP actual: ", hp, " puntos");
```

### Leer entrada — `rival`

```pokescript
rival nombreVariable;
```

---

## 11. Comentarios

```pokescript
// Esto es un comentario de una línea

/* Esto es un comentario
   de múltiples líneas */
```

---

## 12. Ejemplos Completos

### Ejemplo 1 — Hola Entrenador

```pokescript
trainer HolaEntrenador {
    item saludo = "Bienvenido al mundo Pokemon!";
    pokedex(saludo);
}
```

### Ejemplo 2 — Calcular daño con condicional

```pokescript
trainer BatallaSimple {
    heal ataque = 80;
    heal defensa = 35;
    heal dano = ataque - defensa;

    battle (dano > 0) {
        pokedex("Golpe efectivo! Dano: ", dano);
    } else {
        pokedex("El ataque no tuvo efecto.");
    }
}
```

### Ejemplo 3 — Recorrer gimnasios

```pokescript
trainer GimnasiosKanto {
    run gym in range(1, 9) {
        pokedex("Gimnasio #", gym, " conquistado!");
    }
    pokedex("Todas las medallas obtenidas!");
}
```

---

## 13. Tabla de Errores Comunes

| Error                        | Tipo      | Causa                                     | Solución                           |
|------------------------------|-----------|-------------------------------------------|------------------------------------|
| `Unknown character '@'`      | Léxico    | Carácter no permitido en el lenguaje      | Eliminar o reemplazar el carácter  |
| `Unterminated string`        | Léxico    | Cadena sin cerrar con `"`                 | Agregar `"` al final del texto     |
| `Expected SEMICOLON`         | Sintáctico| Falta `;` al final de la instrucción      | Agregar `;`                        |
| `Expected RPAREN`            | Sintáctico| Paréntesis sin cerrar                     | Agregar `)`                        |
| `Expected TRAINER`           | Sintáctico| El programa no inicia con `trainer`       | Envolver el código en `trainer {}` |
| `Expected LBRACE`            | Sintáctico| Falta `{` para abrir un bloque            | Agregar `{`                        |
| `Expected RBRACE`            | Sintáctico| Falta `}` para cerrar un bloque           | Agregar `}`                        |

---

*PokeScript — Compiladores 2026 — Universidad Mariano Gálvez de Guatemala*
