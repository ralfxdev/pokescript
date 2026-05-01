"""
PokeScript Parser - Recursive-descent parser
Builds an AST and detects syntactic errors.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any
from lexer import Token, TokenType


# ─────────────────────────────────────────────
#  AST Nodes
# ─────────────────────────────────────────────
@dataclass
class ASTNode:
    node_type: str
    children:  List[Any] = field(default_factory=list)
    value:     Any       = None
    line:      int       = 0
    column:    int       = 0

    def __repr__(self, indent=0):
        pad = "  " * indent
        s = f"{pad}[{self.node_type}]"
        if self.value is not None:
            s += f" = {self.value!r}"
        for c in self.children:
            if isinstance(c, ASTNode):
                s += "\n" + c.__repr__(indent + 1)
            else:
                s += f"\n{'  '*(indent+1)}{c!r}"
        return s


# ─────────────────────────────────────────────
#  Parser error
# ─────────────────────────────────────────────
@dataclass
class ParseError:
    message:     str
    line:        int
    column:      int
    found:       str
    expected:    str
    description: str


# ─────────────────────────────────────────────
#  Parser
# ─────────────────────────────────────────────
class Parser:
    def __init__(self, tokens: List[Token]):
        # Filter out comments
        self.tokens = [t for t in tokens if t.type != TokenType.COMMENT]
        self.pos    = 0
        self.errors: List[ParseError] = []

    # ── helpers ──────────────────────────────
    def _current(self) -> Token:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else self.tokens[-1]

    def _peek(self, offset=1) -> Token:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def _advance(self) -> Token:
        tok = self._current()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def _check(self, *types: TokenType) -> bool:
        return self._current().type in types

    def _match(self, *types: TokenType) -> Optional[Token]:
        if self._check(*types):
            return self._advance()
        return None

    def _expect(self, ttype: TokenType, context: str = "") -> Optional[Token]:
        tok = self._current()
        if tok.type == ttype:
            return self._advance()
        self._add_error(
            f"Expected {ttype.name} but found '{tok.value}'",
            tok.line, tok.column,
            tok.value, ttype.name,
            f"In {context}: missing {ttype.name}" if context else f"Missing {ttype.name}"
        )
        return None

    def _add_error(self, msg, line, col, found, expected, desc):
        self.errors.append(ParseError(msg, line, col, found, expected, desc))

    def _sync(self):
        """Panic-mode recovery: skip to next statement boundary."""
        while not self._check(TokenType.SEMICOLON, TokenType.RBRACE, TokenType.EOF):
            self._advance()
        if self._check(TokenType.SEMICOLON):
            self._advance()

    # ── entry point ──────────────────────────
    def parse(self) -> ASTNode:
        return self._program()

    # ─────────────────────────────────────────
    # Grammar rules  (EBNF)
    # program ::= 'trainer' IDENTIFIER '{' stmt* '}'
    # ─────────────────────────────────────────
    def _program(self) -> ASTNode:
        node = ASTNode("PROGRAM")
        t = self._expect(TokenType.TRAINER, "program declaration")
        if t:
            node.line, node.column = t.line, t.column

        name_tok = self._expect(TokenType.IDENTIFIER, "program name")
        node.value = name_tok.value if name_tok else "<unknown>"

        self._expect(TokenType.LBRACE, "program body opening")
        while not self._check(TokenType.RBRACE, TokenType.EOF):
            stmt = self._statement()
            if stmt:
                node.children.append(stmt)
        self._expect(TokenType.RBRACE, "program body closing")
        return node

    # ─────────────────────────────────────────
    # statement ::= decl_stmt | assign_stmt | if_stmt | while_stmt
    #             | for_stmt | func_decl | return_stmt | break_stmt
    #             | continue_stmt | print_stmt | input_stmt
    #             | expr_stmt
    # ─────────────────────────────────────────
    def _statement(self) -> Optional[ASTNode]:
        tok = self._current()

        try:
            if tok.type in (TokenType.HEAL, TokenType.ITEM, TokenType.BADGE):
                return self._decl_stmt()
            elif tok.type == TokenType.BATTLE:
                return self._if_stmt()
            elif tok.type == TokenType.VICTORY:
                return self._while_stmt()
            elif tok.type == TokenType.RUN:
                return self._for_stmt()
            elif tok.type == TokenType.CATCH:
                return self._func_decl()
            elif tok.type == TokenType.RELEASE:
                return self._return_stmt()
            elif tok.type == TokenType.FAINT:
                return self._break_stmt()
            elif tok.type == TokenType.EVOLVE:
                return self._continue_stmt()
            elif tok.type == TokenType.POKEDEX:
                return self._print_stmt()
            elif tok.type == TokenType.RIVAL:
                return self._input_stmt()
            elif tok.type == TokenType.IDENTIFIER:
                return self._assign_or_call()
            else:
                self._add_error(
                    f"Unexpected token '{tok.value}'",
                    tok.line, tok.column, tok.value, "statement",
                    f"Token '{tok.value}' cannot start a statement"
                )
                self._sync()
                return None
        except Exception as e:
            self._add_error(str(e), tok.line, tok.column, tok.value, "statement", str(e))
            self._sync()
            return None

    # heal/item/badge IDENTIFIER = expr ;
    def _decl_stmt(self) -> ASTNode:
        kw  = self._advance()
        name = self._expect(TokenType.IDENTIFIER, "variable declaration")
        node = ASTNode("DECL", line=kw.line, column=kw.column,
                        value={"type": kw.value, "name": name.value if name else "?"})
        if self._match(TokenType.ASSIGN):
            node.children.append(self._expression())
        self._expect(TokenType.SEMICOLON, f"variable declaration '{node.value['name']}'")
        return node

    # IDENTIFIER = expr ;   or  IDENTIFIER ( args ) ;
    def _assign_or_call(self) -> ASTNode:
        ident = self._advance()
        if self._check(TokenType.ASSIGN):
            self._advance()
            expr = self._expression()
            node = ASTNode("ASSIGN", line=ident.line, column=ident.column, value=ident.value)
            node.children.append(expr)
            self._expect(TokenType.SEMICOLON, f"assignment to '{ident.value}'")
            return node
        elif self._check(TokenType.LPAREN):
            node = self._call_expr(ident)
            self._expect(TokenType.SEMICOLON, f"function call '{ident.value}'")
            return node
        else:
            self._add_error(
                f"Expected '=' or '(' after identifier '{ident.value}'",
                ident.line, ident.column, ident.value, "'=' or '('",
                "Assignment or function call expected"
            )
            self._sync()
            return ASTNode("ERROR", value=ident.value, line=ident.line, column=ident.column)

    # battle ( expr ) { stmt* } [ else { stmt* } ]
    def _if_stmt(self) -> ASTNode:
        kw = self._advance()
        node = ASTNode("IF", line=kw.line, column=kw.column)
        self._expect(TokenType.LPAREN, "battle condition")
        node.children.append(self._expression())
        self._expect(TokenType.RPAREN, "battle condition")
        node.children.append(self._block())
        if self._match(TokenType.ELSE):
            node.children.append(self._block())
        return node

    # victory ( expr ) { stmt* }
    def _while_stmt(self) -> ASTNode:
        kw = self._advance()
        node = ASTNode("WHILE", line=kw.line, column=kw.column)
        self._expect(TokenType.LPAREN, "victory condition")
        node.children.append(self._expression())
        self._expect(TokenType.RPAREN, "victory condition")
        node.children.append(self._block())
        return node

    # run IDENTIFIER in range(expr, expr) { stmt* }
    def _for_stmt(self) -> ASTNode:
        kw    = self._advance()
        node  = ASTNode("FOR", line=kw.line, column=kw.column)
        var   = self._expect(TokenType.IDENTIFIER, "run variable")
        node.value = var.value if var else "?"
        self._expect(TokenType.IN, "run..in")
        self._expect(TokenType.RANGE, "run range")
        self._expect(TokenType.LPAREN, "range arguments")
        node.children.append(self._expression())
        self._expect(TokenType.COMMA, "range arguments")
        node.children.append(self._expression())
        self._expect(TokenType.RPAREN, "range arguments")
        node.children.append(self._block())
        return node

    # catch IDENTIFIER ( params ) { stmt* }
    def _func_decl(self) -> ASTNode:
        kw   = self._advance()
        name = self._expect(TokenType.IDENTIFIER, "function name")
        node = ASTNode("FUNC_DECL", line=kw.line, column=kw.column,
                        value=name.value if name else "?")
        self._expect(TokenType.LPAREN, "function parameters")
        params = ASTNode("PARAMS")
        while not self._check(TokenType.RPAREN, TokenType.EOF):
            p = self._expect(TokenType.IDENTIFIER, "parameter name")
            if p:
                params.children.append(ASTNode("PARAM", value=p.value, line=p.line, column=p.column))
            if not self._match(TokenType.COMMA):
                break
        self._expect(TokenType.RPAREN, "function parameters")
        node.children.append(params)
        node.children.append(self._block())
        return node

    # release [ expr ] ;
    def _return_stmt(self) -> ASTNode:
        kw   = self._advance()
        node = ASTNode("RETURN", line=kw.line, column=kw.column)
        if not self._check(TokenType.SEMICOLON):
            node.children.append(self._expression())
        self._expect(TokenType.SEMICOLON, "release statement")
        return node

    # faint ;
    def _break_stmt(self) -> ASTNode:
        kw = self._advance()
        self._expect(TokenType.SEMICOLON, "faint statement")
        return ASTNode("BREAK", line=kw.line, column=kw.column)

    # evolve ;
    def _continue_stmt(self) -> ASTNode:
        kw = self._advance()
        self._expect(TokenType.SEMICOLON, "evolve statement")
        return ASTNode("CONTINUE", line=kw.line, column=kw.column)

    # pokedex ( expr ) ;
    def _print_stmt(self) -> ASTNode:
        kw   = self._advance()
        node = ASTNode("PRINT", line=kw.line, column=kw.column)
        self._expect(TokenType.LPAREN, "pokedex statement")
        while not self._check(TokenType.RPAREN, TokenType.EOF):
            node.children.append(self._expression())
            if not self._match(TokenType.COMMA):
                break
        self._expect(TokenType.RPAREN, "pokedex statement")
        self._expect(TokenType.SEMICOLON, "pokedex statement")
        return node

    # rival IDENTIFIER ;
    def _input_stmt(self) -> ASTNode:
        kw   = self._advance()
        name = self._expect(TokenType.IDENTIFIER, "rival statement")
        self._expect(TokenType.SEMICOLON, "rival statement")
        return ASTNode("INPUT", value=name.value if name else "?",
                        line=kw.line, column=kw.column)

    # { stmt* }
    def _block(self) -> ASTNode:
        node = ASTNode("BLOCK")
        self._expect(TokenType.LBRACE, "block")
        while not self._check(TokenType.RBRACE, TokenType.EOF):
            s = self._statement()
            if s:
                node.children.append(s)
        self._expect(TokenType.RBRACE, "block")
        return node

    # ─────────────────────────────────────────
    # Expressions  (operator precedence via descent)
    # ─────────────────────────────────────────
    def _expression(self) -> ASTNode:
        return self._or_expr()

    def _or_expr(self) -> ASTNode:
        left = self._and_expr()
        while self._check(TokenType.OR):
            op = self._advance()
            right = self._and_expr()
            node = ASTNode("BINOP", value="or", line=op.line, column=op.column)
            node.children = [left, right]
            left = node
        return left

    def _and_expr(self) -> ASTNode:
        left = self._not_expr()
        while self._check(TokenType.AND):
            op = self._advance()
            right = self._not_expr()
            node = ASTNode("BINOP", value="and", line=op.line, column=op.column)
            node.children = [left, right]
            left = node
        return left

    def _not_expr(self) -> ASTNode:
        if self._check(TokenType.NOT):
            op = self._advance()
            child = self._comparison()
            node = ASTNode("UNOP", value="not", line=op.line, column=op.column)
            node.children = [child]
            return node
        return self._comparison()

    def _comparison(self) -> ASTNode:
        left = self._additive()
        cmp_ops = {
            TokenType.EQ: '==', TokenType.NEQ: '!=',
            TokenType.LT: '<',  TokenType.GT:  '>',
            TokenType.LTE: '<=', TokenType.GTE: '>='
        }
        while self._current().type in cmp_ops:
            op = self._advance()
            right = self._additive()
            node = ASTNode("BINOP", value=cmp_ops[op.type], line=op.line, column=op.column)
            node.children = [left, right]
            left = node
        return left

    def _additive(self) -> ASTNode:
        left = self._multiplicative()
        while self._check(TokenType.PLUS, TokenType.MINUS):
            op = self._advance()
            right = self._multiplicative()
            node = ASTNode("BINOP", value=op.value, line=op.line, column=op.column)
            node.children = [left, right]
            left = node
        return left

    def _multiplicative(self) -> ASTNode:
        left = self._unary()
        while self._check(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self._advance()
            right = self._unary()
            node = ASTNode("BINOP", value=op.value, line=op.line, column=op.column)
            node.children = [left, right]
            left = node
        return left

    def _unary(self) -> ASTNode:
        if self._check(TokenType.MINUS):
            op = self._advance()
            child = self._primary()
            node = ASTNode("UNOP", value="-", line=op.line, column=op.column)
            node.children = [child]
            return node
        return self._primary()

    def _primary(self) -> ASTNode:
        tok = self._current()

        if tok.type == TokenType.NUMBER:
            self._advance()
            return ASTNode("NUMBER", value=tok.value, line=tok.line, column=tok.column)

        if tok.type == TokenType.STRING:
            self._advance()
            return ASTNode("STRING", value=tok.value, line=tok.line, column=tok.column)

        if tok.type in (TokenType.TRUE, TokenType.FALSE):
            self._advance()
            return ASTNode("BOOLEAN", value=tok.value, line=tok.line, column=tok.column)

        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            if self._check(TokenType.LPAREN):
                return self._call_expr(tok)
            return ASTNode("IDENTIFIER", value=tok.value, line=tok.line, column=tok.column)

        if tok.type == TokenType.LPAREN:
            self._advance()
            expr = self._expression()
            self._expect(TokenType.RPAREN, "grouped expression")
            node = ASTNode("GROUP", line=tok.line, column=tok.column)
            node.children = [expr]
            return node

        # Error recovery
        self._add_error(
            f"Unexpected token '{tok.value}' in expression",
            tok.line, tok.column, tok.value, "expression",
            f"Expected a value, identifier, or '(' but got '{tok.value}'"
        )
        self._advance()
        return ASTNode("ERROR", value=tok.value, line=tok.line, column=tok.column)

    def _call_expr(self, ident_tok: Token) -> ASTNode:
        node = ASTNode("CALL", value=ident_tok.value,
                        line=ident_tok.line, column=ident_tok.column)
        self._expect(TokenType.LPAREN, f"call to '{ident_tok.value}'")
        while not self._check(TokenType.RPAREN, TokenType.EOF):
            node.children.append(self._expression())
            if not self._match(TokenType.COMMA):
                break
        self._expect(TokenType.RPAREN, f"call to '{ident_tok.value}'")
        return node
