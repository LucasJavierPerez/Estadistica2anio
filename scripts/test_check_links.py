"""Tests for check_links.py. Run from the repo root:

    python3 -m unittest discover -s scripts -v
"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import check_links as cl


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class BrokenLinksTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "CsDeDatos2anio"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def test_existing_relative_links_pass(self):
        write(self.root / "assets/estilo.css")
        write(
            self.root / "unidades/u1.html",
            '<link rel="stylesheet" href="../assets/estilo.css">'
            '<a href="../index.html">volver</a>',
        )
        write(
            self.root / "index.html",
            '<link rel="stylesheet" href="assets/estilo.css">'
            '<a href="unidades/u1.html">u1</a>',
        )
        self.assertEqual(cl.broken_links(self.root), [])

    def test_missing_target_is_reported(self):
        write(self.root / "index.html", '<a href="unidades/u9.html">u9</a>')
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: unidades/u9.html (missing)"],
        )

    def test_directory_link_needs_index(self):
        write(self.root / "index.html", '<a href="marimo/u1/">nb</a>')
        (self.root / "marimo/u1").mkdir(parents=True)
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: marimo/u1/ (missing)"],
        )
        write(self.root / "marimo/u1/index.html")
        self.assertEqual(cl.broken_links(self.root), [])

    def test_external_anchor_and_mailto_are_ignored(self):
        write(
            self.root / "index.html",
            '<a href="https://example.com/x">x</a>'
            '<a href="#tu-dominio">d</a>'
            '<a href="mailto:a@example.com">m</a>'
            '<link href="//fonts.example.com/css">',
        )
        self.assertEqual(cl.broken_links(self.root), [])

    def test_fragment_and_query_are_stripped(self):
        write(self.root / "unidades/u1.html")
        write(
            self.root / "index.html",
            '<a href="unidades/u1.html#paso-3">p</a>'
            '<a href="unidades/u1.html?v=2">q</a>',
        )
        self.assertEqual(cl.broken_links(self.root), [])

    def test_encoded_path_is_decoded(self):
        write(self.root / "demos/diseño/index.html")
        write(self.root / "index.html", '<a href="demos/dise%C3%B1o/">d</a>')
        self.assertEqual(cl.broken_links(self.root), [])

    def test_root_absolute_path_is_rejected(self):
        write(self.root / "assets/estilo.css")
        write(
            self.root / "index.html",
            '<link rel="stylesheet" href="/assets/estilo.css">',
        )
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: /assets/estilo.css (root-absolute path)"],
        )

    def test_wrong_case_is_reported(self):
        # GitHub Pages is case-sensitive even when the local disk is not.
        write(self.root / "unidades/U1.html")
        write(self.root / "index.html", '<a href="unidades/u1.html">u1</a>')
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: unidades/u1.html (wrong case)"],
        )

    def test_wrong_case_directory_is_reported(self):
        write(self.root / "Unidades/u1.html")
        write(self.root / "index.html", '<a href="unidades/u1.html">u1</a>')
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: unidades/u1.html (wrong case)"],
        )

    def test_link_outside_repo_is_reported(self):
        write(self.root.parent / "otro.html")
        write(self.root / "index.html", '<a href="../otro.html">x</a>')
        self.assertEqual(
            cl.broken_links(self.root),
            ["index.html: ../otro.html (outside repo)"],
        )

    def test_links_inside_comments_are_ignored(self):
        write(
            self.root / "index.html",
            '<!-- <a href="unidades/u1.html">modelo</a> -->',
        )
        self.assertEqual(cl.broken_links(self.root), [])

    def test_git_dir_is_skipped(self):
        write(self.root / ".git/x.html", '<a href="nada.html">x</a>')
        self.assertEqual(cl.broken_links(self.root), [])


class StylesheetDriftTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.root = self.base / "CsDeDatos2anio"
        self.sibling = self.base / "Estadistica2anio"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def test_no_sibling_clone_passes(self):
        write(self.root / "assets/estilo.css", "a{}")
        self.assertIsNone(cl.stylesheet_drift(self.root))

    def test_identical_copies_pass(self):
        write(self.root / "assets/estilo.css", "a{}")
        write(self.sibling / "assets/estilo.css", "a{}")
        self.assertIsNone(cl.stylesheet_drift(self.root))

    def test_different_copies_are_reported(self):
        write(self.root / "assets/estilo.css", "a{}")
        write(self.sibling / "assets/estilo.css", "b{}")
        self.assertEqual(
            cl.stylesheet_drift(self.root),
            "assets/estilo.css differs from ../Estadistica2anio/assets/estilo.css",
        )

    def test_missing_own_copy_is_reported(self):
        write(self.sibling / "assets/estilo.css", "a{}")
        self.assertEqual(
            cl.stylesheet_drift(self.root),
            "assets/estilo.css missing (sibling has one)",
        )

    def test_unknown_repo_name_is_skipped(self):
        other = self.base / "OtroRepo"
        write(other / "assets/estilo.css", "a{}")
        write(self.sibling / "assets/estilo.css", "b{}")
        self.assertIsNone(cl.stylesheet_drift(other))


class MainTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "CsDeDatos2anio"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def run_main(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cl.main(self.root)
        return code, out.getvalue()

    def test_problems_exit_with_one(self):
        write(self.root / "index.html", '<a href="falta.html">x</a>')
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("index.html: falta.html (missing)", out)

    def test_clean_site_exits_with_zero(self):
        write(self.root / "index.html", '<a href="#arriba">x</a>')
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("OK: 1 HTML files checked", out)

    def test_missing_sibling_clone_prints_note(self):
        write(self.root / "index.html", '<a href="#arriba">x</a>')
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn(
            "note: ../Estadistica2anio/assets/estilo.css not found; "
            "stylesheet drift not checked",
            out,
        )


if __name__ == "__main__":
    unittest.main()
