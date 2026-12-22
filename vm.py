import json

class TekraVM:
    def __init__(self, assembly, input_values=None):
        self.lines = [
            line.strip() for line in assembly.splitlines()
            if line.strip() and not line.strip().startswith(";")
        ]
        self.variables = {}
        self.stack = []
        self.input_values = list(input_values or [])
        self.output = []
        self.labels = {}
        for index, line in enumerate(self.lines):
            if line.endswith(":"):
                self.labels[line[:-1]] = index

    def run(self):
        pc = 0
        while pc < len(self.lines):
            parts = self.lines[pc].split(maxsplit=1)
            op = parts[0]
            arg = parts[1] if len(parts) > 1 else None

            if op.endswith(":"):
                pc += 1
                continue
            if op == "PUSH":
                self.stack.append(json.loads(arg))
            elif op == "LOAD":
                if arg not in self.variables:
                    raise RuntimeError(f"VM: variable {arg!r} has no value")
                self.stack.append(self.variables[arg])
            elif op == "STORE":
                self.variables[arg] = self.stack.pop()
            elif op in ("ADD", "SUB", "MUL", "DIV", "MOD",
                        "EQ", "NE", "GT", "LT", "GE", "LE"):
                right = self.stack.pop()
                left = self.stack.pop()
                result = {
                    "ADD": lambda: left + right,
                    "SUB": lambda: left - right,
                    "MUL": lambda: left * right,
                    "DIV": lambda: left / right,
                    "MOD": lambda: left % right,
                    "EQ": lambda: left == right,
                    "NE": lambda: left != right,
                    "GT": lambda: left > right,
                    "LT": lambda: left < right,
                    "GE": lambda: left >= right,
                    "LE": lambda: left <= right,
                }[op]()
                self.stack.append(result)
            elif op == "NEG":
                self.stack.append(-self.stack.pop())
            elif op == "PRINT":
                self.output.append(str(self.stack.pop()))
            elif op == "READ":
                if not self.input_values:
                    raise RuntimeError(f"VM: no input supplied for {arg!r}")
                raw = self.input_values.pop(0)
                if isinstance(raw, str):
                    try:
                        raw = float(raw) if "." in raw else int(raw)
                    except ValueError:
                        pass
                self.variables[arg] = raw
            elif op == "JUMP":
                pc = self.labels[arg]
            elif op == "JUMP_IF_FALSE":
                condition = self.stack.pop()
                if not condition:
                    pc = self.labels[arg]
                else:
                    pc += 1
                continue
            elif op == "HALT":
                break
            else:
                raise RuntimeError(f"VM: unknown instruction {op!r}")
            pc += 1
        return self.output

def run_assembly(assembly, input_values=None):
    return TekraVM(assembly, input_values).run()
