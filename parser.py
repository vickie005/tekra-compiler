# this file checks whether the code follows TEKRA grammar

from errors import TekraSyntaxError

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ("EOF", "")

    def advance(self):
        token = self.current()
        self.pos += 1
        return token

    def check(self, value):
        return self.current()[1] == value

    def expect(self, value):
        if not self.check(value):
            kind, found = self.current()
            raise TekraSyntaxError(
                f"Expected {value!r}, found {found!r} ({kind})."
            )
        return self.advance()

    def expect_kind(self, kind):
        token = self.current()
        if token[0] != kind:
            raise TekraSyntaxError(
                f"Expected {kind}, found {token[1]!r} ({token[0]})."
            )
        return self.advance()

    def parse(self):
        statements = []
        while self.current()[0] != "EOF":
            statements.append(self.statement())
        return {"kind": "program", "statements": statements}

    def statement(self):
        value = self.current()[1]
        if value in ("whole", "decimal"):
            return self.declaration()
        if value == "show":
            self.advance()
            expr = self.expression()
            self.expect(";")
            return {"kind": "show", "expr": expr}
        if value == "ask":
            self.advance()
            name = self.expect_kind("IDENTIFIER")[1]
            self.expect(";")
            return {"kind": "ask", "name": name}
        if value == "if":
            return self.if_statement()
        if value == "while":
            return self.while_statement()
        if self.current()[0] == "IDENTIFIER":
            name = self.advance()[1]
            self.expect("=")
            expr = self.expression()
            self.expect(";")
            return {"kind": "assign", "name": name, "expr": expr}
        raise TekraSyntaxError(
            f"Unexpected token {value!r}; expected a statement."
        )

    def declaration(self):
        data_type = self.advance()[1]
        name = self.expect_kind("IDENTIFIER")[1]
        expr = None
        if self.check("="):
            self.advance()
            expr = self.expression()
        self.expect(";")
        return {
            "kind": "declare",
            "data_type": data_type,
            "name": name,
            "expr": expr
        }

    def block(self):
        self.expect("{")
        statements = []
        while not self.check("}"):
            if self.current()[0] == "EOF":
                raise TekraSyntaxError("Unclosed block; expected '}'.")
            statements.append(self.statement())
        self.expect("}")
        return statements

    def if_statement(self):
        self.expect("if")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        then_body = self.block()
        else_body = []
        if self.check("else"):
            self.advance()
            else_body = self.block()
        return {
            "kind": "if",
            "condition": condition,
            "then": then_body,
            "else": else_body
        }

    def while_statement(self):
        self.expect("while")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        return {
            "kind": "while",
            "condition": condition,
            "body": self.block()
        }

    # Expression precedence: comparisons, addition, multiplication, unary.
    def expression(self):
        return self.comparison()

    def comparison(self):
        node = self.addition()
        while self.current()[1] in ("==", "!=", ">", "<", ">=", "<="):
            op = self.advance()[1]
            right = self.addition()
            node = {"kind": "binary", "op": op, "left": node, "right": right}
        return node

    def addition(self):
        node = self.multiplication()
        while self.current()[1] in ("+", "-"):
            op = self.advance()[1]
            right = self.multiplication()
            node = {"kind": "binary", "op": op, "left": node, "right": right}
        return node

    def multiplication(self):
        node = self.unary()
        while self.current()[1] in ("*", "/", "%"):
            op = self.advance()[1]
            right = self.unary()
            node = {"kind": "binary", "op": op, "left": node, "right": right}
        return node

    def unary(self):
        if self.current()[1] in ("+", "-"):
            op = self.advance()[1]
            return {"kind": "unary", "op": op, "expr": self.unary()}
        return self.primary()

    def primary(self):
        token = self.current()
        if token[0] == "NUMBER":
            self.advance()
            value = float(token[1]) if "." in token[1] else int(token[1])
            return {"kind": "number", "value": value}
        if token[0] == "IDENTIFIER":
            self.advance()
            return {"kind": "variable", "name": token[1]}
        if self.check("("):
            self.advance()
            expr = self.expression()
            self.expect(")")
            return expr
        raise TekraSyntaxError(
            f"Expected a number, variable, or parenthesized expression; found {token[1]!r}."
        )

def parse(tokens):
    return Parser(tokens).parse()
