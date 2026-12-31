"""Вид документов: склейка мягких переносов, широкие таблицы на альбомном листе, роудмап со сроками из 04."""
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.pfs import docx, roadmap
from tools.pfs.xlsx import Workbook


def texts(xml):
    return ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in re.findall(r"<w:p>.*?</w:p>", xml)]


class SoftWraps(unittest.TestCase):
    def test_wrapped_lines_are_one_paragraph(self):
        xml = docx.md_to_docx_xml("Первая строка абзаца\nвторая строка.\n\n- пункт начат\n  и продолжен\n- второй пункт\n\n"
                                  "> цитата\n> продолжение\n")
        got = [t for t in texts(xml) if t]
        self.assertEqual(got, ["Первая строка абзаца вторая строка.", "• пункт начат и продолжен", "• второй пункт",
                               "цитата продолжение"])

    def test_labels_hard_breaks_and_code_stay_separate(self):
        got = [t for t in texts(docx.md_to_docx_xml("**Дата:** 2027\n**Автор:** PM\n\nстрока  \nдругая\n\n```\na\nb\n```\n")) if t]
        self.assertEqual(len(got), 6, got)


class WideTables(unittest.TestCase):
    def table(self, cols):
        row = "| " + " | ".join(f"колонка {i}" for i in range(cols)) + " |"
        return f"# Отчёт\n\n## Раздел\n\nТекст.\n\n## Вопросы\n\n{row}\n|{'---|' * cols}\n{row}\n\nПосле.\n"

    def test_wide_table_goes_landscape(self):
        xml = docx.md_to_docx_xml(self.table(9), gost=True)
        self.assertEqual(xml.count('w:orient="landscape"'), 1)
        self.assertEqual(xml.count("<w:titlePg/>"), 1)
        self.assertEqual(xml.count("<w:sectPr"), 3)

    def test_normal_table_stays_portrait(self):
        self.assertNotIn("landscape", docx.md_to_docx_xml(self.table(5), gost=True))

    def test_empty_column_is_dropped(self):
        self.assertEqual(docx._drop_empty_cols([["", "Вопрос"], ["", "Почему?"]]), [["Вопрос"], ["Почему?"]])


class RoadmapDates(unittest.TestCase):
    def test_timing_from_stage_name(self):
        self.assertEqual(roadmap._timing("Инициатива 1 (Q1 2027)"), ("2027-Q1", "2027-Q1"))
        self.assertEqual(roadmap._timing("Инициатива 4 (Q2–Q3 2027)"), ("2027-Q2", "2027-Q3"))
        self.assertEqual(roadmap._timing("Q4 2026 – Q1 2027"), ("2026-Q4", "2027-Q1"))
        self.assertEqual(roadmap._timing("2027-01-18 — 2027-01-29"), ("2027-01-18", "2027-01-29"))
        self.assertIsNone(roadmap._timing("Этап 1 (бета)"))

    def test_filled_cell_is_blank(self):
        with tempfile.TemporaryDirectory() as d:
            wb = Workbook()
            wb.sheet("Л").row({"fill": "blue"}, "x")
            with zipfile.ZipFile(wb.save(Path(d) / "a.xlsx")) as z:
                xml = z.read("xl/worksheets/sheet1.xml").decode()
        self.assertNotIn("None", xml)
        self.assertIn('orientation="landscape"', xml)


if __name__ == "__main__":
    unittest.main()
