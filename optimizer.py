# This file improves the generated code

def optimize(instructions):
    """Run constant folding and algebraic simplification."""
    return simplify_algebra(fold_constants(instructions))

def fold_constants(instructions):
    constants = {}
    output = []
    operations = {
        "+": lambda x, y: x + y, "-": lambda x, y: x - y,
        "*": lambda x, y: x * y, "/": lambda x, y: x / y,
        "%": lambda x, y: x % y, "==": lambda x, y: x == y,
        "!=": lambda x, y: x != y, ">": lambda x, y: x > y,
        "<": lambda x, y: x < y, ">=": lambda x, y: x >= y,
        "<=": lambda x, y: x <= y,
    }
    for ins in instructions:
        op = ins[0]
        if op == "CONST":
            _, value, _, dest = ins
            constants[dest] = value
            output.append(ins)
        elif op == "MOVE":
            _, source, _, dest = ins
            value = constants.get(source, source)
            if isinstance(value, (int, float, bool)):
                output.append(("CONST", value, None, dest))
                constants[dest] = value
            else:
                output.append(("MOVE", value, None, dest))
                constants.pop(dest, None)
        elif op == "UNARY":
            _, operator, operand, dest = ins
            value = constants.get(operand, operand)
            if isinstance(value, (int, float)):
                folded = value if operator == "+" else -value
                output.append(("CONST", folded, None, dest))
                constants[dest] = folded
            else:
                output.append(("UNARY", operator, value, dest))
                constants.pop(dest, None)
        elif op == "BINOP":
            _, operator, left, right, dest = ins
            lhs, rhs = constants.get(left, left), constants.get(right, right)
            if isinstance(lhs, (int, float)) and isinstance(rhs, (int, float)):
                try:
                    value = operations[operator](lhs, rhs)
                    output.append(("CONST", value, None, dest))
                    constants[dest] = value
                    continue
                except (ZeroDivisionError, KeyError):
                    pass
            output.append(("BINOP", operator, lhs, rhs, dest))
            constants.pop(dest, None)
        elif op == "READ":
            constants.pop(ins[1], None)
            output.append(ins)
        elif op in ("LABEL", "GOTO", "IF_FALSE"):
            output.append(ins)
            # Never carry compile-time assumptions across a control-flow boundary.
            constants.clear()
        else:
            output.append(ins)
    return output

def simplify_algebra(instructions):
    """Apply safe identities such as x + 0, x * 1, and x * 0."""
    output = []
    for ins in instructions:
        if ins[0] != "BINOP":
            output.append(ins)
            continue
        _, op, left, right, dest = ins
        replacement = None
        if op == "+" and right == 0: replacement = left
        elif op == "+" and left == 0: replacement = right
        elif op == "-" and right == 0: replacement = left
        elif op == "*" and right == 1: replacement = left
        elif op == "*" and left == 1: replacement = right
        elif op == "*" and (right == 0 or left == 0): replacement = 0
        elif op == "/" and right == 1: replacement = left
        if replacement is None:
            output.append(ins)
        elif isinstance(replacement, (int, float, bool)):
            output.append(("CONST", replacement, None, dest))
        else:
            output.append(("MOVE", replacement, None, dest))
    return output
