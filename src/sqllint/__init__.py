"""A small SQL style and correctness linter.

Hand-rolled tokenizer plus pattern rules that catch the mistakes that
actually hurt: SELECT *, implicit comma joins, UPDATE/DELETE without
WHERE, leading-wildcard LIKE, ORDER BY ordinal, and == comparisons.
Focused scope, no false claims of parsing full SQL.
"""

from .tokenizer import Token, tokenize
from .linter import Finding, lint_sql

__all__ = ["Finding", "Token", "lint_sql", "tokenize"]

__version__ = "0.1.0"
