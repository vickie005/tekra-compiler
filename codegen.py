# this file generates target assembly code

import json

def generate_assembly(instructions):
    """Generate readable TEKRA VM assembly from the intermediate code."""
    lines = ["; TEKRA virtual-machine assembly"]
    for ins in instructions:
        if len(ins) == 5 and ins[0] == "BINOP":
            _, op, left, right, dest = ins
            lines.extend(load_operand(left))
            lines.extend(load_operand(right))
            vm_op = {
                "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV",
                "%": "MOD", "==": "EQ", "!=": "NE", ">": "GT",
                "<": "LT", ">=": "GE", "<=": "LE"
            }[op]
            lines.extend([vm_op, f"STORE {dest}"])
            continue

        op, a, b, result = ins
        if op == "CONST":
            lines.extend([f"PUSH {json.dumps(a)}", f"STORE {result}"])
        elif op == "MOVE":
            lines.extend(load_operand(a))
            lines.append(f"STORE {result}")
        elif op == "UNARY":
            lines.extend(load_operand(b))
            if a == "-":
                lines.append("NEG")
            lines.append(f"STORE {result}")
        elif op == "PRINT":
            lines.extend(load_operand(a))
            lines.append("PRINT")
        elif op == "READ":
            lines.append(f"READ {a}")
        elif op == "IF_FALSE":
            lines.extend(load_operand(a))
            lines.append(f"JUMP_IF_FALSE {b}")
        elif op == "GOTO":
            lines.append(f"JUMP {a}")
        elif op == "LABEL":
            lines.append(f"{a}:")
    lines.append("HALT")
    return "\n".join(lines) + "\n"

def load_operand(value):
    if isinstance(value, (int, float, bool)):
        return [f"PUSH {json.dumps(value)}"]
    return [f"LOAD {value}"]
