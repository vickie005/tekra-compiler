# TEKRA Compiler

TEKRA is a custom-designed programming language focused on simplicity, readability, and clear compiler diagnostics.

This repository contains an educational compiler implementation in Python 3.12.

## Compiler pipeline

1. Lexical analysis
2. Syntax analysis
3. Semantic analysis
4. Intermediate code generation (three-address style)
5. Optimization (constant folding and algebraic simplification)
6. TEKRA virtual-machine assembly generation
7. Virtual-machine execution

## Language example

```tekra
whole first = 10;
whole second = 20;
whole total = first + second;
show total;

whole count = 1;
while (count <= 3) {
    show count;
    count = count + 1;
}
```

## Run

```powershell
python main.py examples/hello.tekra
```

Compile without executing:

```powershell
python main.py examples/hello.tekra --no-run
```

Run the tests:

```powershell
python -m unittest discover -s tests -v
```

## Current language features

- `whole` and `decimal` types
- `ask` input and `show` output
- Assignment and arithmetic expressions
- `if`, `else`, and `while`
- Comparison operators
- `//` single-line comments
- Semicolon-terminated statements

## Current target

The current backend emits TEKRA VM assembly, which is executed by the included virtual machine. A native x86-64/NASM backend can be added as a later compiler milestone.

## Status

Under development.
