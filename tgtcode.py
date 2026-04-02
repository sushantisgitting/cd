
import re
import optimize

class ParseError(Exception):
    pass

class ASTNode:
    pass

class Number(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Number({self.value})"

class Identifier(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Identifier({self.name})"

class BinaryOp(ASTNode):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return f"BinaryOp({self.op}, {self.left}, {self.right})"

TOKEN_SPEC = [
    ("NUMBER", r"\d+"),
    ("ID", r"[A-Za-z_][A-Za-z_0-9]*"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("MUL", r"\*"),
    ("DIV", r"/"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("SKIP", r"[ \t]+"),
    ("MISMATCH", r".")
]

Token = tuple

def tokenize(expr):
    pattern = "|".join(f"(?P<{name}>{regex})" for name, regex in TOKEN_SPEC)
    tokens = []
    for mo in re.finditer(pattern, expr):
        kind = mo.lastgroup
        value = mo.group()
        if kind == "NUMBER":
            tokens.append(("NUMBER", int(value)))
        elif kind == "ID":
            tokens.append(("ID", value))
        elif kind in {"PLUS", "MINUS", "MUL", "DIV", "LPAREN", "RPAREN"}:
            tokens.append((kind, value))
        elif kind == "SKIP":
            continue
        else:
            raise ParseError(f"Unexpected token: {value}")
    tokens.append(("EOF", None))
    return tokens

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    @property
    def current(self):
        return self.tokens[self.pos]

    def consume(self, expected_type=None):
        tok = self.current
        if expected_type and tok[0] != expected_type:
            raise ParseError(f"Expected {expected_type} but got {tok}")
        self.pos += 1
        return tok

    def parse(self):
        node = self.parse_E()
        if self.current[0] != "EOF":
            raise ParseError(f"Unexpected trailing token: {self.current}")
        return node

    def parse_E(self):
        node = self.parse_T()
        while self.current[0] in {"PLUS", "MINUS"}:
            op = self.current[0]
            self.consume(op)
            rhs = self.parse_T()
            node = BinaryOp("+" if op == "PLUS" else "-", node, rhs)
        return node

    def parse_T(self):
        node = self.parse_F()
        while self.current[0] in {"MUL", "DIV"}:
            op = self.current[0]
            self.consume(op)
            rhs = self.parse_F()
            node = BinaryOp("*" if op == "MUL" else "/", node, rhs)
        return node

    def parse_F(self):
        tok = self.current
        if tok[0] == "NUMBER":
            self.consume("NUMBER")
            return Number(tok[1])
        elif tok[0] == "ID":
            self.consume("ID")
            return Identifier(tok[1])
        elif tok[0] == "LPAREN":
            self.consume("LPAREN")
            node = self.parse_E()
            self.consume("RPAREN")
            return node
        else:
            raise ParseError(f"Unexpected token in factor: {tok}")


def parse_expression(expr):
    tokens = tokenize(expr)
    p = Parser(tokens)
    return p.parse()


def generate_assembly(node):
    lines = []

    def gen(n):
        if isinstance(n, Number):
            lines.append(f"PUSH {n.value}")
        elif isinstance(n, Identifier):
            lines.append(f"LOAD {n.name}")
        elif isinstance(n, BinaryOp):
            gen(n.left)
            gen(n.right)
            if n.op == "+":
                lines.append("ADD")
            elif n.op == "-":
                lines.append("SUB")
            elif n.op == "*":
                lines.append("MUL")
            elif n.op == "/":
                lines.append("DIV")
            else:
                raise ValueError(f"Unsupported operator: {n.op}")
        else:
            raise ValueError(f"Unknown AST node: {n}")

    gen(node)
    lines.append("STORE result")
    return lines


def compile_to_target(expr):
    ast = parse_expression(expr)
    ast = optimize.optimize_ast(ast)
    code = generate_assembly(ast)
    code = optimize.optimize_assembly(code)
    return code


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate pseudo-assembly from arithmetic expression")
    parser.add_argument("expression", nargs="+", help="Expression in infix form")
    args = parser.parse_args()

    source = " ".join(args.expression)
    try:
        code_lines = compile_to_target(source)
        print(f"; expression: {source}")
        for l in code_lines:
            print(l)
    except ParseError as e:
        print("Error:", e)
        raise
