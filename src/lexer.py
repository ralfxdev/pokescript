"""
PokeScript Lexer - Tokenizer for the PokeScript language
Pokemon themed mini-language compiler
"""

import re
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional


# ─────────────────────────────────────────────
#  Token Types
# ─────────────────────────────────────────────
class TokenType(Enum):
    # Keywords (Pokemon themed)
    TRAINER     = auto()   # program entry / main block
    HEAL        = auto()   # variable declaration (int)
    ITEM        = auto()   # string variable declaration
    BADGE       = auto()   # boolean variable declaration
    BATTLE      = auto()   # if
    ELSE        = auto()   # else
    VICTORY     = auto()   # while loop
    RUN         = auto()   # for loop
    CATCH       = auto()   # function declaration
    RELEASE     = auto()   # return
    FAINT       = auto()   # break
    EVOLVE      = auto()   # continue
    POKEDEX     = auto()   # print / output
    RIVAL       = auto()   # input
    TRUE        = auto()   # true
    FALSE       = auto()   # false
    AND         = auto()   # logical and
    OR          = auto()   # logical or
    NOT         = auto()   # logical not
    IN          = auto()   # in (for range)
    RANGE       = auto()   # range keyword

    # Literals
    NUMBER      = auto()
    STRING      = auto()
    BOOLEAN     = auto()
    IDENTIFIER  = auto()

    # Operators
    PLUS        = auto()   # +
    MINUS       = auto()   # -
    STAR        = auto()   # *
    SLASH       = auto()   # /
    PERCENT     = auto()   # %
    EQ          = auto()   # ==
    NEQ         = auto()   # !=
    LT          = auto()   # <
    GT          = auto()   # >
    LTE         = auto()   # <=
    GTE         = auto()   # >=
    ASSIGN      = auto()   # =

    # Delimiters
    LPAREN      = auto()   # (
    RPAREN      = auto()   # )
    LBRACE      = auto()   # {
    RBRACE      = auto()   # }
    LBRACKET    = auto()   # [
    RBRACKET    = auto()   # ]
    SEMICOLON   = auto()   # ;
    COLON       = auto()   # :
    COMMA       = auto()   # ,
    ARROW       = auto()   # ->
    DOT         = auto()   # .

    # Special
    COMMENT     = auto()
    EOF         = auto()
    ERROR       = auto()


# ─────────────────────────────────────────────
#  Reserved words map
# ─────────────────────────────────────────────
KEYWORDS: dict[str, TokenType] = {
    "trainer":  TokenType.TRAINER,
    "heal":     TokenType.HEAL,
    "item":     TokenType.ITEM,
    "badge":    TokenType.BADGE,
    "battle":   TokenType.BATTLE,
    "else":     TokenType.ELSE,
    "victory":  TokenType.VICTORY,
    "run":      TokenType.RUN,
    "catch":    TokenType.CATCH,
    "release":  TokenType.RELEASE,
    "faint":    TokenType.FAINT,
    "evolve":   TokenType.EVOLVE,
    "pokedex":  TokenType.POKEDEX,
    "rival":    TokenType.RIVAL,
    "true":     TokenType.TRUE,
    "false":    TokenType.FALSE,
    "and":      TokenType.AND,
    "or":       TokenType.OR,
    "not":      TokenType.NOT,
    "in":       TokenType.IN,
    "range":    TokenType.RANGE,
}


# ─────────────────────────────────────────────
#  Token dataclass
# ─────────────────────────────────────────────
@dataclass
class Token:
    type:    TokenType
    value:   str
    line:    int
    column:  int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.column})"


# ─────────────────────────────────────────────
#  Lexer error
# ─────────────────────────────────────────────
@dataclass
class LexerError:
    message:     str
    line:        int
    column:      int
    char:        str
    description: str


# ─────────────────────────────────────────────
#  Lexer
# ─────────────────────────────────────────────
class Lexer:
    def __init__(self, source: str):
        self.source  = source
        self.pos     = 0
        self.line    = 1
        self.column  = 1
        self.tokens: List[Token] = []
        self.errors: List[LexerError] = []
        self.symbols: dict = {}          # symbol table: name -> Token

    # ── helpers ──────────────────────────────
    def _current(self) -> Optional[str]:
        return self.source[self.pos] if self.pos < len(self.source) else None

    def _peek(self, offset=1) -> Optional[str]:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else None

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line  += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _add_token(self, ttype: TokenType, value: str, line: int, col: int):
        tok = Token(ttype, value, line, col)
        self.tokens.append(tok)
        # Add identifiers and numbers to symbol table
        if ttype == TokenType.IDENTIFIER and value not in self.symbols:
            self.symbols[value] = {"token": tok, "type": "identifier", "value": None}
        return tok

    def _add_error(self, msg: str, line: int, col: int, char: str, desc: str):
        self.errors.append(LexerError(msg, line, col, char, desc))

    # ── main scan ────────────────────────────
    def tokenize(self) -> List[Token]:
        while self.pos < len(self.source):
            ch = self._current()
            line, col = self.line, self.column

            # Whitespace
            if ch in (' ', '\t', '\r', '\n'):
                self._advance()
                continue

            # Single-line comment  //
            if ch == '/' and self._peek() == '/':
                comment = self._read_line_comment()
                self._add_token(TokenType.COMMENT, comment, line, col)
                continue

            # Multi-line comment  /* */
            if ch == '/' and self._peek() == '*':
                ok, comment = self._read_block_comment(line, col)
                self._add_token(TokenType.COMMENT, comment, line, col)
                if not ok:
                    self._add_error(
                        "Unterminated block comment", line, col, "/*",
                        "Block comment opened but never closed"
                    )
                continue

            # String literal
            if ch == '"':
                ok, s = self._read_string(line, col)
                self._add_token(TokenType.STRING, s, line, col)
                if not ok:
                    self._add_error(
                        "Unterminated string", line, col, '"',
                        "String literal opened but never closed with '\"'"
                    )
                continue

            # Number
            if ch.isdigit() or (ch == '-' and self._peek() and self._peek().isdigit()
                                  and (not self.tokens or self.tokens[-1].type in (
                                      TokenType.ASSIGN, TokenType.LPAREN,
                                      TokenType.COMMA, TokenType.RETURN if hasattr(TokenType,'RETURN') else TokenType.RELEASE
                                  ))):
                num = self._read_number()
                self._add_token(TokenType.NUMBER, num, line, col)
                continue

            if ch.isdigit():
                num = self._read_number()
                self._add_token(TokenType.NUMBER, num, line, col)
                continue

            # Identifier / keyword
            if ch.isalpha() or ch == '_':
                word = self._read_identifier()
                ttype = KEYWORDS.get(word, TokenType.IDENTIFIER)
                self._add_token(ttype, word, line, col)
                continue

            # Two-character operators
            two = ch + (self._peek() or '')
            if two == '->':
                self._advance(); self._advance()
                self._add_token(TokenType.ARROW, '->', line, col)
                continue
            if two == '==':
                self._advance(); self._advance()
                self._add_token(TokenType.EQ, '==', line, col)
                continue
            if two == '!=':
                self._advance(); self._advance()
                self._add_token(TokenType.NEQ, '!=', line, col)
                continue
            if two == '<=':
                self._advance(); self._advance()
                self._add_token(TokenType.LTE, '<=', line, col)
                continue
            if two == '>=':
                self._advance(); self._advance()
                self._add_token(TokenType.GTE, '>=', line, col)
                continue

            # Single-character tokens
            single = {
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.STAR,
                '/': TokenType.SLASH,
                '%': TokenType.PERCENT,
                '=': TokenType.ASSIGN,
                '<': TokenType.LT,
                '>': TokenType.GT,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                '{': TokenType.LBRACE,
                '}': TokenType.RBRACE,
                '[': TokenType.LBRACKET,
                ']': TokenType.RBRACKET,
                ';': TokenType.SEMICOLON,
                ':': TokenType.COLON,
                ',': TokenType.COMMA,
                '.': TokenType.DOT,
            }
            if ch in single:
                self._advance()
                self._add_token(single[ch], ch, line, col)
                continue

            # Unknown character → lexer error
            self._add_error(
                f"Unknown character '{ch}'", line, col, ch,
                f"Character '{ch}' (ASCII {ord(ch)}) is not part of the PokeScript alphabet"
            )
            self._advance()

        self._add_token(TokenType.EOF, '', self.line, self.column)
        return self.tokens

    # ── sub-scanners ─────────────────────────
    def _read_line_comment(self) -> str:
        buf = ''
        while self._current() and self._current() != '\n':
            buf += self._advance()
        return buf

    def _read_block_comment(self, start_line, start_col):
        buf = self._advance() + self._advance()   # consume /*
        while self.pos < len(self.source):
            if self._current() == '*' and self._peek() == '/':
                buf += self._advance() + self._advance()
                return True, buf
            buf += self._advance()
        return False, buf

    def _read_string(self, start_line, start_col) -> tuple:
        self._advance()   # consume opening "
        buf = ''
        while self._current() and self._current() != '"' and self._current() != '\n':
            if self._current() == '\\':
                self._advance()
                esc = self._advance() or ''
                escapes = {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}
                buf += escapes.get(esc, '\\' + esc)
            else:
                buf += self._advance()
        if self._current() == '"':
            self._advance()
            return True, buf
        return False, buf

    def _read_number(self) -> str:
        buf = ''
        if self._current() == '-':
            buf += self._advance()
        while self._current() and self._current().isdigit():
            buf += self._advance()
        if self._current() == '.' and self._peek() and self._peek().isdigit():
            buf += self._advance()
            while self._current() and self._current().isdigit():
                buf += self._advance()
        return buf

    def _read_identifier(self) -> str:
        buf = ''
        while self._current() and (self._current().isalnum() or self._current() == '_'):
            buf += self._advance()
        return buf
