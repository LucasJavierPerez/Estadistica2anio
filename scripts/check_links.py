#!/usr/bin/env python3
"""Check the static site before pushing.

- Every relative href/src in the repo's HTML files points to an existing file
  inside the repo, spelled with the exact case (GitHub Pages is case-sensitive,
  macOS disks usually are not).
- Root-absolute paths ("/x") are rejected: on a GitHub Pages project site they
  resolve to the user domain, not to this repo.
- assets/estilo.css matches the sibling course repo's copy, when that repo is
  cloned next to this one.

Usage, from the repo root: python3 scripts/check_links.py
Exit code 1 on any problem.
"""
from __future__ import annotations

import os
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SIBLING = {
    "CsDeDatos2anio": "Estadistica2anio",
    "Estadistica2anio": "CsDeDatos2anio",
}
STYLESHEET = Path("assets") / "estilo.css"
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__"}


class _RefCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.refs.append(value.strip())


def html_files(root: Path) -> list[Path]:
    return sorted(
        page
        for page in root.rglob("*.html")
        if not SKIP_DIRS.intersection(page.relative_to(root).parts)
    )


def _target(page: Path, ref: str) -> Path | None:
    """File a relative ref points to, or None when the ref is external."""
    parts = urlsplit(ref)
    if parts.scheme or parts.netloc or not parts.path:
        return None
    target = page.parent / unquote(parts.path)
    if parts.path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target


def _problem(root: Path, target: Path) -> str | None:
    """Why target is not a valid link destination, or None when it is."""
    rel = Path(os.path.normpath(target)).relative_to(root, walk_up=True)
    if rel.parts and rel.parts[0] == "..":
        return "outside repo"
    # Walk the path by exact names, so the result does not depend on whether
    # the local disk is case-sensitive.
    current = root
    for part in rel.parts:
        names = os.listdir(current) if current.is_dir() else []
        if part not in names:
            folded = part.casefold()
            if any(name.casefold() == folded for name in names):
                return "wrong case"
            return "missing"
        current = current / part
    return None if current.is_file() else "missing"


def broken_links(root: Path) -> list[str]:
    problems: list[str] = []
    for page in html_files(root):
        collector = _RefCollector()
        collector.feed(page.read_text(encoding="utf-8"))
        rel_page = page.relative_to(root).as_posix()
        for ref in collector.refs:
            parts = urlsplit(ref)
            if not parts.scheme and not parts.netloc and parts.path.startswith("/"):
                problems.append(f"{rel_page}: {ref} (root-absolute path)")
                continue
            target = _target(page, ref)
            if target is None:
                continue
            problem = _problem(root, target)
            if problem:
                problems.append(f"{rel_page}: {ref} ({problem})")
    return problems


def stylesheet_drift(root: Path) -> str | None:
    sibling_name = SIBLING.get(root.name)
    if sibling_name is None:
        return None
    sibling_css = root.parent / sibling_name / STYLESHEET
    if not sibling_css.is_file():
        return None
    own_css = root / STYLESHEET
    if not own_css.is_file():
        return f"{STYLESHEET.as_posix()} missing (sibling has one)"
    if own_css.read_bytes() != sibling_css.read_bytes():
        return (
            f"{STYLESHEET.as_posix()} differs from "
            f"../{sibling_name}/{STYLESHEET.as_posix()}"
        )
    return None


def main(root: Path | None = None) -> int:
    root = (root or Path(__file__).resolve().parent.parent).resolve()
    problems = broken_links(root)
    drift = stylesheet_drift(root)
    sibling_name = SIBLING.get(root.name)
    if sibling_name and not (root.parent / sibling_name / STYLESHEET).is_file():
        print(
            f"note: ../{sibling_name}/{STYLESHEET.as_posix()} not found; "
            "stylesheet drift not checked"
        )
    if drift:
        problems.append(drift)
    for problem in problems:
        print(problem)
    if not problems:
        print(f"OK: {len(html_files(root))} HTML files checked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
