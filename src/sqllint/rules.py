"""Lint rules over token streams."""

from __future__ import annotations

from typing import List, Optional

from .tokenizer import Token


class Finding:
    def __init__(self, rule: str, message: str, line: int, col: int,
                 severity: str = "warn") -> None:
        self.rule = rule
        self.message = message
        self.line = line
        self.col = col
        self.severity = severity

    def to_dict(self) -> dict:
        return {"rule": self.rule, "message": self.message,
                "line": self.line, "col": self.col,
                "severity": self.severity}

    def __repr__(self) -> str:
        return f"{self.line}:{self.col} [{self.rule}] {self.message}"


def _kw(tokens: List[Token], i: int, word: str) -> bool:
    return (i < len(tokens) and tokens[i].kind == "keyword"
            and tokens[i].lower == word)


def _top_level_indices(tokens: List[Token], kinds_or_words) -> List[int]:
    """Indices of tokens at parenthesis depth 0 matching the filter."""
    out = []
    depth = 0
    for i, tok in enumerate(tokens):
        if tok.text == "(":
            depth += 1
        elif tok.text == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            for entry in kinds_or_words:
                if isinstance(entry, tuple):
                    kind, word = entry
                    if tok.kind == kind and tok.lower == word:
                        out.append(i)
                        break
                elif tok.kind == entry:
                    out.append(i)
                    break
    return out


def rule_select_star(tokens: List[Token]) -> List[Finding]:
    findings = []
    for i, tok in enumerate(tokens):
        if tok.kind == "star" and i > 0 and _kw(tokens, i - 1, "select"):
            findings.append(Finding(
                "no-select-star",
                "SELECT * names no columns - list the columns you need; "
                "star scans every column and breaks on schema changes",
                tok.line, tok.col))
    return findings


def rule_implicit_join(tokens: List[Token]) -> List[Finding]:
    """Comma-separated tables in FROM at top level = implicit join."""
    findings = []
    from_idx = next((i for i, t in enumerate(tokens)
                     if t.kind == "keyword" and t.lower == "from"), None)
    if from_idx is None:
        return findings
    # FROM clause runs until WHERE/GROUP/ORDER/HAVING/LIMIT/semi/close.
    enders = {"where", "group", "order", "having", "limit", "union"}
    depth = 0
    i = from_idx + 1
    while i < len(tokens):
        tok = tokens[i]
        if tok.text == "(":
            depth += 1
        elif tok.text == ")":
            if depth == 0:
                break
            depth -= 1
        elif depth == 0 and tok.kind in ("semi",):
            break
        elif depth == 0 and tok.kind == "keyword" and tok.lower in enders:
            break
        elif depth == 0 and tok.kind == "comma":
            findings.append(Finding(
                "no-implicit-join",
                "comma join in FROM - use explicit JOIN ... ON so the "
                "join condition cannot drift into the WHERE clause",
                tok.line, tok.col))
        i += 1
    return findings


def rule_write_requires_where(tokens: List[Token]) -> List[Finding]:
    findings = []
    if not tokens:
        return findings
    first = tokens[0].lower if tokens[0].kind == "keyword" else ""
    if first not in ("update", "delete"):
        return findings
    has_where = any(t.kind == "keyword" and t.lower == "where"
                    for t in tokens)
    if not has_where:
        verb = tokens[0]
        findings.append(Finding(
            "write-requires-where",
            f"{verb.text.upper()} without WHERE touches every row - "
            f"add a WHERE clause or a LIMIT-guarded batch",
            verb.line, verb.col, severity="error"))
    return findings


def rule_leading_wildcard_like(tokens: List[Token]) -> List[Finding]:
    findings = []
    for i, tok in enumerate(tokens):
        if (tok.kind == "string" and i > 0
                and _kw(tokens, i - 1, "like")
                and tok.text[1:2] == "%"):
            findings.append(Finding(
                "no-leading-wildcard",
                "LIKE '%...' cannot use an index - full scan; "
                "consider a trigram index or full-text search",
                tok.line, tok.col))
    return findings


def rule_order_by_ordinal(tokens: List[Token]) -> List[Finding]:
    findings = []
    for i, tok in enumerate(tokens):
        if (_kw(tokens, i, "by") and i > 0 and _kw(tokens, i - 1, "order")
                and i + 1 < len(tokens)
                and tokens[i + 1].kind == "number"):
            nxt = tokens[i + 1]
            findings.append(Finding(
                "no-order-by-ordinal",
                f"ORDER BY {nxt.text} references output position - "
                f"name the column so reordering the SELECT list "
                f"cannot silently change the sort",
                nxt.line, nxt.col))
    return findings


def rule_double_equals(tokens: List[Token]) -> List[Finding]:
    return [Finding("no-double-equals",
                    "SQL equality is =, not ==", tok.line, tok.col)
            for tok in tokens if tok.text == "=="]


RULES = [
    rule_select_star,
    rule_implicit_join,
    rule_write_requires_where,
    rule_leading_wildcard_like,
    rule_order_by_ordinal,
    rule_double_equals,
]
