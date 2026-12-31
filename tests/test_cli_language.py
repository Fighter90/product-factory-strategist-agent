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
        self.run_cli("source", "add", "--text-file", str(text), "--title", "Reference", "--origin", "own")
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

    def test_data_errors_and_scaffold_in_english(self):
        self.make("en")
        csv = Path(self.tmp.name) / "e.csv"
        csv.write_text("user,date,event\n" + "".join(
            f"u{i},2026-0{8 + i % 2}-1{i % 9},{e}\n" for i in range(30) for e in ("visit", "pay")), encoding="utf-8")
        for argv in (["data", "profile", str(csv)], ["data", "cohort", str(csv), "--user", "user", "--date", "date"],
                     ["data", "funnel", str(csv), "--steps", "visit,pay", "--user", "user"],
                     ["data", "funnel", str(csv), "--steps", "x,y", "--user", "user"],
                     ["data", "stats", str(csv), "--col", "date"], ["data", "cohort", str(csv)],
                     ["claim", "add", "No source", "--kind", "fact"], ["claim", "add", "x", "--kind", "fact", "--source", "S999"],
                     ["source", "show", "S001"], ["source", "add", "http://127.0.0.1/"], ["roadmap"], ["models"],
                     ["ab", "--hypothesis", "C999", "--metric", "m"], ["status"], ["next"], ["doctor"]):
            with self.subTest(" ".join(argv)):
                out = self.run_cli(*argv)
                self.assertTrue(out.strip(), "пустой вывод")
                self.assertEqual([ln for ln in out.splitlines() if CYR.search(ln)], [])
        self.run_cli("export", "--six-pager")
        text = (self.pdir / "outputs" / "SIX_PAGER.md").read_text(encoding="utf-8")
        self.assertIsNone(CYR.search(text), [ln for ln in text.splitlines() if CYR.search(ln)][:3])

    def test_russian_project_keeps_russian(self):
        self.make("ru")
        self.assertIn("Вердикт review зафиксирован", self.run_cli("review", "lock"))
        self.assertIn("укажите решение через --id", self.run_cli("decision", "rebase"))
        self.assertIn("Влияние изменения C001", self.run_cli("impact", "C001"))


if __name__ == "__main__":
    unittest.main()
