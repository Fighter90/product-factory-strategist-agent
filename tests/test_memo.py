"""Меморандум (narrative memo) + оформление ГОСТ 7.32: каркас, формат проекта, линтер, DOCX.
Запуск: python3 -m unittest tests.test_memo"""
import json
import os
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="pfs-test-memo-")
os.environ["PFS_PROJECTS_DIR"] = TMP

from tools.pfs import docx, export, memo, project, sixpager_lint  # noqa: E402

_PREV = None


def setUpModule():
    global _PREV
    _PREV = os.environ.pop("PFS_SIX_PAGER_FORMAT", None)


def tearDownModule():
    if _PREV is not None:
        os.environ["PFS_SIX_PAGER_FORMAT"] = _PREV


class FormatTests(unittest.TestCase):
    def test_new_project_defaults_to_gate(self):
        pdir = project.create("Мемо по умолчанию", "Кому продавать?", slug="memo-default")
        self.assertEqual(json.loads((pdir / "project.json").read_text("utf-8"))["six_pager_format"], "gate")
        self.assertEqual(memo.fmt_of(pdir), "gate")

    def test_legacy_project_without_key_is_faq(self):
        pdir = project.create("Старый", "Что делать?", slug="memo-legacy")
        pj = pdir / "project.json"
        data = json.loads(pj.read_text("utf-8"))
        data.pop("six_pager_format")
        pj.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
        self.assertEqual(memo.fmt_of(pdir), "faq")
        memo.set_fmt(pdir, "memo")
        self.assertEqual(memo.fmt_of(pdir), "memo")

    def test_detect(self):
        self.assertEqual(memo.detect("## РЕФЕРАТ\n\n## ВВЕДЕНИЕ\n"), "memo")
        self.assertEqual(memo.detect("## ABSTRACT\n\n## INTRODUCTION\n"), "memo")
        self.assertEqual(memo.detect("## FAQ-1. Анализ текущего состояния\n"), "faq")
        self.assertIsNone(memo.detect("# Просто текст"))


class SkeletonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pdir = project.create("Мемо каркас", "Почему падает удержание?", slug="memo-skel")
        memo.set_fmt(cls.pdir, "memo")
        cls.path = export.build_six_pager(cls.pdir, with_calcs=False)
        cls.text = cls.path.read_text("utf-8")

    def test_structure_in_gost_order(self):
        heads = [l[3:].strip() for l in self.text.splitlines() if l.startswith("## ")]
        pos = []
        for h in memo.H2_RU:
            hit = [i for i, x in enumerate(heads) if x.startswith(h)]
            self.assertTrue(hit, f"нет раздела {h}")
            pos.append(hit[0])
        self.assertEqual(pos, sorted(pos), "разделы не в порядке ГОСТ")
        for sub in ("### 4.1", "### 6.5", "### 7.3"):
            self.assertIn(sub, self.text)

    def test_computed_parts(self):
        self.assertIn(memo.VOLUME_MARK, self.text)
        self.assertIn(memo.TOC_MARK, self.text)
        self.assertRegex(self.text, r"(зелёный|жёлтый|красный)")
        toc = self.text.split("## СОДЕРЖАНИЕ", 1)[1].split("\n## ", 1)[0]
        self.assertIn("ВВЕДЕНИЕ", toc)
        self.assertIn("1 Пресс-релиз", toc)

    def test_skeleton_is_red_for_linter(self):
        res = sixpager_lint.run(self.pdir)
        self.assertTrue(res["checked"])
        self.assertEqual(res["format"], "memo")
        self.assertTrue(res["errors"], "каркас со слотами не должен проходить линтер")

    def test_refresh_recomputes_toc(self):
        p = self.pdir / "outputs" / "SIX_PAGER.md"
        txt = p.read_text("utf-8").replace("## ЗАКЛЮЧЕНИЕ", "## ЗАКЛЮЧЕНИЕ\n\nСлово " * 1, 1)
        txt = re.sub(r"(## СОДЕРЖАНИЕ\n)(.*?)(\n## )", r"\1\n" + memo.TOC_MARK + r"\n\n- устарело\n\3", txt,
                     count=1, flags=re.S)
        p.write_text(txt, "utf-8")
        memo.refresh(p, "ru")
        new = p.read_text("utf-8")
        self.assertNotIn("- устарело", new)
        self.assertIn("ЗАКЛЮЧЕНИЕ", new.split("## СОДЕРЖАНИЕ", 1)[1].split("\n## ", 1)[0])

    def test_en_skeleton_has_no_cyrillic_headings(self):
        path = export.build_six_pager(self.pdir, with_calcs=False, lang="en")
        en = path.read_text("utf-8")
        for h in memo.H2_EN:
            self.assertIn("## " + h, en)


class LintMemoRulesTests(unittest.TestCase):
    def setUp(self):
        self.pdir = project.create("Мемо линтер", "Что делать?", slug=f"memo-lint-{self._testMethodName}")
        memo.set_fmt(self.pdir, "memo")
        export.build_six_pager(self.pdir, with_calcs=False)
        self.p = self.pdir / "outputs" / "SIX_PAGER.md"

    def _errors(self):
        return "\n".join(e if isinstance(e, str) else json.dumps(e, ensure_ascii=False)
                         for e in sixpager_lint.run(self.pdir)["errors"])

    def test_missing_section_is_error(self):
        t = self.p.read_text("utf-8").replace("## 3 Принципы", "## 3 Что-то другое")
        self.p.write_text(t, "utf-8")
        self.assertIn("3 Принципы", self._errors())

    def test_keywords_count(self):
        t = self.p.read_text("utf-8")
        t = re.sub(r"КЛЮЧЕВЫЕ СЛОВА:[^\n]*", "КЛЮЧЕВЫЕ СЛОВА: РОСТ, ЦЕНА", t)
        self.p.write_text(t, "utf-8")
        self.assertRegex(self._errors(), r"(?i)ключев")


class GostDocxTests(unittest.TestCase):
    MD = """# Стратегический меморандум

| | |
|---|---|
| Автор | Руководитель продукта |
| Дата | 2026-12-06 |

## РЕФЕРАТ

КЛЮЧЕВЫЕ СЛОВА: УДЕРЖАНИЕ, КОГОРТА, ПОДПИСКА, ЦЕНА, СЕГМЕНТ

Текст реферата со ссылкой[^1]. Группа ссылок [^1][^2][^3][^5].

## СОДЕРЖАНИЕ

<!-- gost:toc -->

- ВВЕДЕНИЕ
- 1 Пресс-релиз

## ВВЕДЕНИЕ

Абзац введения.

## 1 Пресс-релиз

| Показатель | Значение |
|---|---|
| Удержание M1 | 42 % |

## СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

[^1]: Отчёт / издатель. — 2026. — [Электронный ресурс]. — URL: https://example.com (дата обращения: 01.12.2026). — **S001**.

## ПРИЛОЖЕНИЕ А Расчёты

### Вопрос приложения?

| Модель | Файл |
|---|---|
| Юнит-экономика | unit.xlsx |
"""

    @classmethod
    def setUpClass(cls):
        d = Path(tempfile.mkdtemp(prefix="pfs-gost-"))
        src = d / "SIX_PAGER.md"
        src.write_text(cls.MD, "utf-8")
        cls.out = docx.convert(src, gost=True)
        with zipfile.ZipFile(cls.out) as z:
            cls.doc = z.read("word/document.xml").decode("utf-8")
            cls.styles = z.read("word/styles.xml").decode("utf-8")
            cls.rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
            cls.names = z.namelist()

    def test_styles_linked(self):
        self.assertIn("styles.xml", self.rels)  # без связи Word/LibreOffice игнорируют стили
        self.assertIn("footer", self.rels)

    def test_gost_typography_and_margins(self):
        self.assertIn("Times New Roman", self.styles)
        self.assertIn('w:line="360"', self.styles)  # интервал 1,5
        self.assertIn('w:left="1701"', self.doc)    # 30 мм
        self.assertIn('w:right="851"', self.doc)    # 15 мм
        self.assertIn('w:top="1134"', self.doc)     # 20 мм

    def test_refs_captions_toc(self):
        self.assertIn("[1]", self.doc)
        self.assertNotIn("[^1]", self.doc)
        self.assertIn("Таблица 1 —", self.doc)
        self.assertNotIn("Таблица 2 —", self.doc)  # титульная таблица без подписи
        self.assertIn("TOC", self.doc)
        self.assertIn("PAGE", "".join(self.names) + self.doc + "".join(
            zipfile.ZipFile(self.out).read(n).decode("utf-8") for n in self.names if "footer" in n))

    def test_compact_ref_ranges(self):
        self.assertEqual(docx._compact_refs([3, 1, 2, 5, 2]), "1–3, 5")
        self.assertEqual(docx._compact_refs([1, 2]), "1, 2")
        self.assertIn("[1–3, 5]", self.doc)

    def test_bibliography_left_and_title_year(self):
        self.assertIn('w:styleId="Bibliography"', self.styles)
        self.assertNotIn("S001", self.doc)  # служебный ID источника — не в документ комитета
        self.assertIn('<w:pStyle w:val="Bibliography"/>', self.doc)
        self.assertIn('<w:pStyle w:val="TitleYear"/></w:pPr><w:r><w:t xml:space="preserve">2026<', self.doc)

    def test_caption_case_and_appendix_numbering(self):
        self.assertIn("Таблица 1 — Пресс-релиз", self.doc)
        self.assertIn("Таблица А.1 — Вопрос приложения?", self.doc)
        self.assertNotIn("Таблица 2 —", self.doc)

    def test_toc_skips_appendix_subsections(self):
        toc = memo._toc(self.MD)
        self.assertIn("- ПРИЛОЖЕНИЕ А Расчёты", toc)
        self.assertNotIn("Вопрос приложения", toc)

    def test_volume_line_exact_pages(self):
        line = memo._volume_line(self.MD, "ru", 7)
        self.assertTrue(line.startswith("Документ: 7 с., 2 табл."), line)  # титульная таблица не в счёт

    def test_broken_soffice_reports_reason(self):
        from unittest import mock
        with mock.patch.object(docx, "soffice_path", return_value=None):
            self.assertIsNone(docx.to_pdf(self.out))
        self.assertIn("LibreOffice", docx.PDF_SKIP_REASON)

    def test_autodetect_gost_for_memo(self):
        d = Path(tempfile.mkdtemp(prefix="pfs-gost2-"))
        src = d / "SIX_PAGER.md"
        src.write_text(self.MD, "utf-8")
        out = docx.convert(src)
        with zipfile.ZipFile(out) as z:
            self.assertIn('w:left="1701"', z.read("word/document.xml").decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
