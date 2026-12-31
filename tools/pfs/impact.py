"""Анализ влияния: какие выводы, документы и решения затронуты изменением источника или утверждения."""
from __future__ import annotations

import re
from pathlib import Path

from . import claims as claims_mod, core, sources as src_mod

TAG = re.compile(r"\[((?:C|S|D)\d{3,})\]")


_ID = r"[CSD]\d{3,}"
_ITEM = rf"(?:{_ID}(?:\s*[–—-]\s*{_ID})?|H\d+|\d\d)"
_MULTI = re.compile(rf"\[(?=[^\[\]\n]*{_ID})({_ITEM}(?:\s*[,;]\s*{_ITEM})*)\](?!\()")
_NOTED = re.compile(rf"\[({_ID})\s*(→|[–—:;,-]|(?=\s))\s*([^\[\]\n]+)\](?!\()")
_MAX_RANGE = 12


def _items(m: re.Match) -> str:
    out: list[str] = []
    for x in re.split(r"\s*[,;]\s*", m.group(1)):
        ids = re.findall(_ID, x)
        if len(ids) == 2:
            lo, hi, width = int(ids[0][1:]), int(ids[1][1:]), len(ids[0]) - 1
            if ids[0][0] == ids[1][0] and 0 < hi - lo < _MAX_RANGE:
                ids = [f"{ids[0][0]}{n:0{width}d}" for n in range(lo, hi + 1)]
            out += ids
        else:
            out.append(x)
    return " ".join(f"[{x}]" for x in out)


def split_tags(text: str) -> str:
    """«[C001, C004]», «[C017–C019]», «[C019,H3]», «[C024-порог]» → теги по одному в скобках.

    Так пишут и люди, и модели, а проверки, влияние и сноски понимают один номер в скобках:
    ссылка на отозванное утверждение в списке раньше не замечалась."""
    text = _MULTI.sub(_items, text)
    return _NOTED.sub(lambda m: f"[{m.group(1)}]→[{m.group(3)}]" if m.group(2) == "→" and re.fullmatch(_ID, m.group(3))
                      else f"[{m.group(1)}] ({m.group(3).strip()})", text)


def normalize_tags(pdir: Path) -> None:
    for doc in core.files((pdir / "outputs"), "*.md"):
        if doc.name == "REPORT.md":
            continue
        text = doc.read_text(encoding="utf-8")
        new = split_tags(text)
        if new != text:
            core.atomic_write(doc, new)


def doc_refs(pdir: Path) -> dict[str, list[tuple[str, int, str]]]:
    """ID → [(документ, строка, текст строки)] по всем outputs/*.md."""
    refs: dict[str, list[tuple[str, int, str]]] = {}
    normalize_tags(pdir)
    for doc in core.files((pdir / "outputs"), "*.md"):
        for i, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            for m in TAG.finditer(line):
                refs.setdefault(m.group(1), []).append((doc.name, i, line.strip()))
    return refs


def affected_claims(pdir: Path, start_ids: list[str]) -> list[str]:
    """Транзитивное замыкание: источник → утверждения на нём → выводы из них → …"""
    rows = claims_mod.load(pdir)
    hit: list[str] = []
    frontier = list(start_ids)
    seen = set(start_ids)
    while frontier:
        cur = frontier.pop(0)
        for c in rows:
            if c["id"] in seen:
                continue
            if cur in c["sources"] or cur in c["derived_from"]:
                seen.add(c["id"])
                hit.append(c["id"])
                frontier.append(c["id"])
    return hit


def impact(pdir: Path, target: str) -> dict:
    start = [target]
    if target.startswith("S"):
        src_mod.get(pdir, target)
    elif target.startswith("C"):
        claims_mod.get(pdir, target)
    claims = ([target] if target.startswith("C") else []) + affected_claims(pdir, start)
    refs = doc_refs(pdir)
    docs = []
    for cid in dict.fromkeys([target] + claims):  # без дублей
        for ref in refs.get(cid, []):
            docs.append({"id": cid, "doc": ref[0], "line": ref[1], "text": ref[2][:160]})
    decisions = [d for d in core.read_jsonl(pdir / "decisions.jsonl")
                 if set(d.get("grounds", [])) & set(claims + [target])]
    return {"target": target, "claims": claims, "doc_lines": docs,
            "decisions": [{"id": d["id"], "title": d["title"], "owner": d.get("owner")} for d in decisions]}


def impact_text(res: dict, lang: str = "ru") -> str:
    en = lang == "en"
    lines = [f"Impact of changing {res['target']}:" if en else f"Влияние изменения {res['target']}:"]
    lines.append(f"  {'Claims' if en else 'Утверждения'} ({len(res['claims'])}): {', '.join(res['claims']) or '—'}")
    if res["doc_lines"]:
        lines.append("  Document lines to revisit:" if en else "  Места в документах, которые нужно пересмотреть:")
        lines += [f"    {d['doc']}:{d['line']} [{d['id']}] {d['text']}" for d in res["doc_lines"]]
    else:
        lines.append("  No references in the documents." if en else "  В документах ссылок нет.")
    if res["decisions"]:
        lines.append("  Decisions with affected grounds (need a review):" if en else
                     "  Решения с затронутыми основаниями (нужен пересмотр):")
        lines += [f"    {d['id']} {d['title']} — {'owner' if en else 'отв.'} {d['owner']}" for d in res["decisions"]]
    return "\n".join(lines)
