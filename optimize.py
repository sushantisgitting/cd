"""Optimization utilities for target code generation."""


def optimize_ast(node):
    """Perform AST-level optimization: constant folding and algebraic simplification."""
    from tgtcode import Number, Identifier, BinaryOp

    node_type = node.__class__.__name__

    if node_type == "Number" or node_type == "Identifier":
        return node

    if node_type == "BinaryOp":
        left = optimize_ast(node.left)
        right = optimize_ast(node.right)

        # Constant folding
        left_type = left.__class__.__name__
        right_type = right.__class__.__name__
        if left_type == "Number" and right_type == "Number":
            if node.op == "+":
                return left.__class__(left.value + right.value)
            if node.op == "-":
                return left.__class__(left.value - right.value)
            if node.op == "*":
                return left.__class__(left.value * right.value)
            if node.op == "/":
                if right.value == 0:
                    raise ZeroDivisionError("division by zero in constant expression")
                return left.__class__(left.value // right.value)

        # Algebraic simplifications
        if node.op == "+":
            if left_type == "Number" and left.value == 0:
                return right
            if right_type == "Number" and right.value == 0:
                return left

        if node.op == "-":
            if right_type == "Number" and right.value == 0:
                return left

        if node.op == "*":
            if left_type == "Number":
                if left.value == 0:
                    return left.__class__(0)
                if left.value == 1:
                    return right
            if right_type == "Number":
                if right.value == 0:
                    return right.__class__(0)
                if right.value == 1:
                    return left

        if node.op == "/":
            if right_type == "Number" and right.value == 1:
                return left
            if left_type == "Number" and left.value == 0:
                return left.__class__(0)

        return BinaryOp(node.op, left, right)

    raise TypeError(f"Unsupported node type for optimization: {type(node)}")


def optimize_assembly(lines):
    """Simple peephole optimization on generated assembly for stack-based machine."""
    optimized_stack = []

    def push_value(v):
        optimized_stack.append(("const", v))

    def push_stream(stream):
        optimized_stack.append(("expr", stream))

    def pop_value():
        return optimized_stack.pop()

    def flatten(item):
        if item[0] == "const":
            return [f"PUSH {item[1]}"]
        return list(item[1])

    for line in lines:
        if line.startswith("PUSH "):
            val = int(line.split()[1])
            push_value(val)
            continue

        if line.startswith("LOAD "):
            push_stream([line])
            continue

        if line in {"ADD", "SUB", "MUL", "DIV"}:
            if len(optimized_stack) < 2:
                # malformed or already optimized; keep as is
                optimized_stack.append(("expr", [line]))
                continue

            right = pop_value()
            left = pop_value()

            if left[0] == "const" and right[0] == "const":
                if line == "ADD":
                    push_value(left[1] + right[1])
                    continue
                if line == "SUB":
                    push_value(left[1] - right[1])
                    continue
                if line == "MUL":
                    push_value(left[1] * right[1])
                    continue
                if line == "DIV":
                    if right[1] == 0:
                        raise ZeroDivisionError("division by zero in assembly optimization")
                    push_value(left[1] // right[1])
                    continue

            # algebraic identities with constants
            if line == "ADD":
                if left[0] == "const" and left[1] == 0:
                    push_stream(flatten(right))
                    continue
                if right[0] == "const" and right[1] == 0:
                    push_stream(flatten(left))
                    continue

            if line == "SUB":
                if right[0] == "const" and right[1] == 0:
                    push_stream(flatten(left))
                    continue

            if line == "MUL":
                if (left[0] == "const" and left[1] == 0) or (right[0] == "const" and right[1] == 0):
                    push_value(0)
                    continue
                if left[0] == "const" and left[1] == 1:
                    push_stream(flatten(right))
                    continue
                if right[0] == "const" and right[1] == 1:
                    push_stream(flatten(left))
                    continue

            if line == "DIV":
                if right[0] == "const" and right[1] == 1:
                    push_stream(flatten(left))
                    continue

            merged = []
            merged.extend(flatten(left))
            merged.extend(flatten(right))
            merged.append(line)
            push_stream(merged)
            continue

        # Non-optimized (STORE, etc): flush stack and emit line
        break

    # build final instructions from remaining stack
    optimized_lines = []
    for item in optimized_stack:
        if item[0] == "const":
            optimized_lines.append(f"PUSH {item[1]}")
        else:
            optimized_lines.extend(item[1])

    # preserve trailing lines (STORE and others)
    if len(optimized_lines) < len(lines):
        # find first non-optimized line index
        i = 0
        while i < len(lines) and not lines[i].startswith("STORE"):
            i += 1
        optimized_lines.extend(lines[i:])

    return optimized_lines
