#!/usr/bin/env python3
"""Регресс агента на наборе запросов руководителя (qa/queries/queries.json).

Для каждого запроса проверяется то, что агент делает до первого обращения к модели:
  route — выбран ожидаемый сценарий (для пустых запросов — честная низкая уверенность);
  kb    — в первых пяти результатах поиска есть профильная карта, и язык карты совпадает с языком запроса;
  flow  — настоящие команды CLI: new → route → questions → step → status → next → check без сбоев,
          а исходный запрос сохранён в брифе дословно.

Запуск: python3 qa/queries/run_queries.py [--json файл] [--no-flow]
Код выхода 0 — все запросы прошли. Сеть и модель не нужны, проекты создаются во временном каталоге.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.pfs import kb, route  # noqa: E402

# профильные карты сценария: любая из них — верный ответ поиска наравне с картами запроса
FAMILY = {
    "retention": ["retention-curves", "retention-winback", "metric-drop-diagnosis"],
    "go_to_market": ["gtm-launch", "gtm-market-entry", "crossing-chasm", "b2b-validation"],
    "messaging": ["positioning-dunford", "message-house"],
    "monetization": ["pricing-ladder", "van-westendorp", "platform-economics"],
    "activation": ["metric-drop-diagnosis", "ux-heuristics", "ab-testing"],
    "growth": ["north-star-playbook", "roadmap", "prioritization-ricews", "product-lifecycle-strategy"],
    "keep_or_kill": ["product-lifecycle-strategy", "pnl-product-finance"],
}


def check_route(q: dict) -> tuple[bool, str]:
    r = route.route(q["q"])
    if q["expect"] == "low":
        return r["confidence"] == "low", f"{r['scenario']}/{r['confidence']}"
    ok = r["scenario"] in [q["expect"], *q.get("also", [])]
    if q["set"] in ("control", "fresh"):  # контроль: верный сценарий или честное «не уверен»
        ok = ok or r["confidence"] == "low"
    return ok, f"{r['scenario']}/{r['confidence']}"


def confident_wrong(q: dict) -> bool:
    """Худшая ошибка: сценарий неверный, а уверенность не низкая — агент не переспросит."""
    r = route.route(q["q"])
    return r["confidence"] != "low" and r["scenario"] not in [q["expect"], *q.get("also", [])]


def check_kb(q: dict) -> tuple[bool | None, str]:
    if not q["cards"]:
        return None, "—"
    want = set(q["cards"]) | {"M-" + c for c in FAMILY.get(q["expect"], [])}
    try:  # сценарий уже закреплён агентом — так поиск работает в реальном прогоне
        res = kb.search(q["q"], k=5, lang=q["lang"], scenario=q["expect"])
    except TypeError:  # версия до 1.6: поиск без языка
        res = kb.search(q["q"], k=5)
    ids = [r["id"] for r in res]
    folder = "methods_en/" if q["lang"] == "en" else "methods/"
    good = [r["id"] for r in res if r["id"] in want and folder in r["path"]]
    return bool(good), ", ".join(ids)


def pfs(env: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "tools.pfs", *args], cwd=ROOT, env=env, text=True,
                          capture_output=True, timeout=180)


def check_flow(q: dict, tmp: Path) -> tuple[bool, str]:
    pdir = tmp / q["id"]
    env = {**os.environ, "PFS_PROJECTS_DIR": str(pdir), "PYTHONIOENCODING": "utf-8"}
    pdir.mkdir(parents=True)
    steps = [("new", "--lang", q["lang"], q["q"][:60], q["q"]), ("route", q["q"]), ("questions", "intake"),
             ("step", "intake", "in_progress"), ("status",), ("next",), ("check",)]
    for s in steps:
        r = pfs(env, *s)
        if r.returncode != 0 or "Traceback" in r.stderr:
            return False, f"{s[0]}: код {r.returncode}: {(r.stderr or r.stdout).strip()[-160:]}"
    briefs = list(pdir.glob("*/outputs/00_brief.md"))
    if len(briefs) != 1 or q["q"] not in briefs[0].read_text(encoding="utf-8"):
        return False, "запрос не сохранён в брифе дословно"
    return True, "ok"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--no-flow", action="store_true")
    a = ap.parse_args()
    qs = json.loads((Path(__file__).parent / "queries.json").read_text(encoding="utf-8"))["queries"]
    t0, rows = time.time(), []
    with tempfile.TemporaryDirectory(prefix="pfs-q-") as tmp:
        for q in qs:
            rt, rt_d = check_route(q)
            k, k_d = check_kb(q)
            fl, fl_d = (None, "—") if a.no_flow else check_flow(q, Path(tmp))
            rows.append({"id": q["id"], "set": q["set"], "lang": q["lang"], "q": q["q"], "expect": q["expect"],
                         "route": rt, "route_got": rt_d, "kb": k, "kb_got": k_d, "flow": fl, "flow_got": fl_d})
            bad = [n for n, v in (("route", rt), ("kb", k), ("flow", fl)) if v is False]
            if bad:
                print(f"✗ {q['id']} {'+'.join(bad)}: {q['q'][:70]}\n    ждали {q['expect']}, получили {rt_d}; карты: {k_d}; {fl_d}")
    summary = {}
    for s in ("dev", "holdout", "blind", "edge", "control", "fresh", "all"):
        part = [r for r in rows if s in (r["set"], "all")]
        summary[s] = {m: [sum(1 for r in part if r[m]), sum(1 for r in part if r[m] is not None)]
                      for m in ("route", "kb", "flow")}
        print(f"{s:8} " + "  ".join(f"{m} {v[0]}/{v[1]}" for m, v in summary[s].items()))
    wrong = [q["id"] for q in qs if confident_wrong(q)]
    ctl = [q for q in qs if q["set"] in ("control", "fresh")]
    exact = sum(1 for q in ctl if route.route(q["q"])["scenario"] == q["expect"])
    print(f"control и fresh: словарь точно угадан сценарий {exact}/{len(ctl)}, остальное — выбор агента")
    print(f"уверенных ошибок маршрута: {len(wrong)} {wrong or ''}")
    meta = {"confident_wrong": wrong, "host": platform.node(), "python": platform.python_version(), "seconds": round(time.time() - t0, 1)}
    print(meta)
    if a.json:
        Path(a.json).write_text(json.dumps({"meta": meta, "summary": summary, "rows": rows}, ensure_ascii=False, indent=1),
                                encoding="utf-8")
    return 0 if all(v[0] == v[1] for v in summary["all"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
