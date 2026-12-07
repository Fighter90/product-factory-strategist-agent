"""PRO-128: REGRESS-FINAL — охрана контрольных точек финального регресса подачи.

Требование кейса: бренды в материалах подачи запрещены. Демо подачи — «Связь
для близких и собственных устройств» (учебный рынок мобильного оператора);
прежнее демо с брендом заказчика (CVStart) из README/README_EN/SUBMISSION убрано.

Закреплённые контрольные точки (issue PRO-128):
1. README.md, README_EN.md, docs/SUBMISSION.md — упоминаний бренда CVStart
   и брендов конкурентов резюме-рынка нет (grep = 0).
2. README и README_EN — демо-разделы про одно и то же демо и карта пакета DEMO_README.md.
3. Относительные ссылки в README/README_EN/SUBMISSION живы (цели существуют).
4. Демо-проект в коммите завершён: все 12 шагов done/skipped, D001 accepted.
5. Видео-обзор RU/EN: ссылки в README и руководствах, обложки в assets/, старый video/ удалён.
6. BRIEF_RESPONSE: 5 частей; каждая строка с числами несёт тег источника
   ([C###]/[S###] или указатель раздела [NN]) — «все числа с тегами».

Запуск: python3 -m unittest tests.test_submission_brand_guard -v
"""
import json
import re
import shutil
import subprocess
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEMO = REPO / "projects" / "связь-для-близких-и-собственных-устройств"

# Документы подачи: бренды запрещены требованием кейса
SUBMISSION_DOCS = [REPO / "README.md", REPO / "README_EN.md", REPO / "docs" / "SUBMISSION.md"]

# Запрещённые бренды прежнего демо (регистронезависимо; короткие токены — по границе слова)
FORBIDDEN_BRANDS = [
    "cvstart", "career-ops", "cv_landing",
    "Zety", "Novoresume", "Kickresume", "Enhancv", "Rezi", "resume.io",
]

# Демо подачи: маркеры, обязанные быть в README RU и EN одновременно
DEMO_MARKERS_RU = ["projects/связь-для-близких-и-собственных-устройств", "DEMO_README.md"]
DEMO_MARKERS_EN = DEMO_MARKERS_RU  # одни и те же ссылки на карту пакета в обеих версиях README

# Тег источника/раздела: [C003], [S001,C009], [03,C], [06] — но не [15] ударов red team
_TAG = re.compile(r"\[(?=[^\]]*(?:[CS]\d{3}))([^\]]*)\]")

def _brand_hits(text: str) -> list[str]:
    hits = []
    low = text.lower()
    for brand in FORBIDDEN_BRANDS:
        if len(brand) <= 5:
            if re.search(r"\b" + re.escape(brand.lower()), low):
                hits.append(brand)
        elif brand.lower() in low:
            hits.append(brand)
    return hits


class SubmissionBrandGuardTests(unittest.TestCase):
    """Бренды в материалах подачи запрещены (PRO-128)."""

    def test_no_forbidden_brands_in_submission_docs(self):
        offenders = []
        for doc in SUBMISSION_DOCS:
            hits = _brand_hits(doc.read_text(encoding="utf-8"))
            if hits:
                offenders.append(f"{doc.name}: {', '.join(sorted(set(hits)))}")
        self.assertEqual(offenders, [],
                         "бренды в материалах подачи запрещены: " + "; ".join(offenders))

    def test_readme_has_no_demo_section(self):
        """PRO-133+руководитель: README без демо-секции — пакет в projects/связь…, материалы на сайте."""
        for name in ("README.md", "README_EN.md"):
            text = (REPO / name).read_text(encoding="utf-8")
            self.assertNotIn("## Демо-проект", text, f"{name}: демо-секция должна быть удалена")
            self.assertNotIn("## Demo project:", text, f"{name}: demo section must be removed")


class SubmissionLinksAliveTests(unittest.TestCase):
    """Относительные ссылки материалов подачи живы (PRO-128)."""

    @unittest.skipUnless((__import__("pathlib").Path(__file__).resolve().parents[1] / "knowledge" / "templates").is_dir(),
                         "нет knowledge/ — материалы подтягивает scripts/install.sh из приватного репо base")
    def test_relative_markdown_links_resolve(self):
        dead = []
        for doc in SUBMISSION_DOCS:
            base = doc.parent
            for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                target = m.group(1).split("#")[0].split("?")[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:")):
                    continue
                if not (base / target).exists():
                    dead.append(f"{doc.name} -> {target}")
        self.assertEqual(dead, [], "битые относительные ссылки: " + "; ".join(dead))


class DemoProjectFinishedTests(unittest.TestCase):
    """Демо-проект в коммите завершён: 12/12 шагов, D001 accepted (PRO-128)."""

    def test_demo_state_all_12_steps_done(self):
        from tools.pfs.core import STAGE_IDS
        state = json.loads((DEMO / "state.json").read_text(encoding="utf-8"))
        steps = state.get("steps", {})
        not_done = [sid for sid in STAGE_IDS
                    if steps.get(sid, {}).get("status") not in ("done", "skipped")]
        self.assertEqual(not_done, [],
                         f"демо не 12/12, не завершены шаги: {', '.join(not_done)}")

    def test_demo_decision_d001_accepted(self):
        rows = [json.loads(line) for line in
                (DEMO / "decisions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        d001 = [r for r in rows if r.get("id") == "D001"]
        self.assertTrue(d001, "нет D001 в decisions.jsonl демо")
        self.assertEqual(d001[-1].get("status"), "accepted", "D001 не в статусе accepted")


class DemoVideoTests(unittest.TestCase):
    """Видео-обзор RU/EN: ссылки в README и руководствах, обложки в репозитории.

    Сами mp4 живут на сайте (assets/video/ репозитория сайта), в репозитории агента — только обложки.
    """

    LINKS = {"README.md": "assets/video/strategist-ru.mp4", "README_EN.md": "assets/video/strategist-en.mp4",
             "docs/USER_GUIDE_RU.md": "assets/video/strategist-ru.mp4", "docs/USER_GUIDE_EN.md": "assets/video/strategist-en.mp4"}
    POSTERS = ["assets/video-ru-poster.jpg", "assets/video-en-poster.jpg"]

    def test_video_links_present(self):
        missing = [f for f, link in self.LINKS.items() if link not in (REPO / f).read_text(encoding="utf-8")]
        self.assertEqual(missing, [], f"нет ссылки на видео-обзор: {', '.join(missing)}")

    def test_posters_exist(self):
        missing = [p for p in self.POSTERS if not (REPO / p).is_file()]
        self.assertEqual(missing, [], f"нет обложек видео: {', '.join(missing)}")

    def test_old_videos_removed(self):
        self.assertFalse((REPO / "video").exists(), "старый каталог video/ должен быть удалён")


class BriefResponseGuardTests(unittest.TestCase):
    """BRIEF_RESPONSE: 5 частей, все числа с тегами (PRO-128)."""

    DOC = DEMO / "outputs" / "BRIEF_RESPONSE.md"

    def test_five_parts(self):
        parts = re.findall(r"^## Часть \d", self.DOC.read_text(encoding="utf-8"), flags=re.M)
        self.assertEqual(len(parts), 5, f"частей {len(parts)}, требуется 5")

    def test_every_number_line_is_tagged(self):
        untagged = []
        for i, line in enumerate(self.DOC.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue  # заголовки: «Часть N» — структура, не утверждение
            if re.search(r"(?<![\w./#-])\d+", line) and not _TAG.search(line):
                untagged.append(f"строка {i}: {stripped[:90]}")
        self.assertEqual(untagged, [],
                         "числа без тега источника в BRIEF_RESPONSE:\n" + "\n".join(untagged))


if __name__ == "__main__":
    unittest.main()
