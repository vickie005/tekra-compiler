# This file generates intermediate code (TAC)

class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def temp(self):
        self.temp_count += 1
        return f"_t{self.temp_count}"

    def label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, program):
        self.statements(program["statements"])
        return self.instructions

    def emit(self, op, a=None, b=None, result=None):
        self.instructions.append((op, a, b, result))

    def statements(self, statements):
        for stmt in statements:
            kind = stmt["kind"]
            if kind == "declare":
                if stmt["expr"] is not None:
                    value = self.expression(stmt["expr"])
                    self.emit("MOVE", value, None, stmt["name"])
            elif kind == "assign":
                value = self.expression(stmt["expr"])
                self.emit("MOVE", value, None, stmt["name"])
            elif kind == "show":
                value = self.expression(stmt["expr"])
                self.emit("PRINT", value)
            elif kind == "ask":
                self.emit("READ", stmt["name"])
            elif kind == "if":
                otherwise = self.label()
                end = self.label()
                condition = self.expression(stmt["condition"])
                self.emit("IF_FALSE", condition, otherwise)
                self.statements(stmt["then"])
                if stmt["else"]:
                    self.emit("GOTO", end)
                self.emit("LABEL", otherwise)
                if stmt["else"]:
                    self.statements(stmt["else"])
                    self.emit("LABEL", end)
            elif kind == "while":
                start = self.label()
                end = self.label()
                self.emit("LABEL", start)
                condition = self.expression(stmt["condition"])
                self.emit("IF_FALSE", condition, end)
                self.statements(stmt["body"])
                self.emit("GOTO", start)
                self.emit("LABEL", end)

    def expression(self, expr):
        kind = expr["kind"]
        if kind == "number":
            result = self.temp()
            self.emit("CONST", expr["value"], None, result)
            return result
        if kind == "variable":
            return expr["name"]
        if kind == "unary":
            value = self.expression(expr["expr"])
            result = self.temp()
            self.emit("UNARY", expr["op"], value, result)
            return result
        if kind == "binary":
            left = self.expression(expr["left"])
            right = self.expression(expr["right"])
            result = self.temp()
            self.instructions.append(("BINOP", expr["op"], left, right, result))
            return result
        raise ValueError(f"Unknown expression: {kind}")

def generate_ir(program):
    return IRGenerator().generate(program)

def format_ir(instructions):
    lines = []
    for ins in instructions:
        op = ins[0]
        if op == "BINOP":
            _, operator, left, right, dest = ins
            lines.append(f"{dest} = {left} {operator} {right}")
        elif op == "CONST":
            _, value, _, dest = ins
            lines.append(f"{dest} = {value}")
        elif op == "MOVE":
            _, source, _, dest = ins
            lines.append(f"{dest} = {source}")
        elif op == "UNARY":
            _, operator, operand, dest = ins
            lines.append(f"{dest} = {operator}{operand}")
        elif op == "PRINT":
            lines.append(f"PRINT {ins[1]}")
        elif op == "READ":
            lines.append(f"READ {ins[1]}")
        elif op == "IF_FALSE":
            lines.append(f"IF_FALSE {ins[1]} GOTO {ins[2]}")
        elif op == "GOTO":
            lines.append(f"GOTO {ins[1]}")
        elif op == "LABEL":
            lines.append(f"{ins[1]}:")
    return "\n".join(lines)
