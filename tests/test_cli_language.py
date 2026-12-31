"""Подтверждения CLI идут на языке проекта: в EN-проекте нет русских строк."""
import contextlib
import io
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from tools.pfs import cli

CYR = re.compile(r"[А-Яа-яЁё]")


class CliLanguage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = {k: os.environ.get(k) for k in ("PFS_PROJECTS_DIR", "PFS_PROJECT", "PFS_LANG")}
        os.environ["PFS_PROJECTS_DIR"] = self.tmp.name
        os.environ.pop("PFS_PROJECT", None)

    def tearDown(self):
        for k, v in self.old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                cli.main(list(argv))
            except SystemExit:
                pass
        return out.getvalue()

    def make(self, lang):
        self.run_cli("new", "--lang", lang, "Trial drop", "Why does the trial convert worse?")
        self.pdir = next(p for p in Path(self.tmp.name).iterdir() if (p / "project.json").exists())
        (self.pdir / "outputs").mkdir(exist_ok=True)
        text = self.pdir / "src.txt"
        text.write_text("Trials convert at 18 percent in the reference sample. " * 5, encoding="utf-8")
        self.run_cli("source", "add", "--text-file", str(text), "--title", "Reference")
        self.run_cli("claim", "add", "Trials convert at 18 percent", "--kind", "fact", "--source", "S001",
                     "--grade", "B", "--quote", "Trials convert at 18 percent")
        self.run_cli("decision", "add", "--title", "Test", "--decision", "Run it", "--owner", "PM",
                     "--grounds", "C001", "--metric", "conversion: 18% -> 20% @2027-03-01",
                     "--review", "2027-01-15", "--trigger", "below 18%", "--commit", "Launch | PM | 2027-01-10")

    def test_english_project_prints_english(self):
        self.make("en")
        for argv in (["list"], ["gap", "list"], ["question", "Who pays?"], ["review", "lock"], ["impact", "C001"],
                     ["claim", "list"], ["decision", "list"], ["decision", "due"],
                     ["decision", "status", "--id", "D001", "--status", "accepted"],
                     ["decision", "due", "--on", "2027-02-01"], ["decision", "rebase", "--id", "D001"],
                     ["decision", "rebase"], ["decision", "done", "--id", "D001", "--commitment", "K1"],
                     ["calc", "scaffold"], ["calc", "unit-econ"]):
            with self.subTest(" ".join(argv)):
                out = self.run_cli(*argv)
                self.assertTrue(out.strip(), "пустой вывод")
                self.assertIsNone(CYR.search(out), out[:400])

    def test_russian_project_keeps_russian(self):
        self.make("ru")
        self.assertIn("Вердикт review зафиксирован", self.run_cli("review", "lock"))
        self.assertIn("укажите решение через --id", self.run_cli("decision", "rebase"))
        self.assertIn("Влияние изменения C001", self.run_cli("impact", "C001"))


if __name__ == "__main__":
    unittest.main()
