#!/usr/bin/env python3
"""
PokeScript Test Suite
Runs all valid and invalid test programs and reports results.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from lexer import Lexer
from parser import Parser
from display import (
    banner, section, show_tokens, show_symbols,
    show_lexer_errors, show_parser_errors,
    show_ast_section, show_summary,
    RED, GREEN, YELLOW, CYAN, WHITE, MAGENTA, DIM, RESET, table
)
from colorama import Style

VALID_DIR   = os.path.join(os.path.dirname(__file__), "tests", "valid")
INVALID_DIR = os.path.join(os.path.dirname(__file__), "tests", "invalid")


def run_file(filepath: str, expect_success: bool) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    lexer   = Lexer(source)
    tokens  = lexer.tokenize()
    parser  = Parser(tokens)
    ast     = parser.parse()

    lex_errs   = len(lexer.errors)
    parse_errs = len(parser.errors)
    success    = lex_errs == 0 and parse_errs == 0

    return {
        "file":         os.path.basename(filepath),
        "tokens":       tokens,
        "symbols":      lexer.symbols,
        "ast":          ast,
        "lex_errors":   lexer.errors,
        "parse_errors": parser.errors,
        "success":      success,
        "expected":     expect_success,
        "pass":         success == expect_success,
        "source":       source,
    }


def print_file_detail(result: dict):
    name = result["file"]
    status = GREEN + "✔ PASS" if result["pass"] else RED + "✖ FAIL"
    exp    = "valid" if result["expected"] else "invalid"

    print(CYAN + f"\n  ┌{'─'*58}┐")
    print(CYAN + f"  │  {YELLOW}{name:<30}{CYAN} Expected: {WHITE}{exp:<7}{status}{CYAN}  │")
    print(CYAN + f"  └{'─'*58}┘")

    # Show tokens
    tok_count = len([t for t in result["tokens"] if t.type.name not in ("EOF", "COMMENT")])
    print(DIM + f"     Tokens: {tok_count}   "
               + f"Symbols: {len(result['symbols'])}   "
               + f"Lex errors: {len(result['lex_errors'])}   "
               + f"Parse errors: {len(result['parse_errors'])}")

    # Show errors if any
    if result["lex_errors"]:
        print(RED + "     Lexical errors:")
        for e in result["lex_errors"]:
            print(RED + f"       L{e.line}:C{e.column}  {e.message}")

    if result["parse_errors"]:
        print(RED + "     Syntax errors:")
        for e in result["parse_errors"]:
            print(RED + f"       L{e.line}:C{e.column}  {e.message} (expected: {e.expected})")

    if result["pass"] and not result["lex_errors"] and not result["parse_errors"]:
        print(GREEN + "     No errors — compilation successful!")


def main():
    banner()
    section("🧪 POKESCRIPT TEST SUITE", MAGENTA)

    results = []

    # Valid tests
    print(GREEN + "\n  ── VALID PROGRAMS (expected: no errors) ──\n")
    for fname in sorted(os.listdir(VALID_DIR)):
        if fname.endswith(".ps"):
            r = run_file(os.path.join(VALID_DIR, fname), expect_success=True)
            results.append(r)
            print_file_detail(r)

    # Invalid tests
    print(RED + "\n  ── INVALID PROGRAMS (expected: errors) ──\n")
    for fname in sorted(os.listdir(INVALID_DIR)):
        if fname.endswith(".ps"):
            r = run_file(os.path.join(INVALID_DIR, fname), expect_success=False)
            results.append(r)
            print_file_detail(r)

    # Summary table
    section("📊 TEST RESULTS SUMMARY", CYAN)
    rows = []
    passed = 0
    for r in results:
        status = GREEN + "PASS ✔" if r["pass"] else RED + "FAIL ✖"
        exp    = "valid" if r["expected"] else "invalid"
        got    = "valid" if r["success"] else "invalid"
        lex_e  = str(len(r["lex_errors"]))
        par_e  = str(len(r["parse_errors"]))
        rows.append([r["file"], exp, got, lex_e, par_e, status])
        if r["pass"]:
            passed += 1

    table(
        ["FILE", "EXPECTED", "GOT", "LEX ERR", "SYN ERR", "RESULT"],
        rows,
        title=" TEST RESULTS ",
        col_colors=[CYAN, YELLOW, WHITE, RED, RED, GREEN]
    )

    total = len(results)
    print()
    if passed == total:
        print(GREEN + f"  🏆  ALL {total}/{total} TESTS PASSED — Champion-level code!")
    else:
        print(YELLOW + f"  ⚠️   {passed}/{total} tests passed — Keep training!")
    print()


if __name__ == "__main__":
    main()
