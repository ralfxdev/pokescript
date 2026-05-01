"""
PokeScript Display - Terminal output with colors and structured tables
Uses colorama for cross-platform ANSI color support.
"""

import os
import sys
from colorama import init, Fore, Back, Style

init(autoreset=True)   # Initialize colorama

# ─────────────────────────────────────────────
#  Color palette (Pokemon themed)
# ─────────────────────────────────────────────
RED     = Fore.RED    + Style.BRIGHT
YELLOW  = Fore.YELLOW + Style.BRIGHT
GREEN   = Fore.GREEN  + Style.BRIGHT
CYAN    = Fore.CYAN   + Style.BRIGHT
BLUE    = Fore.BLUE   + Style.BRIGHT
MAGENTA = Fore.MAGENTA + Style.BRIGHT
WHITE   = Fore.WHITE  + Style.BRIGHT
DIM     = Style.DIM
RESET   = Style.RESET_ALL

# ─────────────────────────────────────────────
#  Banner
# ─────────────────────────────────────────────

def banner():
    print()
    print(GREEN + "  ██████╗  ██████╗ ██╗  ██╗███████╗    ███████╗ ██████╗██████╗ ██╗██████╗ ████████╗")
    print(GREEN + "  ██╔══██╗██╔═══██╗██║ ██╔╝██╔════╝    ██╔════╝██╔════╝██╔══██╗██║██╔══██╗╚══██╔══╝")
    print(YELLOW + "  ██████╔╝██║   ██║█████╔╝ █████╗      ███████╗██║     ██████╔╝██║██████╔╝   ██║   ")
    print(YELLOW + "  ██╔═══╝ ██║   ██║██╔═██╗ ██╔══╝      ╚════██║██║     ██╔══██╗██║██╔═══╝    ██║   ")
    print(RED + "  ██║     ╚██████╔╝██║  ██╗███████╗    ███████║╚██████╗██║  ██║██║██║        ██║   ")
    print(RED + "  ╚═╝      ╚═════╝ ╚═╝  ╚═╝╚══════╝    ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝╚═╝        ╚═╝   ")
    print()
    print(CYAN + "  A Pokemon Inspired Programming Language")
    print(CYAN + "  Universidad Mariano Gálvez — Compiladores 2026")
    print(WHITE + "  " + "─" * 75)
    print()


# ─────────────────────────────────────────────
#  Box / Section headers
# ─────────────────────────────────────────────
def section(title: str, color=CYAN):
    width = 60
    bar = "═" * width
    print()
    print(color + f"  ╔{bar}╗")
    title_padded = title.center(width)
    print(color + f"  ║{title_padded}║")
    print(color + f"  ╚{bar}╝")
    print()


def subsection(title: str, color=YELLOW):
    print(color + f"  ┌─ {title} " + "─" * max(0, 55 - len(title)) + "┐")


def subsection_end(color=YELLOW):
    print(color + "  └" + "─" * 59 + "┘")


# ─────────────────────────────────────────────
#  Table renderer
# ─────────────────────────────────────────────
def table(headers: list, rows: list, title: str = "", col_colors: list = None):
    """Render an ASCII table with optional column colors."""
    # Calculate column widths
    col_w = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_w):
                col_w[i] = max(col_w[i], len(str(cell)))

    pad = 2
    col_w = [w + pad for w in col_w]
    total = sum(col_w) + len(col_w) + 1

    if title:
        print(CYAN + f"\n  ┌{'─'*(total-2)}┐")
        print(CYAN + f"  │{title.center(total-2)}│")

    # Header row
    top = "  ┌" + "┬".join("─" * w for w in col_w) + "┐" if not title else \
          "  ├" + "┼".join("─" * w for w in col_w) + "┤"
    print(CYAN + top)

    header_row = "  │"
    for i, (h, w) in enumerate(zip(headers, col_w)):
        cell = h.center(w)
        header_row += YELLOW + Style.BRIGHT + cell + CYAN + "│"
    print(header_row)

    print(CYAN + "  ├" + "┼".join("─" * w for w in col_w) + "┤")

    # Data rows
    for r_idx, row in enumerate(rows):
        line = "  │"
        for i, (cell, w) in enumerate(zip(row, col_w)):
            cell_str = str(cell)
            if len(cell_str) > w - 1:
                cell_str = cell_str[:w-4] + "..."
            padded = f" {cell_str:<{w-1}}"
            color = WHITE
            if col_colors and i < len(col_colors):
                color = col_colors[i]
            line += color + padded + CYAN + "│"
        print(line)

    print(CYAN + "  └" + "┴".join("─" * w for w in col_w) + "┘")


# ─────────────────────────────────────────────
#  Token display
# ─────────────────────────────────────────────
def show_tokens(tokens):
    section("⚡ LEXER — TOKEN STREAM", CYAN)
    rows = []
    for t in tokens:
        if t.type.name == "EOF":
            continue
        if t.type.name == "COMMENT":
            color_mark = "💬"
        elif t.type.name in ("NUMBER", "STRING", "BOOLEAN"):
            color_mark = "📦"
        elif t.type.name == "IDENTIFIER":
            color_mark = "🔤"
        elif t.type.name == "ERROR":
            color_mark = "❌"
        else:
            color_mark = "🔑"
        rows.append([color_mark, t.type.name, repr(t.value), str(t.line), str(t.column)])

    table(
        ["", "TYPE", "VALUE", "LINE", "COL"],
        rows,
        title=" TOKEN STREAM ",
        col_colors=[WHITE, CYAN, GREEN, MAGENTA, MAGENTA]
    )
    print(GREEN + f"\n  ✔  {len(rows)} token(s) identified")


# ─────────────────────────────────────────────
#  Symbol table display
# ─────────────────────────────────────────────
def show_symbols(symbols: dict):
    section("📖 SYMBOL TABLE", CYAN)
    if not symbols:
        print(DIM + "  (no identifiers found)")
        return
    rows = []
    for name, info in symbols.items():
        tok = info["token"]
        rows.append([name, info.get("type", "identifier"),
                     str(info.get("value", "—")),
                     str(tok.line), str(tok.column)])
    table(
        ["NAME", "KIND", "VALUE", "LINE", "COL"],
        rows,
        title=" SYMBOL TABLE ",
        col_colors=[GREEN, YELLOW, WHITE, MAGENTA, MAGENTA]
    )


# ─────────────────────────────────────────────
#  Error table display
# ─────────────────────────────────────────────
def show_lexer_errors(errors):
    if not errors:
        print(GREEN + "\n  ✔  No lexical errors found. Gotta catch 'em all!")
        return
    section("💥 LEXER ERRORS", RED)
    rows = []
    for e in errors:
        rows.append([str(e.line), str(e.column), repr(e.char), e.message, e.description])
    table(
        ["LINE", "COL", "CHAR", "ERROR", "DESCRIPTION"],
        rows,
        title=" LEXICAL ERROR TABLE ",
        col_colors=[MAGENTA, MAGENTA, RED, RED, YELLOW]
    )


def show_parser_errors(errors):
    if not errors:
        print(GREEN + "\n  ✔  No syntax errors found. The Pokemon obeyed!")
        return
    section("💥 PARSER ERRORS", RED)
    rows = []
    for e in errors:
        rows.append([str(e.line), str(e.column), repr(e.found), repr(e.expected), e.description])
    table(
        ["LINE", "COL", "FOUND", "EXPECTED", "DESCRIPTION"],
        rows,
        title=" SYNTAX ERROR TABLE ",
        col_colors=[MAGENTA, MAGENTA, RED, GREEN, YELLOW]
    )


# ─────────────────────────────────────────────
#  AST display (tree)
# ─────────────────────────────────────────────
def show_ast(node, indent=0, last=True, prefix=""):
    """Print a pretty AST tree."""
    connector = "└─ " if last else "├─ "
    branch    = "   " if last else "│  "

    label = CYAN + node.node_type + RESET
    if node.value is not None:
        label += " " + GREEN + str(node.value) + RESET
    if node.line:
        label += " " + DIM + f"(L{node.line})" + RESET

    print("  " + prefix + connector + label)

    children = [c for c in node.children if hasattr(c, 'node_type')]
    for i, child in enumerate(children):
        is_last = (i == len(children) - 1)
        show_ast(child, indent + 1, is_last, prefix + branch)


def show_ast_section(root):
    section("🌳 SYNTAX TREE (AST)", GREEN)
    show_ast(root)
    print()


# ─────────────────────────────────────────────
#  Result summary
# ─────────────────────────────────────────────
def show_summary(lex_errors: int, parse_errors: int):
    print()
    print(WHITE + "  " + "═" * 60)
    total = lex_errors + parse_errors
    if total == 0:
        print(GREEN + "  🏆  COMPILATION SUCCESSFUL — Your Pokemon is ready to battle!")
    else:
        print(RED + f"  ❌  COMPILATION FAILED — {lex_errors} lexical, {parse_errors} syntactic error(s)")
    print(WHITE + "  " + "═" * 60)
    print()
