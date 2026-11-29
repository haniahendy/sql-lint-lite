"""Run rules over statements."""

from __future__ import annotations

from typing import List

from .rules import Finding, RULES
from .tokenizer import Token, tokenize


def _split_statements(tokens: List[Token]) -> List[List[Token]]:
    statements: List[List[Token]] = []
    current: List[Token] = []
    depth = 0
    for tok in tokens:
        if tok.text == "(":
            depth += 1
        elif tok.text == ")":
            depth = max(0, depth - 1)
        if tok.kind == "semi" and depth == 0:
            if current:
                statements.append(current)
                current = []
        else:
            current.append(tok)
    if current:
        statements.append(current)
    return statements


def lint_sql(sql: str) -> List[Finding]:
    """Lint a SQL string; findings sorted by position."""
    tokens = tokenize(sql)
    findings: List[Finding] = []
    for statement in _split_statements(tokens):
        for rule in RULES:
            findings.extend(rule(statement))
    findings.sort(key=lambda f: (f.line, f.col))
    return findings
