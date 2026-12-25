"""cli.py testleri."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from mdpeek import cli


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.md = os.path.join(self.tmp.name, "not.md")
        with open(self.md, "w", encoding="utf-8") as handle:
            handle.write("# Başlık\n\n**kalın** metin\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = cli.main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_full_document(self):
        code, out, _ = self.run_cli([self.md])
        self.assertEqual(code, 0)
        self.assertIn("<!doctype html>", out)
        self.assertIn("<title>not</title>", out)
        self.assertIn("<strong>kalın</strong>", out)

    def test_custom_title(self):
        code, out, _ = self.run_cli([self.md, "--title", "Özel"])
        self.assertEqual(code, 0)
        self.assertIn("<title>Özel</title>", out)

    def test_fragment_mode(self):
        code, out, _ = self.run_cli([self.md, "--fragment"])
        self.assertEqual(code, 0)
        self.assertNotIn("<html", out)
        self.assertIn("<h1>Başlık</h1>", out)

    def test_output_file(self):
        target = os.path.join(self.tmp.name, "out.html")
        code, _, err = self.run_cli([self.md, "-o", target])
        self.assertEqual(code, 0)
        self.assertIn("yazıldı", err)
        with open(target, encoding="utf-8") as handle:
            self.assertIn("<h1>Başlık</h1>", handle.read())

    def test_missing_file(self):
        code, _, err = self.run_cli([os.path.join(self.tmp.name, "yok.md")])
        self.assertEqual(code, 1)
        self.assertIn("okunamadı", err)


if __name__ == "__main__":
    unittest.main()
