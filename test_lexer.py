from lexer import tokenize

program = """
whole age = 20;
decimal height = 5.8;
show age;
"""

tokens = tokenize(program)

for token in tokens:
    print(token)
