"""Tests for exportar.py. Run from the repo root:

    python3 -m unittest discover -s scripts -v
"""
import tempfile
import unittest
from pathlib import Path

import exportar as ex


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class UnitsTest(unittest.TestCase):
    def test_finds_units_in_numeric_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("u10.ipynb", "u2.ipynb", "u1.ipynb", "borrador.ipynb", "u1-viejo.ipynb"):
                write(root / "notebooks" / name)
            self.assertEqual(ex.units(root, "notebooks", ".ipynb"), ["u1", "u2", "u10"])

    def test_missing_folder_gives_no_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(ex.units(Path(tmp), "marimo", ".py"), [])


class RelocateIndexTest(unittest.TestCase):
    def test_rewrites_dot_slash_references(self):
        html = '<link href="./assets/a.css"><script src=\'./assets/b.js\'></script>'
        self.assertEqual(
            ex.relocate_index(html),
            '<link href="../assets/a.css"><script src=\'../assets/b.js\'></script>',
        )

    def test_leaves_other_references_alone(self):
        html = '<a href="https://x.org/./a">x</a><img src="../ya.png">'
        self.assertEqual(ex.relocate_index(html), html)


class PlaceMarimoExportTest(unittest.TestCase):
    def test_shares_assets_and_relocates_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            write(out / "index.html", '<script src="./assets/app.js"></script><link href="./favicon.ico">')
            write(out / "assets" / "app.js", "js")
            write(out / "favicon.ico", "ico")
            write(out / "CLAUDE.md", "assistant notes")
            marimo_dir = Path(tmp) / "marimo"
            write(marimo_dir / "u1.py", "source")

            ex.place_marimo_export(out, marimo_dir, "u1")

            index = (marimo_dir / "u1" / "index.html").read_text(encoding="utf-8")
            self.assertIn('src="../assets/app.js"', index)
            self.assertIn('href="../favicon.ico"', index)
            self.assertTrue((marimo_dir / "assets" / "app.js").is_file())
            self.assertTrue((marimo_dir / "favicon.ico").is_file())
            self.assertFalse((marimo_dir / "CLAUDE.md").exists())
            self.assertFalse((marimo_dir / "index.html").exists())
            self.assertEqual((marimo_dir / "u1.py").read_text(encoding="utf-8"), "source")


if __name__ == "__main__":
    unittest.main()
