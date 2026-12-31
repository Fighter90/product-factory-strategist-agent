"""Заголовок страницы без подписей SVG-иконок; даты в DOCX не рвутся на переносе."""
import unittest

from tools.pfs import docx, extract


class TitlesDatesTest(unittest.TestCase):
    def test_svg_titles_do_not_leak(self):
        html = "<html><head><title>How habits form | BPS</title></head><body><svg><title>Facebook</title></svg>text</body></html>"
        self.assertEqual(extract.html_to_text(html)[0], "How habits form | BPS")

    def test_iso_dates_use_non_breaking_hyphen(self):
        self.assertIn("2027\u201104\u201115", docx._runs("Gate 2 on 2027-04-15."))
        self.assertIn("https://a.b/2027-04-15/x", docx._runs("see https://a.b/2027-04-15/x"))


if __name__ == "__main__":
    unittest.main()
