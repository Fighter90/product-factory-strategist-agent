"""pfs audit, claim annotate и перенос note/quote при supersede."""
import json
import tempfile
import unittest
from pathlib import Path

from tools.pfs import audit, claims, core

DEMO = sorted(p for p in (Path(__file__).resolve().parent.parent / "projects").glob("*/outputs/audit_expert.json"))


class AuditTest(unittest.TestCase):
    def test_120_criteria_in_12_groups(self):
        ids = [i[0] for i in audit.AUTO] + [i[0] for i in audit.EXPERT]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 120)
        for g in audit.GROUPS:
            self.assertEqual(sum(i[0] == g for i in ids), 10, g)

    def _empty(self, lang="ru"):
        d = Path(tempfile.mkdtemp())
        (d / "outputs").mkdir()
        (d / "project.json").write_text(json.dumps({"slug": "p", "title": "T", "lang": lang}), encoding="utf-8")
        return d

    def test_empty_project_passes_nothing_important(self):
        res = audit.run(self._empty())
        self.assertLess(res["pass"], 10)
        self.assertEqual(res["limit"], 0)

    def test_expert_needs_a_reason_and_limit_is_not_a_pass(self):
        d = self._empty("en")
        (d / "outputs" / "audit_expert.json").write_text(json.dumps({
            "L1": {"status": "pass", "why": ""}, "L2": {"status": "pass", "why": "because"},
            "L3": {"status": "limit", "why": "no data"}, "L4": {"status": "perfect", "why": "x"}}), encoding="utf-8")
        st = {i["id"]: i["status"] for i in audit.run(d)["items"]}
        self.assertEqual([st[f"L{n}"] for n in range(1, 6)], ["fail", "pass", "limit", "fail", "fail"])
        md = audit.report_md(audit.run(d))
        self.assertIn("needs the customer", md)
        self.assertNotRegex(md, "[А-Яа-я]")

    def test_published_cases(self):
        self.assertGreaterEqual(len(DEMO), 2)
        for p in DEMO:
            res = audit.run(p.parent.parent)
            failed = [i["id"] for i in res["items"] if i["status"] == "fail"]
            self.assertEqual(failed, [], p.parent.parent.name)
            self.assertEqual(res["limit"], 2)

    def test_origin_ignores_service_note(self):
        self.assertEqual(audit._origin({"note": "замещает C001: причина"}), "")
        self.assertEqual(audit._origin({"note": "выбрано агентом (замещает C001: причина)"}), "выбрано агентом")


class NoteQuoteTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / "sources").mkdir()
        (self.d / "sources" / "S001.md").write_text("The rate is **37.02%** today", encoding="utf-8")
        core.write_json(self.d / "project.json", {"slug": "p", "title": "T"})
        (self.d / "sources.jsonl").write_text(json.dumps({"id": "S001", "title": "t", "origin": "public"}) + "\n", encoding="utf-8")

    def test_supersede_keeps_note_and_quote(self):
        a = claims.add(self.d, "Доля 37%", "fact", ["S001"], quote="The rate is 37.02%", grade="B")
        b = claims.supersede(self.d, a["id"], "Доля 37,02%", reason="уточнено", note="из опроса", quote="37.02%")
        self.assertEqual(b["quote"], "37.02%")
        self.assertTrue(b["note"].startswith("из опроса"))
        self.assertIn(f"замещает {a['id']}: уточнено", b["note"])

    def test_annotate_checks_quote(self):
        a = claims.add(self.d, "Доля 37%", "fact", ["S001"], grade="B")
        with self.assertRaises(core.PfsError):
            claims.annotate(self.d, a["id"], quote="The rate is 99%")
        with self.assertRaises(core.PfsError):
            claims.annotate(self.d, a["id"])
        got = claims.annotate(self.d, a["id"], note="проверено", quote="rate is 37.02%")
        self.assertEqual((got["text"], got["note"], got["quote"]), ("Доля 37%", "проверено", "rate is 37.02%"))


if __name__ == "__main__":
    unittest.main()
