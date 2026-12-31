"""Поддержка решений: основания, ответственные, показатели, условия пересмотра, обязательства."""
from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from . import claims as claims_mod, core, sources as src_mod
from .core import PfsError


def load(pdir: Path) -> list[dict]:
    return core.read_jsonl(pdir / "decisions.jsonl")


STATUSES = ("proposed", "accepted", "revisit", "rejected", "superseded", "closed")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _iso(v: str | None, strict: bool = False) -> str | None:
    """«15.01.2027» → «2027-01-15»: сроки сравниваются как строки ISO. Срок словами («II квартал»)
    остаётся как есть и в просроченные не попадает; strict — нужна именно дата."""
    v = (v or "").strip()
    if not v:
        return None
    m = re.match(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$", v)
    iso = f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else v
    if _ISO.match(iso):
        try:
            date.fromisoformat(iso)
            return iso
        except ValueError:
            raise PfsError(f"Даты {v} нет в календаре / no such date: {v}") from None
    if strict:
        raise PfsError(f"Дата пересмотра: нужна ГГГГ-ММ-ДД или ДД.ММ.ГГГГ, получено «{v}» / review date must be YYYY-MM-DD")
    return v


def _iso_quiet(v: str | None) -> str | None:
    """То же для уже записанных решений: старый реестр с кривой датой не роняет команду."""
    try:
        return _iso(v)
    except PfsError:
        return None


def _reached(v: str | None, today: str) -> bool:
    return bool(v and _ISO.match(v) and v <= today)


def _parse_metric(s: str) -> dict:
    # "Удержание M1: 38% -> 45% @2027-03-01"
    name, _, rest = s.partition(":")
    target_part, _, by = rest.partition("@")
    base, _, target = target_part.partition("->")
    return {"name": name.strip(), "baseline": base.strip(), "target": target.strip(), "by": _iso(by)}


def _parse_commitment(s: str, idx: int) -> dict:
    what, owner, due = (s.split("|") + ["", ""])[:3]
    return {"id": f"K{idx}", "what": what.strip(), "owner": owner.strip() or None, "due": _iso(due), "status": "open"}


def add(pdir: Path, title: str, decision: str, owner: str, grounds: list[str], option: str | None = None,
        metrics: list[str] | None = None, review_date: str | None = None, triggers: list[str] | None = None,
        commitments: list[str] | None = None, rejected: list[str] | None = None) -> dict:
    for cid in grounds:
        c = claims_mod.get(pdir, cid)
        if c["status"] != "active":
            raise PfsError(f"{cid} не активно — решение нельзя основывать на отозванном утверждении")
    rows = load(pdir)
    # автопрогон: человека не было — решение остаётся предложением, утвердить его должен владелец
    auto = os.environ.get("PFS_AUTOPILOT") == "1"
    rec = {"id": core.next_id("D", rows), "title": title, "decision": decision, "option": option, "owner": owner,
           "grounds": grounds, "rejected_options": rejected or [], "status": "proposed" if auto else "accepted", "created": core.now(),
           "metrics": [_parse_metric(m) for m in (metrics or [])], "review": {"date": _iso(review_date, strict=True), "triggers": triggers or []},
           "commitments": [_parse_commitment(c, i + 1) for i, c in enumerate(commitments or [])]}
    core.append_jsonl(pdir / "decisions.jsonl", rec)
    core.log(pdir, "decision", f"{rec['id']} {'предложено' if auto else 'принято'}: {title} (отв. {owner})", step="decision")
    return rec


def update_commitment(pdir: Path, did: str, kid: str, status: str, note: str | None = None) -> None:
    rows = load(pdir)
    for d in rows:
        if d["id"] == did:
            for k in d["commitments"]:
                if k["id"] == kid:
                    k["status"], k["updated"] = status, core.now()
                    if note:
                        k["note"] = note
                    core.write_jsonl(pdir / "decisions.jsonl", rows)
                    core.log(pdir, "decision", f"{did}/{kid} → {status}")
                    return
    raise PfsError(f"Не найдено {did}/{kid}")


def set_status(pdir: Path, did: str, status: str, reason: str) -> None:
    if status not in STATUSES:
        raise PfsError(f"--status: {', '.join(STATUSES)}")
    rows = load(pdir)
    for d in rows:
        if d["id"] == did:
            d["status"] = status
            d.setdefault("history", []).append({"ts": core.now(), "status": status, "reason": reason})
            core.write_jsonl(pdir / "decisions.jsonl", rows)
            core.log(pdir, "decision", f"{did} → {status}: {reason}")
            return
    raise PfsError(f"Решение {did} не найдено / decision {did} not found")


def rebase(pdir: Path, did: str, note: str = "") -> list[str]:
    """Перенести основания решения на замены замещённых утверждений; история сохраняется в решении."""
    cl = {c["id"]: c for c in claims_mod.load(pdir)}
    rows = load(pdir)
    for d in rows:
        if d["id"] != did:
            continue
        changes, base = [], []
        for g in d["grounds"]:
            cur = g
            while cl.get(cur, {}).get("status") == "superseded" and cl[cur].get("superseded_by"):
                cur = cl[cur]["superseded_by"]
            if cl.get(cur, {}).get("status") == "retracted":
                raise PfsError(f"Основание {cur} отозвано — решение {did} нужно пересмотреть по существу (decision status --status revisit)")
            if cur != g:
                changes.append(f"{g}→{cur}")
            base.append(cur)
        if changes:
            d["grounds"] = list(dict.fromkeys(base))
            d.setdefault("history", []).append({"ts": core.now(), "rebase": changes, "note": note})
            core.write_jsonl(pdir / "decisions.jsonl", rows)
            core.log(pdir, "decision", f"{did}: основания обновлены {', '.join(changes)}. {note}")
        return changes
    raise PfsError(f"Решение {did} не найдено")


def _days_since(iso: str | None) -> int | None:
    if not iso:
        return None
    try:
        return (date.today() - datetime.fromisoformat(iso[:10]).date()).days
    except ValueError:
        return None


def due(pdir: Path, on: str | None = None) -> dict:
    """Что решать сейчас: просроченные обязательства, даты пересмотра (наступившие и в ближайшие
    14 дней), устаревшие основания (неактивные утверждения) и источники в основаниях решений,
    не проверявшиеся дольше stale_after_days, — по одному на источник, с готовой командой
    refresh (PRO-28). Возраст источника считается от последней проверки (retrieved), поэтому
    `pfs source refresh S###` снимает напоминание."""
    today = on or core.today()
    soon_limit = (date.fromisoformat(today) + timedelta(days=14)).isoformat()
    meta = core.read_json(pdir / "project.json", {})
    stale_days = meta.get("stale_after_days", 180)
    claims = {c["id"]: c for c in claims_mod.load(pdir)}
    srcs = {s["id"]: s for s in src_mod.load(pdir)}
    out = {"proposed": [], "overdue": [], "review_now": [], "review_soon": [], "stale_grounds": [], "stale_sources": [],
           "stale_days": stale_days, "awaiting_human": None, "lang": meta.get("lang") or "ru"}
    en = out["lang"] == "en"
    stale_by_sid: dict[str, int] = {}
    for d in load(pdir):
        if d["status"] == "proposed":
            out["proposed"].append(f"{d['id']} \"{d['title']}\" — owner {d['owner']}: pfs decision status --id {d['id']} --status accepted" if en else
                                   f"{d['id']} «{d['title']}» — отв. {d['owner']}: pfs decision status --id {d['id']} --status accepted")
        if d["status"] not in ("accepted", "revisit", "proposed"):
            continue
        for k in d["commitments"]:
            if k["status"] == "open" and _reached(_iso_quiet(k.get("due")), today):
                out["overdue"].append(f"{d['id']}/{k['id']} \"{k['what']}\" — owner {k['owner']}, due {k['due']}" if en else
                                      f"{d['id']}/{k['id']} «{k['what']}» — отв. {k['owner']}, срок {k['due']}")
        rev = _iso_quiet(d["review"].get("date"))
        rev = rev if rev and _ISO.match(rev) else None
        if rev and rev <= today:
            out["review_now"].append((f"{d['id']} \"{d['title']}\": review date {rev}; triggers: " if en else
                                      f"{d['id']} «{d['title']}»: дата пересмотра {rev}; триггеры: ")
                                     + "; ".join(d["review"]["triggers"]))
        elif rev and today < rev <= soon_limit:
            out["review_soon"].append(f"{d['id']} \"{d['title']}\": review date {rev}" if en else
                                      f"{d['id']} «{d['title']}»: дата пересмотра {rev}")
        for cid in d["grounds"]:
            c = claims.get(cid)
            if not c:
                continue
            if c["status"] != "active":
                out["stale_grounds"].append(f"{d['id']}: {'ground' if en else 'основание'} {cid} {c['status']}"
                                            + (f" → {c.get('superseded_by')}" if c.get("superseded_by") else ""))
                continue
            weak = [d2 for d2 in c.get("derived_from", []) if claims.get(d2, {}).get("status") != "active"]
            if weak:
                out["stale_grounds"].append(f"{d['id']}: ground {cid} relies on inactive {', '.join(weak)}" if en else
                                            f"{d['id']}: основание {cid} опирается на неактивные {', '.join(weak)}")
            for sid in c["sources"]:
                s = srcs.get(sid) or {}
                age = _days_since(s.get("retrieved") or s.get("published"))
                if age is not None and age > stale_days:
                    stale_by_sid[sid] = max(stale_by_sid.get(sid, 0), age)
    out["stale_sources"] = [{"sid": sid, "age": age, "kind": srcs.get(sid, {}).get("kind"),
                             "url": srcs.get(sid, {}).get("url")}
                            for sid, age in sorted(stale_by_sid.items(), key=lambda kv: (-kv[1], kv[0]))]
    out["awaiting_human"] = core.read_json(pdir / "state.json", {}).get("awaiting_human")
    return out


def stale_source_line(s: dict, lang: str = "ru") -> str:
    """Готовое действие по устаревшему источнику: refresh для web, ручное обновление для остальных."""
    en = lang == "en"
    tail = f"{s['age']} days since the last check" if en else f"{s['age']} дн. с последней проверки"
    if s.get("kind") == "web":
        return f"pfs source refresh {s['sid']} — {tail}"
    hint = (f"{s['sid']} — not a web source, update by hand: pfs source add --text-file <new>" if en else
            f"{s['sid']} — не web-источник, обновите вручную: pfs source add --text-file <новый>")
    return f"{hint}{' --url ' + s['url'] if s.get('url') else ''} — {tail}"


def due_text(res: dict) -> str:
    lang = res.get("lang", "ru")
    en = lang == "en"
    out = []
    if res["awaiting_human"]:
        out.append(f"{'DECIDE NOW' if en else 'РЕШИТЬ СЕЙЧАС'}: {res['awaiting_human']['question']}")
    if res.get("stale_sources"):
        days = res.get("stale_days", 180)
        out.append(f"Stale sources behind decisions (not checked for over {days} days):" if en else
                   f"Устаревшие источники в основаниях решений (> {days} дн. без проверки):")
        out += [f"  - {stale_source_line(s, lang)}" for s in res["stale_sources"]]
    for key, ru, eng in (("proposed", "Ждут утверждения владельцем", "Awaiting the owner's approval"),
                         ("overdue", "Наступившие и просроченные обязательства", "Commitments due or overdue"),
                         ("review_now", "Пора пересмотреть", "Due for review"),
                         ("review_soon", "Пересмотр в ближайшие 14 дней", "Review within 14 days"),
                         ("stale_grounds", "Устаревшие основания", "Stale grounds")):
        if res.get(key):
            out.append((eng if en else ru) + ":")
            out += [f"  - {x}" for x in res[key]]
    return "\n".join(out) or ("No overdue commitments, reviews or stale grounds." if en else
                              "Нет просроченных обязательств, пересмотров и устаревших оснований.")


def table(rows: list[dict], lang: str = "ru") -> str:
    """Реестр решений таблицей; lang — язык заголовков (QA D6: REPORT в EN-проекте)."""
    from . import i18n
    out = [i18n.t(lang, "decisions_table_header"), "|---|---|---|---|---|---|---|"]
    for d in rows:
        mets = "; ".join(
            (f"{m['name']}: {m['baseline']}" + (f" → {m['target']}" if m.get("target") else ""))
            + ((f" by {m['by']}" if lang == "en" else f" к {m['by']}") if m.get("by") else "")
            for m in d["metrics"]
        )
        rev = (d["review"].get("date") or "") + ("; " + "; ".join(d["review"]["triggers"]) if d["review"]["triggers"] else "")
        out.append(f"| {d['id']} | {(d['title'] + ': ' + d['decision']).replace('|', '/')} | {d['owner'].replace('|', '/')} | {', '.join(d['grounds'])} | {mets} | {rev} | {d['status']} |")
    return "\n".join(out)
