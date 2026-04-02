#!/usr/bin/env python3
"""Mini compiler with clearly separated phases.

Phases:
  1. lex     - tokenize input source
  2. parse   - build AST from token stream
  3. semantic - run simple semantic checks (no-op for now)
  4. optimize - apply AST-level and assembly-level optimization
  5. codegen - generate pseudo-assembly
  6. emit    - print final code
"""

import argparse
from typing import List, Tuple

import tgtcode
import optimize

Token = Tuple[str, object]


def lex(source: str) -> List[Token]:
    # reuse existing tokenizer in tgtcode
    return tgtcode.tokenize(source)


def parse(tokens: List[Token]):
    # parser in tgtcode expects full expression string; but we can use parse_expression directly
    # as token stream from lex.
    parser = tgtcode.Parser(tokens)
    ast = parser.parse()
    return ast


def semantic(ast):
    # placeholder for semantic checks (type checks, name resolution, etc.)
    # in this tiny language, no symbol table or types are needed.
    return ast


def optimize_ast(ast):
    return optimize.optimize_ast(ast)


def codegen(ast):
    return tgtcode.generate_assembly(ast)


def optimize_asm(asm_lines):
    return optimize.optimize_assembly(asm_lines)


def emit(asm_lines):
    for line in asm_lines:
        print(line)


def compile_source(source: str, enable_optimize: bool = True) -> List[str]:
    print("-- phase 1: lex")
    tokens = lex(source)
    print(tokens)

    print("-- phase 2: parse")
    ast = parse(tokens)
    print(ast)

    print("-- phase 3: semantic")
    ast = semantic(ast)
    print(ast)

    if enable_optimize:
        print("-- phase 4: optimize ast")
        ast = optimize_ast(ast)
        print(ast)

    print("-- phase 5: codegen")
    asm = codegen(ast)
    if enable_optimize:
        print("-- phase 6: optimize asm")
        asm = optimize_asm(asm)

    return asm


def main():
    parser = argparse.ArgumentParser(description="Mini compiler with compilation phases")
    parser.add_argument("expression", nargs="+", help="Expression to compile")
    parser.add_argument("--no-opt", action="store_true", help="Disable optimization phases")
    args = parser.parse_args()

    source = " ".join(args.expression)
    try:
        asm = compile_source(source, enable_optimize=not args.no_opt)
        print("-- final output")
        emit(asm)
    except Exception as e:
        print("Compilation failed:", e)
        raise


if __name__ == "__main__":
    main()
