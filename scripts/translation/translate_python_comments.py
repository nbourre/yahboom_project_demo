from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tokenize
from dataclasses import dataclass
from pathlib import Path

# Broad set: CJK unified, CJK punctuation, fullwidth/halfwidth forms, common Chinese punctuation
_CJK_RE = re.compile(
    r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u2018-\u201f\uff0c\u3002\uff01\uff1f\uff1b\uff1a\uff08\uff09\u300c\u300d\u300e\u300f\u3010\u3011\u300a\u300b\u2018\u2019\u201c\u201d\u3001]+"
)


def contains_cjk(text: str) -> bool:
    return any("\u4e00" <= char <= "\u9fff" for char in text)


def strip_cjk_if_mixed(body: str) -> tuple[str, int]:
    """Remove CJK characters from *body* only when ASCII letters are also present.

    Handles the common bilingual pattern "Chinese label  English translation"
    by keeping the English part.  Returns (result, 1) if anything was changed,
    (body, 0) otherwise.
    """
    if not contains_cjk(body):
        return body, 0
    if not re.search(r"[a-zA-Z]", body):
        return body, 0
    leading = len(body) - len(body.lstrip(" \t"))
    cleaned = _CJK_RE.sub("", body)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
    result = body[:leading] + cleaned
    if result == body:
        return body, 0
    return result, 1


@dataclass
class TranslationMemory:
    exact: dict[str, str]
    substring: dict[str, str]

    @classmethod
    def load(cls, path: Path) -> "TranslationMemory":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            exact=payload.get("exact_replacements", {}),
            substring=payload.get("substring_replacements", {}),
        )

    def translate_comment_body(self, body: str) -> tuple[str, int]:
        stripped = body.strip()
        if not stripped:
            return body, 0

        if stripped in self.exact:
            translated = body.replace(stripped, self.exact[stripped], 1)
            return translated, 1

        replacements = 0
        updated = body
        for source in sorted(self.substring, key=len, reverse=True):
            if source in updated:
                updated = updated.replace(source, self.substring[source])
                replacements += 1
        if replacements > 0:
            # After substring replacements, CJK may still remain — try to strip it
            if contains_cjk(updated):
                stripped_result, _ = strip_cjk_if_mixed(updated)
                return stripped_result, replacements
            return updated, replacements

        # Final fallback: strip CJK from bilingual comments that already have English
        return strip_cjk_if_mixed(body)


def translate_comment_token(comment: str, memory: TranslationMemory) -> tuple[str, int]:
    if not comment.startswith("#"):
        return comment, 0

    marker = "#"
    body = comment[1:]
    updated_body, replacements = memory.translate_comment_body(body)
    if replacements == 0:
        return comment, 0
    return marker + updated_body, replacements


def process_file(path: Path, memory: TranslationMemory, apply_changes: bool) -> tuple[bool, int, list[str]]:
    original = path.read_text(encoding="utf-8")
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(original).readline))
    except tokenize.TokenError as e:
        print(f"SKIP (tokenize error) {path}: {e}")
        return False, 0, []
    except IndentationError as e:
        print(f"SKIP (indentation error) {path}: {e}")
        return False, 0, []
    updated_tokens: list[tokenize.TokenInfo] = []
    changed = False
    replacements = 0
    unmatched_lines: list[str] = []

    for token in tokens:
        if token.type == tokenize.COMMENT:
            new_comment, count = translate_comment_token(token.string, memory)
            if count > 0:
                token = tokenize.TokenInfo(token.type, new_comment, token.start, token.end, token.line)
                changed = True
                replacements += count
            elif contains_cjk(token.string):
                unmatched_lines.append(f"{path}:{token.start[0]}\t{token.string.strip()}")
        updated_tokens.append(token)

    if changed and apply_changes:
        rewritten = tokenize.untokenize(updated_tokens)
        path.write_text(rewritten, encoding="utf-8")

    return changed, replacements, unmatched_lines


def process_notebook(path: Path, memory: TranslationMemory, apply_changes: bool) -> tuple[bool, int, list[str]]:
    """Process comment lines inside code cells of a Jupyter notebook."""
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"SKIP (json error) {path}: {e}")
        return False, 0, []

    changed = False
    total_replacements = 0
    unmatched_lines: list[str] = []

    for cell_idx, cell in enumerate(nb.get("cells", [])):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", [])
        # source is a list of strings (lines), each may or may not end with \n
        joined = "".join(source)
        if not contains_cjk(joined):
            continue

        try:
            tokens = list(tokenize.generate_tokens(io.StringIO(joined).readline))
        except (tokenize.TokenError, IndentationError):
            continue

        updated_tokens: list[tokenize.TokenInfo] = []
        cell_changed = False
        cell_replacements = 0

        for token in tokens:
            if token.type == tokenize.COMMENT:
                new_comment, count = translate_comment_token(token.string, memory)
                if count > 0:
                    token = tokenize.TokenInfo(token.type, new_comment, token.start, token.end, token.line)
                    cell_changed = True
                    cell_replacements += count
                elif contains_cjk(token.string):
                    unmatched_lines.append(f"{path}:cell{cell_idx}:{token.start[0]}\t{token.string.strip()}")
            updated_tokens.append(token)

        if cell_changed:
            rewritten = tokenize.untokenize(updated_tokens)
            # Split back into lines preserving trailing newlines to match notebook format
            new_lines: list[str] = []
            for i, line in enumerate(rewritten.splitlines(keepends=True)):
                new_lines.append(line)
            # Preserve original last-line trailing newline behaviour
            if source and not source[-1].endswith("\n") and new_lines and new_lines[-1].endswith("\n"):
                new_lines[-1] = new_lines[-1].rstrip("\n")
            cell["source"] = new_lines
            changed = True
            total_replacements += cell_replacements

    # -------------------------------------------------------
    # Markdown cells: apply dictionary + strip-CJK-from-mixed
    # -------------------------------------------------------
    for cell_idx, cell in enumerate(nb.get("cells", [])):
        if cell.get("cell_type") != "markdown":
            continue
        source = cell.get("source", [])
        if not contains_cjk("".join(source)):
            continue
        new_pieces: list[str] = []
        cell_changed = False
        cell_replacements = 0
        for piece in source:
            bare = piece.rstrip("\n")
            eol = piece[len(bare):]
            # Strip leading markdown heading markers (# / ## / ### etc.) or @ markers
            # so the body is translated like a comment body, then re-prefixed.
            prefix = ""
            body_for_xlat = bare
            m = re.match(r'^([#@]+\s*)', bare)
            if m:
                prefix = m.group(1)
                body_for_xlat = bare[len(prefix):]
            updated_body, count = memory.translate_comment_body(body_for_xlat)
            updated = prefix + updated_body
            if count > 0:
                cell_changed = True
                cell_replacements += count
                new_pieces.append(updated + eol)
            else:
                new_pieces.append(piece)
        if cell_changed:
            cell["source"] = new_pieces
            changed = True
            total_replacements += cell_replacements

    if changed and apply_changes:
        path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")

    return changed, total_replacements, unmatched_lines


def iter_source_files(root: Path) -> tuple[list[Path], list[Path]]:
    """Return (py_files, ipynb_files) under root, excluding checkpoints."""
    if root.is_file():
        if root.suffix == ".py":
            return [root], []
        if root.suffix == ".ipynb":
            return [], [root]
        return [], []
    py_files = sorted(
        p for p in root.rglob("*.py")
        if p.is_file() and ".ipynb_checkpoints" not in p.parts
    )
    ipynb_files = sorted(
        p for p in root.rglob("*.ipynb")
        if p.is_file() and ".ipynb_checkpoints" not in p.parts
    )
    return py_files, ipynb_files


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely translate repeated Chinese comments in Python and notebook files.")
    parser.add_argument("paths", nargs="+", help="File or directory paths to scan")
    parser.add_argument(
        "--memory",
        default=str(Path(__file__).with_name("comment_translation_memory.json")),
        help="Path to the translation-memory JSON file",
    )
    parser.add_argument("--apply", action="store_true", help="Write changes to disk")
    parser.add_argument("--show-unmatched", action="store_true", help="Print comment lines that still contain Chinese")
    args = parser.parse_args()

    memory = TranslationMemory.load(Path(args.memory))
    all_py: list[Path] = []
    all_nb: list[Path] = []
    for raw_path in args.paths:
        py, nb = iter_source_files(Path(raw_path))
        all_py.extend(py)
        all_nb.extend(nb)

    total_changed_files = 0
    total_replacements = 0
    unmatched: list[str] = []

    for path in sorted(set(all_py)):
        changed, replacements, unmatched_lines = process_file(path, memory, args.apply)
        if changed:
            total_changed_files += 1
            total_replacements += replacements
            action = "UPDATED" if args.apply else "WOULD_UPDATE"
            print(f"{action}\t{path}\t{replacements}")
        unmatched.extend(unmatched_lines)

    for path in sorted(set(all_nb)):
        changed, replacements, unmatched_lines = process_notebook(path, memory, args.apply)
        if changed:
            total_changed_files += 1
            total_replacements += replacements
            action = "UPDATED" if args.apply else "WOULD_UPDATE"
            print(f"{action}\t{path}\t{replacements}")
        unmatched.extend(unmatched_lines)

    print(f"SUMMARY\tfiles={total_changed_files}\treplacements={total_replacements}\tmode={'apply' if args.apply else 'report'}")

    if args.show_unmatched and unmatched:
        print("UNMATCHED")
        for line in unmatched:
            print(line)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())