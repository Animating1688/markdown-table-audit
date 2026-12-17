#!/usr/bin/env python3
"""Offline Markdown table shape audit."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
SEPARATOR_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


@dataclass
class Issue:
    file: str
    line: int
    code: str
    message: str


@dataclass
class Report:
    root: str
    files_scanned: int = 0
    tables_found: int = 0
    issues: list[Issue] = field(default_factory=list)


def _split_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _is_table_line(line: str) -> bool:
    return "|" in line and line.strip() != ""


def _iter_tables(text: str):
    lines = text.splitlines()
    in_fence = False
    fence_char = ""
    index = 0
    while index < len(lines):
        line = lines[index]
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
                index += 1
                continue
            if marker == fence_char:
                in_fence = False
                index += 1
                continue
        if in_fence:
            index += 1
            continue
        if (
            _is_table_line(line)
            and index + 1 < len(lines)
            and SEPARATOR_RE.match(lines[index + 1])
            and "|" in lines[index + 1]
        ):
            header_line = index + 1
            header = _split_row(line)
            separator = _split_row(lines[index + 1])
            rows = []
            cursor = index + 2
            while cursor < len(lines) and _is_table_line(lines[cursor]):
                rows.append((cursor + 1, _split_row(lines[cursor])))
                cursor += 1
            yield header_line, header, separator, rows
            index = cursor
            continue
        index += 1


def audit(root: Path) -> Report:
    report = Report(root=str(root))
    files = [root] if root.is_file() else sorted(root.rglob("*.md"))
    for md in files:
        report.files_scanned += 1
        text = md.read_text(encoding="utf-8", errors="replace")
        for header_line, header, separator, rows in _iter_tables(text):
            report.tables_found += 1
            expected = len(header)
            if len(separator) != expected:
                report.issues.append(
                    Issue(
                        str(md),
                        header_line + 1,
                        "separator-columns",
                        f"separator has {len(separator)} columns, header has {expected}",
                    )
                )
            if len(set(header)) != len(header):
                report.issues.append(
                    Issue(
                        str(md),
                        header_line,
                        "duplicate-header",
                        "header contains duplicate column names",
                    )
                )
            for row_line, row in rows:
                if len(row) != expected:
                    report.issues.append(
                        Issue(
                            str(md),
                            row_line,
                            "row-columns",
                            f"row has {len(row)} columns, header has {expected}",
                        )
                    )
    return report


def render_text(report: Report) -> str:
    lines = [
        f"Root: {report.root}",
        f"Markdown files: {report.files_scanned}",
        f"Tables found: {report.tables_found}",
        f"Issues: {len(report.issues)}",
    ]
    for issue in report.issues:
        lines.append(
            f"- {issue.file}:{issue.line}: {issue.code}: {issue.message}"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Markdown table shapes offline.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.root.exists():
        print(f"Error: path not found: {args.root}", file=sys.stderr)
        return 2
    report = audit(args.root)
    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    return 0 if not report.issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
