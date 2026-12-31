"""Excel-приложения английского проекта: подписи, имена листов, ссылки формул и валюта."""
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.pfs import calc, roadmap, xlsx, xlsx_en

CYR = re.compile("[А-Яа-яЁё]")


def _texts(path):
    with zipfile.ZipFile(path) as z:
        return "\n".join(z.read(n).decode("utf-8") for n in z.namelist()
                         if n.startswith("xl/worksheets") or n == "xl/workbook.xml")


class XlsxEnTest(unittest.TestCase):
    def project(self, lang, cfg):
        d = Path(tempfile.mkdtemp())
        (d / "outputs").mkdir()
        (d / "project.json").write_text(json.dumps({"slug": "p", "title": "T", "lang": lang}), encoding="utf-8")
        (d / "calcs.json").write_text(json.dumps(cfg), encoding="utf-8")
        return d

    CFG = {
        "unit_econ": {"arpu": 40, "vc_share": 0.2, "cac": 300, "churn_month": 0.03, "note": "n",
                      "tiers": [{"name": "Pro", "price": 40, "share": 1}], "cr_free_paid": 0.1,
                      "scenarios": {"base": {"churn_month": 0.03}}},
        "growth": {"mau_start": 1000}, "cohort": {"sizes": [10, 20]},
        "funnel": {"steps": [{"value": 10}, {"value": 5}]},
        "market": {"pam": 1000, "pestel": {"political": [["Rule", "↑", 2, "high", "threat", "audit"]]}},
        "options": {"note": "n", "criteria": [{"weight": 1, "filter": 2}, {"weight": 1}],
                    "variants": [{"scores": [1, 1]}, {"scores": [3, 3]}]},
    }

    def test_every_label_is_english(self):
        d = self.project("en", self.CFG)
        paths = calc.run(d, "all") + calc.run(d, "options")[:1]
        self.assertEqual(len(paths), 5)
        for p in paths:
            body = _texts(p)
            self.assertIsNone(CYR.search(body), f"{p.name}: {CYR.search(body) and body[CYR.search(body).start()-40:][:120]}")
            self.assertNotIn("₽", body)
        self.assertIn("$/month", _texts(d / "outputs/attachments/unit_economics.xlsx"))

    def test_formulas_point_to_renamed_sheets(self):
        d = self.project("en", self.CFG)
        for p in calc.run(d, "all"):
            names = set(xlsx.sheet_names(p))
            for ref in re.findall(r"<f>[^<]*?\'([^\']+)\'!", _texts(p)):
                self.assertIn(ref, names)

    def test_russian_books_unchanged_and_currency_override(self):
        d = self.project("ru", self.CFG)
        calc.run(d, "unit-econ")
        self.assertIn("₽/мес", _texts(d / "outputs/attachments/unit_economics.xlsx"))
        d = self.project("en", {**self.CFG, "currency": "€"})
        calc.run(d, "unit-econ")
        self.assertIn("€/month", _texts(d / "outputs/attachments/unit_economics.xlsx"))

    def test_currency_from_strategy(self):
        d = self.project("en", {})
        (d / "outputs/04_product_strategy.md").write_text("# S\n$ text\n## Economics\nARPU £12\n", encoding="utf-8")
        self.assertEqual(xlsx_en.currency(d, {}, "en"), "£")

    def test_roadmap_english(self):
        d = self.project("en", {})
        (d / "roadmap.json").write_text(json.dumps({"projects": [{
            "name": "A", "start": "2027-Q1", "end": "2027-Q2", "status": "план",
            "features": [{"name": "f", "start": "2027-Q1", "end": "2027-Q1", "status": "риск"}]}]}), encoding="utf-8")
        self.assertIsNone(CYR.search(_texts(roadmap.run(d))))

    def test_fill_colours_are_argb(self):
        for rgb in xlsx.STYLE_FILLS.values():
            self.assertRegex(rgb, r"^[0-9A-F]{8}$")
