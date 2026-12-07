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
