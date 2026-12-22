# this file checks whether the code makes logical sense

from errors import TekraSemanticError

COMPARISONS = {"==", "!=", ">", "<", ">=", "<="}

class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}

    def analyze(self, program):
        self.check_statements(program["statements"])
        return self.symbols

    def check_statements(self, statements):
        for stmt in statements:
            kind = stmt["kind"]
            if kind == "declare":
                name = stmt["name"]
                if name in self.symbols:
                    raise TekraSemanticError(f"Variable {name!r} is already declared.")
                self.symbols[name] = stmt["data_type"]
                if stmt["expr"] is not None:
                    actual = self.expr_type(stmt["expr"])
                    self.check_assignment(self.symbols[name], actual, name)
            elif kind == "assign":
                if stmt["name"] not in self.symbols:
                    raise TekraSemanticError(f"Variable {stmt['name']!r} is not declared.")
                actual = self.expr_type(stmt["expr"])
                self.check_assignment(self.symbols[stmt["name"]], actual, stmt["name"])
            elif kind == "show":
                self.expr_type(stmt["expr"])
            elif kind == "ask":
                if stmt["name"] not in self.symbols:
                    raise TekraSemanticError(f"Variable {stmt['name']!r} is not declared.")
            elif kind == "if":
                if self.expr_type(stmt["condition"]) != "boolean":
                    raise TekraSemanticError("An if condition must be a comparison.")
                self.check_statements(stmt["then"])
                self.check_statements(stmt["else"])
            elif kind == "while":
                if self.expr_type(stmt["condition"]) != "boolean":
                    raise TekraSemanticError("A while condition must be a comparison.")
                self.check_statements(stmt["body"])

    def check_assignment(self, target, source, name):
        if target == "whole" and source == "decimal":
            raise TekraSemanticError(
                f"Cannot assign a decimal value to whole variable {name!r}."
            )

    def expr_type(self, expr):
        kind = expr["kind"]
        if kind == "number":
            return "decimal" if isinstance(expr["value"], float) else "whole"
        if kind == "variable":
            name = expr["name"]
            if name not in self.symbols:
                raise TekraSemanticError(f"Variable {name!r} is not declared.")
            return self.symbols[name]
        if kind == "unary":
            return self.expr_type(expr["expr"])
        if kind == "binary":
            left = self.expr_type(expr["left"])
            right = self.expr_type(expr["right"])
            op = expr["op"]
            if op in COMPARISONS:
                return "boolean"
            if op == "%" and (left != "whole" or right != "whole"):
                raise TekraSemanticError("The modulus operator '%' requires whole values.")
            if op == "/":
                return "decimal"
            return "decimal" if "decimal" in (left, right) else "whole"
        raise TekraSemanticError(f"Unknown expression node: {kind}")

def analyze(program):
    return SemanticAnalyzer().analyze(program)
