"""Конвейер видео-обзора (scripts/video): тексты RU/EN согласованы, разбор проекта и журнала прогона работает."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "scripts" / "video"
sys.path.insert(0, str(V))
import prepare  # noqa: E402

SCHOOL = ROOT / "projects" / "детская-онлайн-школа-программирования-рост-2027"


class VideoTextTests(unittest.TestCase):
    def test_narration_scenes_match(self):
        ru = json.loads((V / "narr" / "ru.json").read_text(encoding="utf-8"))
        en = json.loads((V / "narr" / "en.json").read_text(encoding="utf-8"))
        self.assertEqual([s for s, _ in ru], [s for s, _ in en])
        scenes = (V / "scenes.html").read_text(encoding="utf-8")
        for s, _ in ru:
            self.assertIn(f'id="{s}"', scenes)

    def test_screen_texts_have_same_keys(self):
        ru = json.loads((V / "text" / "ru.json").read_text(encoding="utf-8"))
        en = json.loads((V / "text" / "en.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(ru), sorted(en))
        self.assertEqual(len(ru["steps"]), 12)


class PrepareTests(unittest.TestCase):
    def test_short_strips_tags(self):
        self.assertEqual(prepare.short("Рост 20% [C001], [S002] в год", 100), "Рост 20% в год")

    @unittest.skipUnless((SCHOOL / "outputs" / "03_options.md").exists(), "нет демо-проекта школы")
    def test_options_and_claims(self):
        opts, rt = prepare.parse_options(SCHOOL)
        self.assertTrue(2 <= len(opts) <= 4)
        self.assertEqual(sum(o["rec"] for o in opts), 1)
        self.assertTrue(rt)
        claims = prepare.pick_claims(SCHOOL)
        self.assertGreaterEqual(len({c["kind"] for c in claims}), 3)

    def test_parse_run(self):
        rows = [
            {"type": "system", "subtype": "init", "cwd": "/x/repo"},
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Шаг 1/12 · intake · бриф"},
                {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "python3 -m tools.pfs source add a.md"}}]}},
            {"type": "user", "timestamp": "2026-12-06T10:00:00Z", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "content": "Добавлен: S001 — тест"}]}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Шаг 2/12 · sources"}]}},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
            f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in rows))
        run = prepare.parse_run(f.name, "запрос")
        kinds = [e["kind"] for e in run["events"]]
        self.assertEqual(kinds, ["user", "ai", "tool", "res", "ai"])
        self.assertEqual(run["events"][2]["text"], "pfs source add a.md")
        self.assertEqual(run["counters"][-1]["src"], 1)
        self.assertEqual([m["step"] for m in run["stepmarks"]][:2], [1, 2])


if __name__ == "__main__":
    unittest.main()
