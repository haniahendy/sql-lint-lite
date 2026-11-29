"""Minimal SQL tokenizer.

Recognizes keywords (case-insensitive at match time), identifiers,
quoted strings, numbers, operators, punctuation, and skips line and
block comments. Not a parser - rules consume token streams.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

KEYWORDS = {
    "select", "from", "where", "join", "inner", "left", "right", "full",
    "outer", "cross", "on", "and", "or", "not", "in", "is", "null",
    "like", "between", "as", "order", "by", "group", "having", "limit",
    "offset", "insert", "into", "values", "update", "set", "delete",
    "create", "table", "drop", "alter", "union", "all", "distinct",
    "case", "when", "then", "else", "end", "exists", "asc", "desc",
}

_TOKEN_RE = re.compile(r"""
    (?P<ws>\s+)
  | (?P<comment>--[^\n]*)
  | (?P<blockcomment>/\*.*?\*/)
  | (?P<string>'(?:[^']|'')*'|"(?:[^"]|"")*")
  | (?P<number>\b\d+(?:\.\d+)?\b)
  | (?P<op><=|>=|<>|!=|==|[=<>+\-/%()])
  | (?P<comma>,)
  | (?P<semi>;)
  | (?P<ident>[A-Za-z_][A-Za-z0-9_$]*)
  | (?P<star>\*)
  | (?P<other>.)
""", re.VERBOSE | re.DOTALL)


@dataclass(frozen=True)
class Token:
    kind: str       # keyword, ident, string, number, op, comma, semi, star, other
    text: str
    line: int
    col: int

    @property
    def upper(self) -> str:
        return self.text.upper()

    @property
    def lower(self) -> str:
        return self.text.lower()


def tokenize(sql: str) -> List[Token]:
    tokens: List[Token] = []
    line, col = 1, 1
    for match in _TOKEN_RE.finditer(sql):
        kind = match.lastgroup
        text = match.group()
        start_line, start_col = line, col
        newlines = text.count("\n")
        if newlines:
            line += newlines
            col = len(text) - text.rindex("\n")
        else:
            col += len(text)
        if kind in ("ws", "comment", "blockcomment"):
            continue
        if kind == "ident" and text.lower() in KEYWORDS:
            kind = "keyword"
        tokens.append(Token(kind=kind, text=text,
                            line=start_line, col=start_col))
    return tokens
