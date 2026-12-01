#!/usr/bin/env python3
"""Export each unit's notebook and Marimo app for the static site.

- notebooks/uN.ipynb is executed (any failing cell stops the export) and
  written to notebooks-html/uN.html.
- marimo/uN.py is exported to WebAssembly and placed at marimo/uN/index.html.
  All units share marimo/assets/ and the icons in marimo/.

Usage, from the repo root:
    uv run python scripts/exportar.py          # every unit, cleans marimo/assets/
    uv run python scripts/exportar.py u1 u3    # only those units
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNIT_NAME = re.compile(r"^u(\d+)$")
# marimo writes an assistant note into the export folder; it is not site content.
SKIP_FILES = {"index.html", "CLAUDE.md"}


def units(root: Path, folder: str, suffix: str) -> list[str]:
    directory = root / folder
    if not directory.is_dir():
        return []
    names = [p.stem for p in directory.glob(f"*{suffix}") if UNIT_NAME.match(p.stem)]
    return sorted(names, key=lambda name: int(UNIT_NAME.match(name).group(1)))


def relocate_index(html: str) -> str:
    """Point an index.html exported for marimo/ at files one folder up."""
    return html.replace('"./', '"../').replace("'./", "'../")


def place_marimo_export(out: Path, marimo_dir: Path, unit: str) -> None:
    marimo_dir.mkdir(parents=True, exist_ok=True)
    for item in out.iterdir():
        if item.name in SKIP_FILES:
            continue
        if item.is_dir():
            shutil.copytree(item, marimo_dir / item.name, dirs_exist_ok=True)
        else:
            shutil.copy2(item, marimo_dir / item.name)
    target = marimo_dir / unit
    target.mkdir(exist_ok=True)
    html = (out / "index.html").read_text(encoding="utf-8")
    (target / "index.html").write_text(relocate_index(html), encoding="utf-8")


def export_notebook(root: Path, unit: str) -> Path:
    out_dir = root / "notebooks-html"
    out_dir.mkdir(exist_ok=True)
    subprocess.run(
        [
            sys.executable, "-m", "nbconvert",
            "--to", "html", "--template", "lab",
            "--execute", "--ExecutePreprocessor.timeout=300",
            "--output", unit, "--output-dir", str(out_dir),
            str(root / "notebooks" / f"{unit}.ipynb"),
        ],
        check=True,
    )
    return out_dir / f"{unit}.html"


def export_marimo(root: Path, unit_list: list[str], clean_assets: bool) -> None:
    marimo_dir = root / "marimo"
    if clean_assets:
        shutil.rmtree(marimo_dir / "assets", ignore_errors=True)
    for unit in unit_list:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            subprocess.run(
                [
                    sys.executable, "-m", "marimo", "export", "html-wasm",
                    str(marimo_dir / f"{unit}.py"), "-o", str(out),
                    "--mode", "run", "--show-code",
                ],
                check=True,
            )
            place_marimo_export(out, marimo_dir, unit)


def main(argv: list[str]) -> int:
    notebooks = units(ROOT, "notebooks", ".ipynb")
    apps = units(ROOT, "marimo", ".py")
    selected = argv or sorted(set(notebooks) | set(apps), key=lambda n: int(n[1:]))
    unknown = [u for u in selected if u not in notebooks and u not in apps]
    if unknown:
        print(f"unknown units: {', '.join(unknown)}")
        return 1
    for unit in selected:
        if unit in notebooks:
            print(f"notebook {unit} -> {export_notebook(ROOT, unit).relative_to(ROOT)}")
    export_marimo(ROOT, [u for u in selected if u in apps], clean_assets=not argv)
    for unit in selected:
        if unit in apps:
            print(f"marimo {unit} -> marimo/{unit}/index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
