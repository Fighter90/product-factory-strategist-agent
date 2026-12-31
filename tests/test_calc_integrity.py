"""Ошибки, найденные 31.12.2026 на стенде qa/runs100 (100 прогонов, пересчёт Excel в LibreOffice)."""
from __future__ import annotations

import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from tools.pfs import ab, calc, check, core, data, decisions, impact, review, sixpager_lint, sources
from tools.pfs.core import PfsError


def formulas(path: Path) -> dict[str, dict[str, str]]:
    """Лист → {ячейка: формула}."""
    z = zipfile.ZipFile(path)
    names = re.findall(r'<sheet [^>]*?name="([^"]*)"', z.read("xl/workbook.xml").decode())
    out = {}
    for i, name in enumerate(names, 1):
        xml = z.read(f"xl/worksheets/sheet{i}.xml").decode()
        out[name] = dict(re.findall(r'<c r="([A-Z]+\d+)"[^>]*><f[^>]*>([^<]*)</f>', xml))
    return out


class ExcelReferences(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_no_formula_points_at_itself(self):
        d = calc.DEFAULTS
        for name, build in (("unit_econ", calc.unit_econ), ("growth", calc.growth), ("market", calc.market), ("cohort", calc.cohort), ("options", calc.options)):
            wb = build(dict(d[name]))
            p = self.tmp / f"{name}.xlsx"
            wb.save(p)
            for sheet, cells in formulas(p).items():
                for ref, f in cells.items():
                    own = re.findall(r"(?<![!A-Z$'])\$?([A-Z]+)\$?(\d+)(?!\d)", re.sub(r"'[^']*'![$A-Z0-9:]+", "", f))
                    self.assertNotIn(ref, {c + r for c, r in own}, f"{name}/{sheet}!{ref} = {f}")

    def test_cohort_uses_its_own_row(self):
        p = self.tmp / "c.xlsx"
        calc.cohort({"sizes": [100, 200, 300], "retention": [1, 0.5]}).save(p)
        cells = next(v for k, v in formulas(p).items() if k == "Когорты")
        for ref, f in cells.items():
            row = re.search(r"\d+$", ref).group(0)
            same = re.findall(r"(?<![!A-Z$'])\$([A-Z]+)(\d+)", f)
            for _, r in same:
                self.assertEqual(r, row, f"{ref} = {f}")

    def test_sensitivity_grid_contains_the_project_point(self):
        for v in (0.005, 0.03, 0.08, 0.105, 0.15, 0.4):
            grid = calc._around(v, [0.04, 0.06, 0.08, 0.10, 0.12], 0.02, 1.0)
            self.assertIn(v, grid)
            self.assertTrue(all(x > 0 for x in grid) and grid == sorted(grid))

    def test_missing_cac_is_not_replaced_by_example(self):
        m = calc.unit_metrics({"arpu": 100, "vc_share": 0.2, "cac": None, "churn_month": 0.1})
        self.assertAlmostEqual(m["ltv"], 800)
        self.assertIsNone(m.get("ltv_cac"))

    def test_options_table_is_rectangular(self):
        t = calc.options_table(dict(calc.DEFAULTS["options"]))
        self.assertEqual(len({ln.count("|") for ln in t.splitlines()}), 1, t)

    def test_options_table_en_has_no_cyrillic(self):
        t = calc.options_table(dict(calc.DEFAULTS["options"]), "en")
        self.assertIsNone(re.search("[А-Яа-я]", t), t)


class NumberParsing(unittest.TestCase):
    def test_calc(self):
        for raw, v in (("0,105", 0.105), ("13,195", 13195), ("1,234.5", 1234.5), ("1,234,567.8", 1234567.8),
                       ("8,9", 8.9), ("22 500", 22500), ("1 234,5", 1234.5)):
            self.assertEqual(calc.parse_number(raw), v, raw)

    def test_lint_table_arithmetic(self):
        num = re.compile(sixpager_lint._NUM)
        for text, en, want in (("640.00 / 2,400.00", True, [640, 2400]), ("12 000 × 0,65", False, [12000, 0.65]),
                               ("1 / 0,105", False, [1, 0.105]), ("1,200,000 × 3", True, [1200000, 3])):
            self.assertEqual([sixpager_lint._val(m.group(0), en) for m in num.finditer(text)], want, text)


class SampleSize(unittest.TestCase):
    def test_uses_variance_of_both_groups(self):
        self.assertEqual(ab.sample_size(0.05, 0.05), 432)   # с одной базовой p было 299: мощность 65 %
        self.assertEqual(ab.sample_size(0.10, 0.01), 14749)  # пример карточки M-ab-test-design-template

    def test_effect_outside_zero_one(self):
        with self.assertRaises(PfsError):
            ab.sample_size(0.5, 0.6)


class SmallSample(unittest.TestCase):
    def test_student_quantile(self):
        for df, t in ((1, 12.706), (2, 4.303), (4, 2.776), (29, 2.045), (1000, 1.962)):
            self.assertAlmostEqual(data._t95(df), t, places=2)


class DecisionDates(unittest.TestCase):
    def test_russian_date_is_not_overdue(self):
        self.assertEqual(decisions._parse_commitment("Выгрузка | Аналитик | 15.01.2027", 1)["due"], "2027-01-15")
        self.assertFalse(decisions._reached("2027-01-15", "2026-12-31"))
        self.assertFalse(decisions._reached("I квартал", "2026-12-31"))

    def test_impossible_date_rejected(self):
        with self.assertRaises(PfsError):
            decisions._iso("31.02.2027", strict=True)

    def test_autopilot_only_proposes(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict("os.environ", {"PFS_AUTOPILOT": "1"}), \
                mock.patch.object(core, "log"):
            self.assertEqual(decisions.add(Path(t), "t", "d", "CPO", [])["status"], "proposed")
            decisions.set_status(Path(t), "D001", "accepted", "владелец утвердил")
            self.assertEqual(decisions.load(Path(t))[0]["status"], "accepted")


class Scaffold(unittest.TestCase):
    def take(self, text: str, lang: str = "ru") -> dict:
        d = Path(tempfile.mkdtemp())
        (d / "outputs").mkdir()
        core.write_json(d / "project.json", {"title": "t", "lang": lang})
        (d / "outputs" / "04_product_strategy.md").write_text(text, encoding="utf-8")
        return calc.scaffold(d)[0]

    def test_english_text(self):
        c = self.take("# Product strategy\n\n## Economics\n- ARPU $24 per month [C001]; variable costs 20% [C002]; "
                      "churn 5% per month [C003]; CAC $600 [C004].\n", "en")["unit_econ"]
        self.assertEqual((c["arpu"], c["vc_share"], c["churn_month"], c["cac"]), (24, 0.2, 0.05, 600))

    def test_annual_churn_is_not_monthly(self):
        c = self.take("# Продуктовая стратегия\n\n## Экономика\n- Отток 30% в год [C001].\n")["unit_econ"]
        self.assertIsNone(c["churn_month"])

    def test_percent_hint_shows_the_share_form(self):
        h = self.take("# Продуктовая стратегия\n\n## Экономика\n- Данных нет.\n")["unit_econ"]["_hints"]
        self.assertIn("0.25", h["vc_share"])


class LiveModelGuards(unittest.TestCase):
    """Ошибки живой модели (прогон Q01, 31.12.2026), которые конвейер обязан остановить."""

    def test_percent_written_as_share(self):
        with self.assertRaises(PfsError) as e:
            calc.validate({"unit_econ": {"vc_share": 25}, "cohort": {"retention": [100, 70]}, "market": {"tam_share": 60}})
        self.assertIn("0.25", str(e.exception))
        calc.validate({"unit_econ": {"vc_share": 0.25, "churn_month": None}, "growth": {"take_rate": 1, "mau_growth_month": -0.02}})

    def test_shipped_projects_have_valid_shares(self):
        for f in (core.ROOT / "projects").glob("*/calcs.json"):
            calc.validate(core.read_json(f, {}))

    def test_agent_text_is_not_a_public_source(self):
        d = Path(tempfile.mkdtemp())
        (d / "sources").mkdir()
        f = d / "sources" / "patterns.md"
        f.write_text("общие соображения", encoding="utf-8")
        for origin in (None, "public"):
            with self.assertRaises(PfsError):
                sources.require_origin(d, f, None, origin)
        sources.require_origin(d, f, None, "agent")
        sources.require_origin(d, f, "https://example.com", None)
        sources.require_origin(d, Path(tempfile.mkdtemp()) / "customer.md", None, None)

    def test_made_up_agreement(self):
        bad, ok = sixpager_lint._AGREED, sixpager_lint._AGREED_OK
        for row in ("Sales | CPO | повтор — согласовано", "Legal | CPO | approved"):
            self.assertTrue(bad.search(row) and not ok.search(row), row)
        for row in ("Sales | встреча не проведена | согласовано не раньше марта", "Legal | A. Smith | approved [S004]",
                    "Биллинг | продакт, обязательство K2 | согласовано"):
            self.assertTrue(ok.search(row), row)
        self.assertFalse(bad.search("Billing | — | цену предстоит согласовать"))

    def test_tag_list_is_understood(self):
        self.assertEqual(impact.split_tags("рост [C001, C004] и [S002;C010], но не [C001]"),
                         "рост [C001] [C004] и [S002] [C010], но не [C001]")
        for src, want in (("[C019,H3]", "[C019] [H3]"), ("[C017–C019]", "[C017] [C018] [C019]"),
                          ("[C024-порог]", "[C024] (порог)"), ("[S001: «цитата»]", "[S001] («цитата»)"),
                          ("[C011→C013]", "[C011]→[C013]"), ("[06, C025]", "[06] [C025]"), ("[C001–C090]", "[C001] [C090]"),
                          ("[C001]", "[C001]"), ("[S001 сайт](https://x.ru)", "[S001 сайт](https://x.ru)"),
                          ("[01, 02]", "[01, 02]"), ("[H1, H2]", "[H1, H2]"), ('["C001", "C002"]', '["C001", "C002"]')):
            self.assertEqual(impact.split_tags(src), want)
            self.assertEqual(impact.split_tags(want), want)

    def test_lock_survives_tag_rewrite(self):
        d = Path(tempfile.mkdtemp())
        (d / "outputs").mkdir()
        doc = d / "outputs" / "02_situation.md"
        doc.write_text("рост [C001,C004]\n", encoding="utf-8")
        review.lock(d)
        impact.normalize_tags(d)
        self.assertEqual(doc.read_text(encoding="utf-8"), "рост [C001] [C004]\n")
        self.assertEqual(review.changed(d), [])

    def test_made_up_table(self):
        d = Path(tempfile.mkdtemp())
        for x in ("outputs", "analysis"):
            (d / x).mkdir()
        (d / "analysis" / "orders.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (d / "outputs" / "02_situation.md").write_text("Повтор 70% (analysis/orders.csv) [C001]\n", encoding="utf-8")
        block, tr = {"documents": {"02_situation.md": {}}}, lambda k, **kw: k
        run = lambda srcs: check.unregistered_data(d, srcs, block, tr)
        self.assertEqual(len(run({})), 1)
        self.assertEqual(len(run({"S001": {"path": "sources/raw/orders.csv", "origin": "agent"}})), 1)
        self.assertEqual(run({"S001": {"path": "sources/raw/orders.csv", "origin": "own"}}), [])

    def test_foreign_script(self):
        self.assertTrue(check._CJK.search("список из二十 блюд"))
        self.assertFalse(check._CJK.search("₽ — «кавычки» ≥ 3 → №"))


if __name__ == "__main__":
    unittest.main()
