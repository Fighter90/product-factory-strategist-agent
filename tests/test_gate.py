"""6 Pager защиты Gate 1: формат по умолчанию, каркас, линтер, подписи таблиц, DOCX.
Запуск: python3 -m unittest tests.test_gate"""
import os
import tempfile
import unittest
import zipfile
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="pfs-test-gate-")
os.environ["PFS_PROJECTS_DIR"] = TMP

from tools.pfs import check, docx, export, memo, project, sixpager_lint  # noqa: E402

GOOD = """# Школа: 6 Pager — Gate 1

| Поле | Значение |
|---|---|
| Проект | Подписка |
| Фронтмен (PM) | Руководитель продукта |
| Гейт и дата ревью | Gate 1, 2026-12-06 |
| Дата | 2026-12-06 |

## Executive Summary

Цель документа — представить итоги discovery. Просим одобрить стратегию и критерии успеха для Gate 2.

## Press Release

**Школа запускает подписку**

Родители платят помесячно.

## FAQ 1: What customer problem are you going to address? (Какую проблему решаем?)

Проблема — предоплата.

Таблица 9 — Сегменты

| Segment | Needs | Value proposition |
|---|---|---|
| Родители | Не платить вперёд | Помесячная оплата |

## FAQ 2: How does this product idea benefit the company? (Чем полезна?)

Таблица 9 — Прогноз

| Metrics | 2027 | 2028 | 2029 | Total |
|---|---|---|---|---|
| Output: выручка, млн руб. | 10 | 20 | 30 | 60 |
| Input: ученики, чел. | 100 | 200 | 300 | — |

## FAQ 3: Which stakeholders have signed off? (Кто согласовал?)

| Stakeholder department | Whom you have spoken to | Concerns, takeaways, agreements |
|---|---|---|
| Legal | Юрист | Без блокеров |

## FAQ 4: What are the risks? (Какие риски?)

| Risks | Blocking/Non blocking* | Mitigation Plan |
|---|---|---|
| Жалобы | Non blocking | Отмена в один клик |

## FAQ 5: What are the success criteria and estimated date for Gate 2? (Критерии успеха?)

| Hypothesis | Verification method | Success criteria |
|---|---|---|
| Выберут подписку | Предложение 10% заявок | Конверсия не ниже контроля |

**GATE2 date:** 2027-03-10

## FAQ 6: Do you have any requests between Gate 1 and Gate 2? (Какие запросы?)

Два разработчика.

## СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

## ПРИЛОЖЕНИЕ А Расчёты

Таблица 1 — Модель

| Метрика | I кв. |
|---|---|
| Платящие | 10 |
"""


class GateFormatTests(unittest.TestCase):
    def setUp(self):
        self.pdir = project.create("Гейт", "Что делать?", slug=f"gate-{self._testMethodName}")

    def test_default_and_detect(self):
        self.assertEqual(memo.fmt_of(self.pdir), "gate")
        self.assertEqual(memo.detect(GOOD), "gate")
        self.assertEqual(memo.detect("## FAQ-1. Анализ\n"), "faq")

    def test_skeleton_structure_and_red_linter(self):
        path = export.build_six_pager(self.pdir, with_calcs=False)
        text = path.read_text("utf-8")
        heads = [l[3:].split(":")[0] for l in text.splitlines() if l.startswith("## ")]
        self.assertEqual(heads[:8], ["Executive Summary", "Press Release"] + [f"FAQ {n}" for n in range(1, 7)])
        self.assertIn("| Segment | Needs | Value proposition |", text)
        self.assertIn("| Risks | Blocking/Non blocking* | Mitigation Plan |", text)
        self.assertIn("**GATE2 date:**", text)
        self.assertIn("(Какую проблему клиента мы решаем?", text)
        res = sixpager_lint.run(self.pdir)
        self.assertEqual(res["format"], "gate")
        self.assertTrue(res["errors"])  # слоты — ошибки, пока writer не написал текст

    def test_en_skeleton_has_english_questions(self):
        path = export.build_six_pager(self.pdir, with_calcs=False, lang="en")
        text = path.read_text("utf-8")
        self.assertIn("## FAQ 5: What are the success criteria and estimated date for Gate 2?", text)
        self.assertNotIn("(Каковы", text)

    def test_good_document_passes_structure(self):
        sp = self.pdir / "outputs" / "SIX_PAGER.md"
        sp.parent.mkdir(exist_ok=True)
        sp.write_text(GOOD, "utf-8")
        memo.refresh(sp, "ru")
        res = sixpager_lint.run(self.pdir)
        structural = [e for e in res["errors"] if "FAQ" in e or "раздел" in e or "Gate" in e]
        self.assertEqual(structural, [], res["errors"])
        self.assertFalse([e for e in res["errors"] if "гейт" in e.casefold()])

    def test_traffic_light_has_no_service_id(self):
        self.assertNotRegex(memo.traffic_light(self.pdir), r"D\d{3}")
        # ревизия зафиксирована и ошибок нет, но оценка 54 из 100 — не зелёный
        from unittest import mock
        from tools.pfs import check, core
        core.write_json(self.pdir / "outputs" / ".review_state.json", {"locked": True})
        for score, light in ((54, "жёлтый"), (95, "зелёный")):
            with mock.patch.object(check, "run", return_value={"errors": [], "score": score}):
                row = next(r for r in memo.traffic_light(self.pdir).splitlines() if "Доказательная база" in r)
            self.assertIn(light, row)
        # check обновляет сноски и оглавление, но оценку в готовом документе не переписывает
        import re
        sp = export.build_six_pager(self.pdir, with_calcs=False)
        old = re.sub(r"контроль качества \d+/100", "контроль качества 1/100", sp.read_text("utf-8"))
        self.assertIn("качества 1/100", old)
        sp.write_text(old, "utf-8")
        memo.refresh(sp, "ru", lights=False)
        self.assertIn("качества 1/100", sp.read_text("utf-8"))
        memo.refresh(sp, "ru")
        self.assertNotIn("качества 1/100", sp.read_text("utf-8"))

    def test_pack_points_to_gate_spec(self):
        export.build_six_pager(self.pdir, with_calcs=False)
        pack = (self.pdir / "outputs" / "six_pager_pack.md").read_text("utf-8")
        self.assertIn("SIX_PAGER_PROMPT_GATE.md", pack)

    def test_forecast_needs_output_and_input_rows(self):
        bad = GOOD.replace("| Input: ученики, чел. | 100 | 200 | 300 | — |\n", "")
        sp = self.pdir / "outputs" / "SIX_PAGER.md"
        sp.parent.mkdir(exist_ok=True)
        sp.write_text(bad, "utf-8")
        self.assertTrue(any("FAQ 2" in e for e in sixpager_lint.run(self.pdir)["errors"]))

    def test_lint_catches_missing_table_and_bad_gate2_date(self):
        bad = GOOD.replace("| Risks | Blocking/Non blocking* | Mitigation Plan |", "| Риск | Мера | Срок |") \
                  .replace("2027-03-10", "2027-09-01")
        sp = self.pdir / "outputs" / "SIX_PAGER.md"
        sp.parent.mkdir(exist_ok=True)
        sp.write_text(bad, "utf-8")
        errs = " | ".join(sixpager_lint.run(self.pdir)["errors"])
        self.assertIn("FAQ 4", errs)
        self.assertIn("GATE2 date", errs)
        sp.write_text(GOOD.replace("2027-03-10", "2027-02-31"), "utf-8")  # такой даты нет — замечание, а не падение
        self.assertIn("GATE2 date", " | ".join(sixpager_lint.run(self.pdir)["errors"]))

    def test_source_cited_only_in_appendix_is_cited(self):
        text = GOOD + "\n\n## ПРИЛОЖЕНИЕ А Расчёты\n\nДопущение [S999].\n"
        i = text.index("## СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")
        text = text[:i] + text[i:].replace("\n\n", "\n\n[^99]: Отчёт. — **S999**.\n", 1)
        sp = self.pdir / "outputs" / "SIX_PAGER.md"
        sp.parent.mkdir(exist_ok=True)
        sp.write_text(text, "utf-8")
        self.assertFalse([e for e in sixpager_lint.run(self.pdir)["errors"] if "лишние сноски" in e and "S999" in e])

    def test_language_warning_allows_gate_term(self):
        sp = self.pdir / "outputs" / "SIX_PAGER.md"
        sp.parent.mkdir(exist_ok=True)
        sp.write_text(GOOD, "utf-8")
        block = check.core.read_json(check.core.CONFIG / "quality_gate.json", {})["ru"]
        warns = check.language_warnings(self.pdir, block, lambda k, **kw: f"{k}:{kw.get('term', '')}")
        self.assertNotIn("warn_banned_term:гейт", warns)


class CaptionAndDocxTests(unittest.TestCase):
    def test_renumber_captions(self):
        out = memo.renumber_captions(GOOD)
        self.assertIn("Таблица 1 — Сегменты", out)
        self.assertIn("Таблица 2 — Прогноз", out)
        self.assertIn("Таблица А.1 — Модель", out)

    def test_docx_italic_and_lone_asterisk(self):
        xml = docx._runs("*Москва, 2027.* Примечание — * Blocking Risk")
        self.assertIn("<w:i/>", xml)
        self.assertIn("* Blocking Risk", xml)

    def test_docx_uses_author_captions_once(self):
        d = Path(TMP) / "gate.docx"
        docx.save(d, memo.renumber_captions(GOOD), gost=True)
        xml = zipfile.ZipFile(d).read("word/document.xml").decode("utf-8")
        self.assertEqual(xml.count("Таблица А.1"), 1)
        self.assertEqual(xml.count("Таблица 1 — Сегменты"), 1)
        self.assertNotIn("Таблица 1 — FAQ", xml)


if __name__ == "__main__":
    unittest.main()
