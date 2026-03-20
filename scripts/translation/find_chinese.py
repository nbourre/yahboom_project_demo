"""
find_chinese.py — scan .py and .ipynb files for remaining Chinese characters,
categorising each hit as: comment, string (literal), markdown (notebook doc cell),
or other (identifiers, etc.).

Usage:
    python find_chinese.py [paths...]            # scan (default: cwd)
    python find_chinese.py . --show-lines        # also print each offending line
    python find_chinese.py . --log results.txt   # write report to a file
"""
from __future__ import annotations

import argparse
import io
import json
import tokenize
from pathlib import Path


CJK_RANGE = ("\u4e00", "\u9fff")

CATEGORY_LABEL = {
    "comment":  "COMMENT ",
    "string":   "STRING  ",
    "markdown": "MARKDOWN",
    "other":    "OTHER   ",
}


def contains_cjk(text: str) -> bool:
    return any(CJK_RANGE[0] <= ch <= CJK_RANGE[1] for ch in text)


# ---------------------------------------------------------------------------
# Shared tokenise-and-classify helper
# ---------------------------------------------------------------------------

def _classify_tokens(
    source: str, lines: list[str]
) -> dict[str, list[tuple[int, str]]]:
    """Categorise CJK-containing tokens in a Python source string.
    Returns {'comment': [...], 'string': [...], 'other': [...]} where each
    entry is (line_number, line_text).
    """
    results: dict[str, list] = {"comment": [], "string": [], "other": []}
    seen: set[tuple[int, str]] = set()
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except tokenize.TokenError:
        # Incomplete source (e.g. unterminated string) — fall back to line scan
        for i, line in enumerate(lines, 1):
            if contains_cjk(line) and (i, "other") not in seen:
                results["other"].append((i, line))
                seen.add((i, "other"))
        return results

    for tok_type, tok_string, (srow, _scol), *_ in tokens:
        if not contains_cjk(tok_string):
            continue
        cat = (
            "comment" if tok_type == tokenize.COMMENT
            else "string" if tok_type == tokenize.STRING
            else "other"
        )
        key = (srow, cat)
        if key not in seen:
            seen.add(key)
            line_text = lines[srow - 1] if srow <= len(lines) else tok_string
            results[cat].append((srow, line_text))
    return results


# ---------------------------------------------------------------------------
# Per-file scanners
# ---------------------------------------------------------------------------

def scan_py(path: Path) -> dict[str, list[tuple[int, str]]]:
    """Returns {'comment': [...], 'string': [...], 'other': [...]}."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    if not contains_cjk(text):
        return {}
    return _classify_tokens(text, text.splitlines())


def scan_ipynb(path: Path) -> dict[str, list[tuple[str, int, str]]]:
    """Returns {'markdown': [...], 'comment': [...], 'string': [...], 'other': [...]}.
    Each entry is (cell_ref, line_number, line_text).
    """
    try:
        nb = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (json.JSONDecodeError, OSError):
        return {}
    results: dict[str, list] = {
        "markdown": [], "comment": [], "string": [], "other": []
    }
    for cell_idx, cell in enumerate(nb.get("cells", [])):
        cell_type = cell.get("cell_type", "")
        source = "".join(cell.get("source", []))
        if not contains_cjk(source):
            continue
        ref = f"cell[{cell_idx}]"
        if cell_type == "markdown":
            for lineno, line in enumerate(source.splitlines(), 1):
                if contains_cjk(line):
                    results["markdown"].append((ref, lineno, line))
        elif cell_type == "code":
            lines = source.splitlines()
            for cat, hits in _classify_tokens(source, lines).items():
                for lineno, line_text in hits:
                    results[cat].append((ref, lineno, line_text))
    return results


# ---------------------------------------------------------------------------
# File discovery
# ---------------------------------------------------------------------------

def iter_files(roots: list[Path]) -> tuple[list[Path], list[Path]]:
    py_files: list[Path] = []
    nb_files: list[Path] = []
    for root in roots:
        if root.is_file():
            if root.suffix == ".py":
                py_files.append(root)
            elif root.suffix == ".ipynb":
                nb_files.append(root)
        else:
            for p in sorted(root.rglob("*.py")):
                if ".ipynb_checkpoints" not in p.parts:
                    py_files.append(p)
            for p in sorted(root.rglob("*.ipynb")):
                if ".ipynb_checkpoints" not in p.parts:
                    nb_files.append(p)
    return py_files, nb_files


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Find Chinese characters in .py and .ipynb files, "
            "categorised by type (comment / string / markdown / other)."
        )
    )
    parser.add_argument("paths", nargs="*", default=["."])
    parser.add_argument(
        "--show-lines", action="store_true",
        help="Print every offending line, not just file names",
    )
    parser.add_argument(
        "--log", metavar="FILE",
        help="Write the report to this file in addition to stdout",
    )
    args = parser.parse_args()

    py_files, nb_files = iter_files([Path(p) for p in args.paths])

    lines_out: list[str] = []

    def emit(text: str = "") -> None:
        print(text)
        lines_out.append(text)

    totals: dict[str, int] = {"comment": 0, "string": 0, "markdown": 0, "other": 0}
    dirty_files = 0

    # --- .py files ---
    for path in py_files:
        cats = scan_py(path)
        total_hits = sum(len(v) for v in cats.values())
        if total_hits == 0:
            continue
        dirty_files += 1
        parts = [f"{cat}={len(v)}" for cat, v in cats.items() if v]
        emit(f"\n[PY]  {path}")
        emit(f"      hits: {', '.join(parts)}")
        if args.show_lines:
            for cat, hits in cats.items():
                for lineno, text in hits:
                    emit(f"      {CATEGORY_LABEL[cat]}  ln{lineno:4d}: {text.rstrip()}")
        for cat, hits in cats.items():
            totals[cat] += len(hits)

    # --- .ipynb files ---
    for path in nb_files:
        cats = scan_ipynb(path)
        total_hits = sum(len(v) for v in cats.values())
        if total_hits == 0:
            continue
        dirty_files += 1
        parts = [f"{cat}={len(v)}" for cat, v in cats.items() if v]
        emit(f"\n[NB]  {path}")
        emit(f"      hits: {', '.join(parts)}")
        if args.show_lines:
            for cat, hits in cats.items():
                for cell_ref, lineno, text in hits:
                    emit(f"      {CATEGORY_LABEL[cat]}  {cell_ref} ln{lineno:3d}: {text.rstrip()}")
        for cat, hits in cats.items():
            totals[cat] += len(hits)

    # --- Summary ---
    emit()
    emit("=" * 70)
    emit(f"SCANNED   {len(py_files)} .py files  +  {len(nb_files)} .ipynb files")
    emit(f"FILES WITH CHINESE : {dirty_files}")
    emit()
    emit("LINES BY CATEGORY:")
    emit(f"  comment  (# comments)        : {totals['comment']:5d}")
    emit(f"  string   (string literals)   : {totals['string']:5d}")
    emit(f"  markdown (notebook doc cells): {totals['markdown']:5d}")
    emit(f"  other    (identifiers, etc.) : {totals['other']:5d}")
    emit(f"  TOTAL                        : {sum(totals.values()):5d}")
    emit("=" * 70)

    if args.log:
        Path(args.log).write_text("\n".join(lines_out), encoding="utf-8")
        print(f"\nReport written to {args.log}")

    return 0 if dirty_files == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
