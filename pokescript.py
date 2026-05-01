#!/usr/bin/env python3
"""
PokeScript Compiler — Entry Point
Pokemon themed mini-language
Universidad Mariano Gálvez — Compiladores 2026
"""

import sys
import os
import argparse

# Ensure src is in path when running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from lexer import Lexer
from parser import Parser
from display import (
    banner, section, show_tokens, show_symbols,
    show_lexer_errors, show_parser_errors,
    show_ast_section, show_summary,
    GREEN, RED, CYAN, YELLOW, WHITE, DIM, RESET
)


def compile_source(source: str, filename: str = "<stdin>",
                   show_tokens_flag=True,
                   show_symbols_flag=True,
                   show_ast_flag=True,
                   verbose=True) -> dict:
    """
    Run the full compilation pipeline on `source`.
    Returns a dict with tokens, symbols, AST, errors.
    """
    if verbose:
        banner()
        print(CYAN + f"  📄  File: {filename}")
        print(DIM  + f"  {'─'*58}")

    # ── Lexical Analysis ─────────────────────
    lexer  = Lexer(source)
    tokens = lexer.tokenize()

    if verbose:
        section("📡 LEXICAL ANALYSIS", CYAN)
        if show_tokens_flag:
            show_tokens(tokens)
        show_lexer_errors(lexer.errors)
        if show_symbols_flag:
            show_symbols(lexer.symbols)

    # ── Syntactic Analysis ───────────────────
    parser = Parser(tokens)
    ast    = parser.parse()

    if verbose:
        section("🔍 SYNTACTIC ANALYSIS", CYAN)
        if show_ast_flag:
            show_ast_section(ast)
        show_parser_errors(parser.errors)

    # ── Summary ──────────────────────────────
    if verbose:
        show_summary(len(lexer.errors), len(parser.errors))

    return {
        "tokens":       tokens,
        "symbols":      lexer.symbols,
        "ast":          ast,
        "lex_errors":   lexer.errors,
        "parse_errors": parser.errors,
        "success":      len(lexer.errors) == 0 and len(parser.errors) == 0,
    }


def main():
    parser = argparse.ArgumentParser(
        prog="pokescript",
        description="🎮 PokeScript Compiler — Pokemon Gen1 themed language"
    )
    parser.add_argument("file", nargs="?", help="Source file (.ps) to compile")
    parser.add_argument("--no-tokens",  action="store_true", help="Hide token stream")
    parser.add_argument("--no-symbols", action="store_true", help="Hide symbol table")
    parser.add_argument("--no-ast",     action="store_true", help="Hide AST")
    parser.add_argument("--quiet",      action="store_true", help="Only show errors")
    args = parser.parse_args()

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                source = f.read()
            filename = args.file
        except FileNotFoundError:
            print(RED + f"  ❌  File not found: {args.file}")
            sys.exit(1)
    else:
        # Interactive / REPL mode
        banner()
        print(CYAN + "  Interactive Mode — type your PokeScript program.")
        print(CYAN + "  Enter an empty line to compile, or Ctrl+C to quit.")
        print()
        lines = []
        try:
            while True:
                line = input(GREEN + "  pokescript> " + RESET)
                if line == "" and lines:
                    break
                lines.append(line)
        except (KeyboardInterrupt, EOFError):
            print()
            sys.exit(0)
        source   = "\n".join(lines)
        filename = "<interactive>"

    result = compile_source(
        source, filename,
        show_tokens_flag  = not args.no_tokens and not args.quiet,
        show_symbols_flag = not args.no_symbols and not args.quiet,
        show_ast_flag     = not args.no_ast and not args.quiet,
        verbose           = True,
    )

    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
