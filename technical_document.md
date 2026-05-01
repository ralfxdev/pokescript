# 🔧 PokeScript — Documento Técnico Explicativo

**Universidad Mariano Gálvez de Guatemala**
**Ingeniería en Sistemas de Información y Ciencias de la Computación**
**Randy Alexander López Flores 0905-20-8464**
**Curso: Compiladores — Catedrática: Inga. M.A. Sheyla Esquivel**
**Campus Jutiapa, 2026**

---

## 1. Definición del Lenguaje

### 1.1 Nombre del Lenguaje

**PokeScript**

### 1.2 Contexto de Uso

PokeScript es un lenguaje de programación educativo diseñado para introducir conceptos básicos de programación imperativa a través de los videojuegos de Pokémon.

Las palabras reservadas del lenguaje están basadas en mecánicas directas del juego:

- **`trainer`** → El Entrenador Pokémon (bloque principal del programa)
- **`heal`** → Poción (ítem de cura, representa un número)
- **`item`** → Objeto del inventario (representa texto)
- **`badge`** → Medalla de Gimnasio (valor verdadero/falso)
- **`battle`** → Batalla Pokémon (condicional)
- **`victory`** → Victoria (ciclo while)
- **`run`** → Huir (ciclo for)
- **`catch`** → Atrapar Pokémon (función)
- **`release`** → Liberar Pokémon (retorno)
- **`faint`** → Desmayo (break)
- **`evolve`** → Evolución (continue)
- **`pokedex`** → Pokédex (impresión)
- **`rival`** → El Rival del juego (entrada del usuario)
- **`faint`** → Desmayo (break de ciclo)

---

## 2. Herramientas Utilizadas

### 2.1 Lenguaje de Implementación

- **Python 3.12** — Lenguaje de implementación del compilador.

### 2.2 Bibliotecas externas

- **colorama 0.4.6** — Biblioteca para salida ANSI con colores en terminal, multiplataforma.

### 2.3 Estrategia de implementación

El compilador fue construido **desde cero** sin generadores de parsers (sin PLY, ANTLR, etc.) para demostrar el funcionamiento interno de cada fase:

- **Analizador léxico** → Implementado manualmente con un escáner de caracteres.
- **Analizador sintáctico** → Implementado como un **parser de descenso recursivo** (Recursive Descent Parser).
- **Árbol sintáctico** → Representado con nodos de clase `ASTNode`.

---

## 3. Análisis Léxico

### 3.1 Expresiones Regulares por Token

| Token           | Expresión Regular                          | Ejemplo           |
|-----------------|--------------------------------------------|-------------------|
| `IDENTIFIER`    | `[a-zA-Z_][a-zA-Z0-9_]*`                  | `pikachu`, `hp_1` |
| `NUMBER`        | `-?[0-9]+(\.[0-9]+)?`                      | `42`, `3.14`      |
| `STRING`        | `"([^"\\n]|\\.)*"`                         | `"Pikachu"`       |
| `COMMENT_LINE`  | `//[^\n]*`                                 | `// nota`         |
| `COMMENT_BLOCK` | `/\*[\s\S]*?\*/`                           | `/* bloque */`    |
| `ASSIGN`        | `=`                                        | `=`               |
| `EQ`            | `==`                                       | `==`              |
| `NEQ`           | `!=`                                       | `!=`              |
| `LTE`           | `<=`                                       | `<=`              |
| `GTE`           | `>=`                                       | `>=`              |
| `ARROW`         | `->`                                       | `->`              |
| `OPERATORS`     | `[+\-*/%<>]`                               | `+`, `-`, `*`     |
| `DELIMITERS`    | `[(){}\[\];:,.]`                           | `(`, `{`, `;`     |

### 3.2 Tabla de Símbolos (estructura)

La tabla de símbolos se construye durante el análisis léxico. Almacena todos los **identificadores** encontrados en el código fuente.

| Campo    | Tipo   | Descripción                            |
|----------|--------|----------------------------------------|
| `name`   | string | Nombre del identificador               |
| `kind`   | string | Tipo de símbolo (`identifier`)         |
| `value`  | any    | Valor asignado (si se conoce)          |
| `line`   | int    | Línea donde fue declarado              |
| `column` | int    | Columna donde fue declarado            |

### 3.3 Tabla de Errores Léxicos (estructura)

| Campo         | Tipo   | Descripción                                    |
|---------------|--------|------------------------------------------------|
| `message`     | string | Descripción del error                          |
| `line`        | int    | Línea donde ocurrió el error                   |
| `column`      | int    | Columna donde ocurrió el error                 |
| `char`        | string | Carácter o token que causó el error            |
| `description` | string | Explicación detallada del error                |

### 3.4 Identificación de Errores Léxicos

El léxer detecta y registra los siguientes tipos de errores:

1. **Caracteres no permitidos** — Cualquier carácter fuera del alfabeto del lenguaje (ej: `@`, `#`, `$`).
2. **Cadena no terminada** — Un literal string que abre `"` pero nunca cierra.
3. **Comentario de bloque no terminado** — Un comentario `/*` que nunca tiene su `*/`.

**Ejemplo:**
```
Entrada:  heal x = 10@;
Error:    L1:C11 — Unknown character '@'
```

### 3.5 Flujo del Análisis Léxico

```
Código Fuente (texto)
        │
        ▼
   Lectura de caracteres uno a uno
        │
        ├── Espacios/saltos → ignorar
        ├── // → leer hasta fin de línea (COMMENT)
        ├── /* → leer hasta */ (COMMENT)
        ├── " → leer hasta " (STRING)
        ├── dígito → leer número completo (NUMBER)
        ├── letra/_ → leer identificador → buscar en KEYWORDS
        ├── dos caracteres →  ==, !=, <=, >=, ->
        ├── un carácter →   +,-,*,/,%,=,<,>,(),{},[];:,.
        └── otro → ERROR LÉXICO
        │
        ▼
   Lista de Tokens  +  Tabla de Símbolos  +  Tabla de Errores
```

---

## 4. Análisis Sintáctico

### 4.1 Gramática BNF/EBNF del Lenguaje

```ebnf
program     ::= 'trainer' IDENTIFIER '{' stmt* '}'

stmt        ::= decl_stmt
              | assign_stmt
              | if_stmt
              | while_stmt
              | for_stmt
              | func_decl
              | return_stmt
              | break_stmt
              | continue_stmt
              | print_stmt
              | input_stmt

decl_stmt   ::= ('heal' | 'item' | 'badge') IDENTIFIER ['=' expr] ';'

assign_stmt ::= IDENTIFIER '=' expr ';'
              | IDENTIFIER '(' args ')' ';'

if_stmt     ::= 'battle' '(' expr ')' block ['else' block]

while_stmt  ::= 'victory' '(' expr ')' block

for_stmt    ::= 'run' IDENTIFIER 'in' 'range' '(' expr ',' expr ')' block

func_decl   ::= 'catch' IDENTIFIER '(' params ')' block

return_stmt ::= 'release' [expr] ';'

break_stmt  ::= 'faint' ';'

cont_stmt   ::= 'evolve' ';'

print_stmt  ::= 'pokedex' '(' args ')' ';'

input_stmt  ::= 'rival' IDENTIFIER ';'

block       ::= '{' stmt* '}'

params      ::= (IDENTIFIER (',' IDENTIFIER)*)?

args        ::= (expr (',' expr)*)?

expr        ::= or_expr
or_expr     ::= and_expr ('or' and_expr)*
and_expr    ::= not_expr ('and' not_expr)*
not_expr    ::= 'not' comparison | comparison
comparison  ::= additive (('=='|'!='|'<'|'>'|'<='|'>=') additive)*
additive    ::= multiplicative (('+' | '-') multiplicative)*
multiplicative ::= unary (('*' | '/' | '%') unary)*
unary       ::= '-' primary | primary
primary     ::= NUMBER | STRING | 'true' | 'false'
              | IDENTIFIER ['(' args ')']
              | '(' expr ')'
```

### 4.2 Árbol de Derivación — Ejemplo 1

**Entrada:**
```pokescript
trainer T { heal x = 5; }
```

**Árbol:**
```
[PROGRAM] = 'T'
  └─ [DECL] = {'type': 'heal', 'name': 'x'}
       └─ [NUMBER] = '5'
```

### 4.3 Árbol de Derivación — Ejemplo 2

**Entrada:**
```pokescript
trainer T {
    battle (hp > 0) {
        pokedex("alive");
    }
}
```

**Árbol:**
```
[PROGRAM] = 'T'
  └─ [IF]
       ├─ [BINOP] = '>'
       │    ├─ [IDENTIFIER] = 'hp'
       │    └─ [NUMBER] = '0'
       └─ [BLOCK]
            └─ [PRINT]
                 └─ [STRING] = 'alive'
```

### 4.4 Árbol de Derivación — Ejemplo 3

**Entrada:**
```pokescript
trainer T {
    heal x = 3 + 4 * 2;
}
```

**Árbol:**
```
[PROGRAM] = 'T'
  └─ [DECL] = {'type': 'heal', 'name': 'x'}
       └─ [BINOP] = '+'
            ├─ [NUMBER] = '3'
            └─ [BINOP] = '*'
                 ├─ [NUMBER] = '4'
                 └─ [NUMBER] = '2'
```

### 4.5 Árbol de Derivación — Ejemplo 4

**Entrada:**
```pokescript
trainer T {
    victory (level <= 100) {
        level = level + 1;
    }
}
```

**Árbol:**
```
[PROGRAM] = 'T'
  └─ [WHILE]
       ├─ [BINOP] = '<='
       │    ├─ [IDENTIFIER] = 'level'
       │    └─ [NUMBER] = '100'
       └─ [BLOCK]
            └─ [ASSIGN] = 'level'
                 └─ [BINOP] = '+'
                      ├─ [IDENTIFIER] = 'level'
                      └─ [NUMBER] = '1'
```

### 4.6 Árbol de Derivación — Ejemplo 5

**Entrada:**
```pokescript
trainer T {
    catch suma(a, b) {
        release a + b;
    }
}
```

**Árbol:**
```
[PROGRAM] = 'T'
  └─ [FUNC_DECL] = 'suma'
       ├─ [PARAMS]
       │    ├─ [PARAM] = 'a'
       │    └─ [PARAM] = 'b'
       └─ [BLOCK]
            └─ [RETURN]
                 └─ [BINOP] = '+'
                      ├─ [IDENTIFIER] = 'a'
                      └─ [IDENTIFIER] = 'b'
```

### 4.7 Identificación de Errores Sintácticos

El parser detecta y reporta con recuperación de pánico:

1. **Punto y coma faltante** — `Expected SEMICOLON`
2. **Paréntesis sin cerrar** — `Expected RPAREN`
3. **Llave sin cerrar** — `Expected RBRACE`
4. **Bloque faltante** — `Expected LBRACE`
5. **Token inesperado en expresión** — `Unexpected token in expression`
6. **Estructura de programa incorrecta** — `Expected TRAINER`
7. **Falta `in range` en ciclo `run`** — `Expected IN / RANGE`

---

## 5. Implementación del Compilador

### 5.1 Flujo Completo

```
pokescript.py  (entry point)
      │
      ├─── lexer.py
      │        Lectura char por char
      │        → tokens[]
      │        → symbols{}
      │        → lex_errors[]
      │
      ├─── parser.py
      │        Recursive Descent Parser
      │        consume tokens[]
      │        → AST (ASTNode tree)
      │        → parse_errors[]
      │
      └─── display.py
               Renderiza en terminal:
               → Token stream table
               → Symbol table
               → Lexer error table
               → AST tree (visual)
               → Parser error table
               → Compilation summary
```

### 5.2 Módulo Léxico — `lexer.py`

**Clase principal:** `Lexer`

| Método              | Descripción                                     |
|---------------------|-------------------------------------------------|
| `tokenize()`        | Punto de entrada, retorna lista de `Token`      |
| `_read_string()`    | Escanea literal de cadena con escape sequences  |
| `_read_number()`    | Escanea entero o float                          |
| `_read_identifier()`| Escanea palabra, luego busca en `KEYWORDS`      |
| `_read_line_comment()`| Lee comentario de una línea                   |
| `_read_block_comment()`| Lee comentario de bloque, detecta sin cerrar |

**Enum `TokenType`:** Define 55 tipos de tokens.

**Dict `KEYWORDS`:** Mapea cadenas a `TokenType` para palabras reservadas.

### 5.3 Módulo Sintáctico — `parser.py`

**Clase principal:** `Parser` (Recursive Descent)

Cada regla gramatical corresponde a un método privado:

| Método            | Regla gramatical          |
|-------------------|---------------------------|
| `_program()`      | `program`                 |
| `_statement()`    | `stmt` (dispatcher)       |
| `_decl_stmt()`    | `decl_stmt`               |
| `_if_stmt()`      | `if_stmt`                 |
| `_while_stmt()`   | `while_stmt`              |
| `_for_stmt()`     | `for_stmt`                |
| `_func_decl()`    | `func_decl`               |
| `_return_stmt()`  | `return_stmt`             |
| `_print_stmt()`   | `print_stmt`              |
| `_block()`        | `block`                   |
| `_expression()`   | `expr` → `or_expr`        |
| `_or_expr()`      | `or_expr`                 |
| `_and_expr()`     | `and_expr`                |
| `_comparison()`   | `comparison`              |
| `_additive()`     | `additive`                |
| `_multiplicative()` | `multiplicative`        |
| `_unary()`        | `unary`                   |
| `_primary()`      | `primary`                 |

**Manejo de errores:** Cada error se registra en `parser.errors` y se llama `_sync()` para recuperación en modo pánico (salta al siguiente `;` o `}`).

### 5.4 Módulo de Visualización — `display.py`

Funciones principales:

| Función               | Descripción                                         |
|-----------------------|-----------------------------------------------------|
| `banner()`            | Muestra el header ASCII art de PokeScript           |
| `section(title)`      | Renderiza encabezado de sección con bordes dobles   |
| `table(headers, rows)`| Tabla ASCII con colores por columna                 |
| `show_tokens(tokens)` | Tabla de todos los tokens identificados             |
| `show_symbols(syms)`  | Tabla de símbolos con nombre, tipo, línea           |
| `show_lexer_errors()` | Tabla de errores léxicos                            |
| `show_parser_errors()`| Tabla de errores sintácticos                        |
| `show_ast(node)`      | Árbol visual recursivo con conectores Unicode       |
| `show_summary()`      | Resumen final con conteo de errores                 |

---

## 6. Componentes del Lenguaje

### 6.1 Tipos de Operaciones

| Categoría         | Operadores                  |
|-------------------|-----------------------------|
| Aritméticas       | `+`, `-`, `*`, `/`, `%`    |
| Comparación       | `==`, `!=`, `<`, `>`, `<=`, `>=` |
| Lógicas           | `and`, `or`, `not`         |
| Asignación        | `=`                         |
| Control de flujo  | `battle`, `victory`, `run`, `faint`, `evolve` |

### 6.2 Símbolos Permitidos

| Símbolo  | Nombre           | Uso                       |
|----------|------------------|---------------------------|
| `=`      | Asignación       | `x = 5`                   |
| `+`      | Suma             | `a + b`                   |
| `-`      | Resta / Negativo | `a - b`, `-5`             |
| `*`      | Multiplicación   | `a * b`                   |
| `/`      | División         | `a / b`                   |
| `%`      | Módulo           | `a % b`                   |
| `==`     | Igualdad         | `a == b`                  |
| `!=`     | Desigualdad      | `a != b`                  |
| `<`      | Menor que        | `a < b`                   |
| `>`      | Mayor que        | `a > b`                   |
| `<=`     | Menor o igual    | `a <= b`                  |
| `>=`     | Mayor o igual    | `a >= b`                  |
| `(`  `)` | Paréntesis       | Agrupación / argumentos   |
| `{`  `}` | Llaves           | Bloques de código         |
| `;`      | Punto y coma     | Fin de instrucción        |
| `,`      | Coma             | Separador de argumentos   |
| `//`     | Comentario       | Comentario de línea       |
| `/* */`  | Comentario       | Comentario de bloque      |
| `->`     | Flecha           | Reservado para uso futuro |

---

## 7. Justificación de la Gramática

La gramática de PokeScript fue diseñada siguiendo los principios de:

1. **LL(1) compatible** — El parser de descenso recursivo puede decidir qué producción usar mirando solo el token actual (con excepciones menores manejadas por lookahead de 1).

2. **Precedencia de operadores por niveles** — La precedencia se codifica mediante la jerarquía de métodos: `_or_expr` → `_and_expr` → `_not_expr` → `_comparison` → `_additive` → `_multiplicative` → `_unary` → `_primary`, garantizando que `*` tenga mayor precedencia que `+`, y `+` mayor que `==`, etc.

3. **Recuperación de errores** — Al encontrar un error, el parser usa modo pánico (`_sync()`): avanza tokens hasta encontrar un punto de sincronización (`;` o `}`) para continuar el análisis y detectar múltiples errores en una sola pasada.

4. **AST minimalista** — Cada nodo almacena: `node_type`, `children`, `value`, `line`, `column`, suficiente para extender el compilador con fases semántica o de generación de código.

---

## 8. Conclusiones

1. **PokeScript** demuestra que es posible construir un mini-compilador funcional desde cero en Python sin herramientas generadoras de parsers, implementando manualmente el léxer y un parser de descenso recursivo.

2. La temática Pokémon hace el lenguaje memorable y facilita la comprensión de conceptos técnicos (¿Qué es un `trainer`? El programa. ¿Qué es `battle`? Un `if`. ¿Qué es `catch`? Una función.)

3. El análisis léxico y sintáctico están correctamente separados como dos fases independientes, cada una produciendo su propia tabla de errores.

4. La visualización con colores y tablas estructuradas en terminal mejora significativamente la experiencia de desarrollo y depuración.

5. La suite de pruebas valida correctamente todos los aspectos del lenguaje, pasando al 100%.

---

*PokeScript — Compiladores 2026 — Universidad Mariano Gálvez de Guatemala*
