# this file breaks the source code into tokens

# Stage 1: Lexical Analysis

# TEKRA reserved keywords
KEYWORDS = {
    "whole",
    "decimal",
    "ask",
    "show",
    "if",
    "else",
    "while"
}


def tokenize(source_code):
    tokens = []

    # Read the source code character by character
    i = 0

    while i < len(source_code):
        char = source_code[i]

        # Ignore whitespace
        if char.isspace():
            i += 1
            continue

        # Ignore single-line comments
        if source_code[i:i+2] == "//":
            while i < len(source_code) and source_code[i] != "\n":
                i += 1
            continue

        # Read identifiers and keywords
        if char.isalpha() or char == "_":
            start = i

            while i < len(source_code) and (
                source_code[i].isalnum() or source_code[i] == "_"
            ):
                i += 1

            word = source_code[start:i]

            if word in KEYWORDS:
                tokens.append(("KEYWORD", word))
            else:
                tokens.append(("IDENTIFIER", word))

            continue

        # Read numbers
        if char.isdigit():
            start = i
            has_decimal = False

            while i < len(source_code) and (
                source_code[i].isdigit() or
                (source_code[i] == "." and not has_decimal
                 and i + 1 < len(source_code)
                 and source_code[i + 1].isdigit())
            ):
                if source_code[i] == ".":
                    has_decimal = True
                i += 1

            number = source_code[start:i]
            tokens.append(("NUMBER", number))
            continue

        # Read two-character operators
        two_char = source_code[i:i+2]

        if two_char in {"==", "!=", ">=", "<="}:
            tokens.append(("COMPARISON", two_char))
            i += 2
            continue

        # Read single-character operators
        if char in "+-*/%":
            tokens.append(("OPERATOR", char))
            i += 1
            continue

        if char == "=":
            tokens.append(("ASSIGNMENT", char))
            i += 1
            continue

        if char in "><":
            tokens.append(("COMPARISON", char))
            i += 1
            continue

        # Read punctuation and grouping symbols
        if char in ";(){}":
            tokens.append(("SYMBOL", char))
            i += 1
            continue

        # Unknown character
        raise SyntaxError(f"Invalid character: {char}")

    return tokens
