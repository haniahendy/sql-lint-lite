# sql-lint-lite

A small SQL linter that catches the mistakes that actually hurt:
`SELECT *`, implicit comma joins, `UPDATE`/`DELETE` without `WHERE`,
leading-wildcard `LIKE`, `ORDER BY` ordinals, and `==` comparisons.
Hand-rolled tokenizer plus token-stream rules - focused scope, no
claims of parsing full SQL.

Pure Python 3.10+, zero dependencies.

## Usage

```bash
PYTHONPATH=src python3 -m sqllint.cli migrations/*.sql
```

```
schema.sql:1:8 [warn] no-select-star: SELECT * names no columns - list the columns you need
schema.sql:2:1 [error] write-requires-where: DELETE without WHERE touches every row
```

Exit code 1 on any finding, so it gates CI. `--json` for
machine-readable findings with line/column positions. Multiple
statements per file are split and linted independently; line and block
comments are skipped.

## Honest limits

- A tokenizer, not a parser: rules match token patterns, so deeply
  nested or vendor-specific SQL (window frames, CTEs with unusual
  shapes, stored procedures) can produce false positives or misses.
  Subqueries inside parentheses are handled for the comma-join rule
  only by depth tracking.
- Dialect-agnostic by design: it knows no PostgreSQL/MySQL/SQLite
  specifics, which means it also cannot check dialect correctness.
- `write-requires-where` fires on any UPDATE/DELETE without WHERE -
  intentional full-table rewrites need a lint waiver, and there is no
  waiver mechanism yet (inline `sqllint: disable` comments are planned).
- It does not execute or explain queries; performance notes (wildcard
  LIKE, star select) are heuristics, not plan analysis.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

12 tests: tokenizer comments/strings/positions, each rule's trigger and
negative case, count(*) exemption, select-list commas, multi-statement
files, and a clean-query end-to-end pass.
