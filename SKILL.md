---
name: markdown-table-audit
description: "离线检查 Markdown 表格的列数、分隔行和重复表头：发现某行少列/多列、分隔行列数不一致、表头重名。当用户说「Markdown 表格乱了」「表格列数不对」「README 表格错位」「表格少一列」时使用。Offline audit of Markdown table shapes: column-count mismatches, separator mismatches and duplicate headers."
metadata:
  version: "1.0.0"
license: Apache-2.0
---

# Markdown Table Audit

## When to use

Use when Markdown tables render incorrectly or a docs edit may have broken a
table's column structure. It checks table shape only; it does not reformat
content or verify facts.

## Workflow

```bash
python3 scripts/markdown_table_audit.py /path/to/docs
python3 scripts/markdown_table_audit.py /path/to/docs --json
```

Fix the reported rows or separator lines, then rerun until the report is clean.
Tables inside fenced code blocks are ignored.

## Boundaries

- Offline, read-only, standard library only.
- Does not escape or unescape cell content beyond splitting on `|`.
- Tables that use no leading/trailing pipes are supported, but unusual nested
  table syntax may need manual review.
