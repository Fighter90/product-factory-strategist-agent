"""knowledge/ и site/ приходят из отдельных репозиториев через install.sh и не должны попадать в git
агента ни каталогом, ни симлинком: иначе `git clone` + install.sh падает на «File exists»."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RepoHygieneTests(unittest.TestCase):
    def test_knowledge_and_site_not_tracked(self):
        try:
            out = subprocess.run(["git", "ls-files", "--", "knowledge", "site"], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git недоступен")
        self.assertEqual(out.strip(), "", "knowledge/ или site/ попали в git агента")


if __name__ == "__main__":
    unittest.main()


class EnProjectSixPagerTests(unittest.TestCase):
    """EN-проект: основной SIX_PAGER.md английский, finish не создаёт второй SIX_PAGER_EN.md,
    project.json — без русских значений по умолчанию (находка сквозного прогона 2026-12-07)."""

    def test_en_project_defaults_are_english(self):
        import os, tempfile
        from tools.pfs import project
        with tempfile.TemporaryDirectory() as d:
            old = os.environ.get("PFS_PROJECTS_DIR")
            os.environ["PFS_PROJECTS_DIR"] = d
            try:
                pdir = project.create("Invoicing trial", "Why fewer trials convert?", lang="en")
                import json
                pj = json.loads((pdir / "project.json").read_text(encoding="utf-8"))
            finally:
                if old is None:
                    os.environ.pop("PFS_PROJECTS_DIR", None)
                else:
                    os.environ["PFS_PROJECTS_DIR"] = old
        self.assertEqual(pj["owner_role"], "product lead")
        self.assertNotRegex(pj["allowed_sources"]["note"], "[а-яё]")

    def test_finish_builds_en_copy_only_for_ru_projects(self):
        src = (ROOT / "tools" / "pfs" / "finish.py").read_text(encoding="utf-8")
        self.assertIn('if en and lang != "en":', src)


class EnSourceCardTests(unittest.TestCase):
    def test_source_card_labels_follow_project_language(self):
        from tools.pfs import sources
        rec = {"id": "S001", "title": "T", "origin": "public", "kind": "web", "url": "https://example.com",
               "retrieved": "2026-12-07", "published": None}
        en = sources._source_md(rec, "body", [], "en")
        ru = sources._source_md(rec, "body", [], "ru")
        self.assertIn("- Link/file: https://example.com", en)
        self.assertNotRegex(en.split("---")[0], "[а-яё]")
        self.assertIn("- Ссылка/файл: https://example.com", ru)

    def test_red_team_light_accepts_hyphenated_spelling(self):
        src = (ROOT / "tools" / "pfs" / "memo.py").read_text(encoding="utf-8")
        self.assertIn("red[ -]team", src)
