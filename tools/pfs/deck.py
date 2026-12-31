"""HTML-презентация 16:9 из outputs/SIX_PAGER.md: один файл без скриптов, печатается в PDF из браузера.

Каждый раздел six-pager — слайд с тезисами, каждая таблица раздела — отдельный слайд с таблицей.
Служебное (сноски, теги реестра, список источников, содержание) в презентацию не попадает.
"""
from __future__ import annotations

import html
import re

MAX_POINTS = 6     # тезисов на слайд
POINT_CAP = 260    # символов на тезис
CELL_CAP = 150     # символов в ячейке
ROWS_CAP = 6       # строк таблицы на слайд
CHARS_CAP = 1000   # символов таблицы на слайд

CSS = """
  :root { --bg: #0b0a09; --fg: #ece8e2; --a1: #ee8a3c; --dim: #a39d94; --line: rgba(214,210,204,.18); }
  * { box-sizing: border-box; }
  html { scroll-snap-type: y proximity; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  body { margin: 0; background: var(--bg); color: var(--fg);
         font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  section.slide { width: 100%; aspect-ratio: 16/9; min-height: 100vh; scroll-snap-align: start;
                  display: flex; flex-direction: column; justify-content: center; gap: clamp(14px, 2vw, 26px);
                  padding: clamp(24px, 5vw, 72px); border-bottom: 1px solid var(--line); position: relative; }
  .kick { margin: 0; color: var(--a1); font-size: clamp(12px, 1.1vw, 15px); letter-spacing: .12em; text-transform: uppercase; }
  h1, h2 { margin: 0; line-height: 1.15; font-weight: 600; letter-spacing: -.01em; color: #fff; text-wrap: balance; }
  h1 { font-size: clamp(28px, 4.6vw, 58px); }
  h2 { font-size: clamp(22px, 2.9vw, 38px); }
  ul { margin: 0; padding-left: 1.1em; display: flex; flex-direction: column; gap: .6em;
       font-size: clamp(15px, 1.55vw, 21px); line-height: 1.45; max-width: 62em; }
  li::marker { color: var(--a1); }
  li b, td b { color: #fff; font-weight: 600; }
  .query { margin: 0; color: var(--dim); font-size: clamp(16px, 1.8vw, 24px); line-height: 1.45; max-width: 48em; }
  .query b { color: var(--a1); font-weight: 600; }
  .tw { overflow-x: auto; }
  table { border-collapse: collapse; width: 100%; font-size: clamp(13px, 1.25vw, 17px); line-height: 1.4; }
  th { text-align: left; color: var(--dim); font-weight: 500; border-bottom: 1px solid var(--a1); padding: 8px 16px 8px 0; vertical-align: bottom; }
  td { border-bottom: 1px solid var(--line); padding: 10px 16px 10px 0; vertical-align: top; }
  td:has(.dot) { white-space: nowrap; }
  .dot { display: inline-block; width: .7em; height: .7em; border-radius: 50%; margin-right: .5em; }
  .num { position: absolute; right: clamp(16px, 3vw, 40px); bottom: clamp(12px, 2vw, 26px); color: var(--dim); font-size: 13px; }
  @page { size: 1280px 720px; margin: 0; }
  @media print { section.slide { width: 1280px; height: 720px; min-height: 0; break-after: page; border: 0; padding: 44px 64px; overflow: hidden; }
    h1 { font-size: 50px; } h2 { font-size: 32px; } ul { font-size: 18px; } table { font-size: 14.5px; } td { padding: 7px 14px 7px 0; } .query { font-size: 22px; } }
"""

_SKIP = re.compile(r"^(?:список использованных источников|источники|references|содержание|contents|реферат|abstract)", re.I)
_APPENDIX = re.compile(r"^(?:приложение|appendix)\s+[А-ЯA-Z]\b", re.I)
_KEEP_APPENDIX = re.compile(r"вариант|option", re.I)
_FAQ = re.compile(r"^FAQ\s*([1-6]):")
_FAQ_SHORT = {
    "ru": ["Проблема, масштаб и идея", "Польза, стратегия и почему сейчас", "Кто согласовал и что обещал",
           "Риски и план снижения", "Критерии успеха и дата Gate 2", "Запросы и ресурсы"],
    "en": ["Problem, scale and idea", "Benefit, strategy and why now", "Who has signed off and what they promised",
           "Risks and mitigation", "Success criteria and the Gate 2 date", "Requests and resources"],
}
_LIGHTS = {"зелёный": "#5fbf77", "green": "#5fbf77", "жёлтый": "#e8b34b", "yellow": "#e8b34b", "amber": "#e8b34b",
           "красный": "#e0624b", "red": "#e0624b"}


def _plain(text: str) -> str:
    """Без сносок, тегов реестра и ссылок; полужирный остаётся разметкой **…**."""
    text = re.sub(r"\[\^\d+\]|\[C\d+\]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("`", "")
    text = re.sub(r"(?<!\*)\*(?!\*)([^*]+)(?<!\*)\*(?!\*)", r"\1", text)
    text = re.sub(r"\(\s*[,;\s]*\)", "", text)
    text = re.sub(r"\s+([.,;:!?)])", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def _cut(text: str, cap: int) -> str:
    if len(text) <= cap:
        return text
    out = text[:cap - 1]
    out = out.rsplit(" ", 1)[0] if " " in out else out
    out = out.rstrip(" ,;:—–-(") + "…"
    return out + "**" if out.count("**") % 2 else out


def _html(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text)).replace("**", "")


def _sentences(text: str) -> str:
    """Целые предложения, пока помещаются в тезис."""
    lead = ""
    m = re.match(r"^(\*\*[^*]+\*\*:?)\s*(.*)$", text, re.S)
    if m:
        lead, text = m.group(1) + " ", m.group(2)
    out = ""
    # точка внутри сокращения («п.п.», «чел.-мес», «e.g.») предложение не заканчивает
    for part in re.split(r"(?:(?<=[.!?…])|(?<=[.!?…][»\"”]))(?<!\.\w\.)\s+(?=[«\"“A-ZА-ЯЁ0-9])", text):
        if out and len(lead) + len(out) + len(part) + 1 > POINT_CAP:
            break
        out = f"{out} {part}".strip()
    out = _cut((lead + out).strip(), POINT_CAP)
    pair = {"«": "»", "“": "”", '"': '"'}.get(out[:1])  # цитата обрезана — закрыть кавычку
    if pair and pair not in out[1:]:
        out = out.rstrip(" .…") + "…" + pair
    return out


def parse(body: str) -> tuple[list[str], list[tuple[str, list[list[str]]]]]:
    """Тезисы и таблицы раздела. Абзац с мягкими переносами — один тезис."""
    points: list[str] = []
    tables: list[tuple[str, list[list[str]]]] = []
    caption, para = "", ""
    lines = body.splitlines() + [""]

    def flush():
        nonlocal para
        text = _plain(para)
        para = ""
        if text and len(points) < MAX_POINTS:
            text = _sentences(text)
            if text and text not in points:
                points.append(text)

    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [_plain(c.strip()) for c in lines[i].strip().strip("|").split("|")]
                if not set("".join(cells)) <= set("-: "):
                    rows.append(cells)
                i += 1
            if len(rows) > 1:
                tables.append((caption, rows))
            caption = ""
            continue
        m = re.match(r"^(?:Таблица|Table)\s+\S+\s*[—–-]\s*(.+)$", s)
        if m:
            flush()
            caption = _plain(m.group(1))
        elif not s or s.startswith("#") or s.startswith("[^") or re.match(r"^(?:---|\*\*\*|<!--)", s):
            flush()
        elif re.match(r"^(?:[-*+•]|\d+[.)])\s+", s):
            flush()
            para = re.sub(r"^(?:[-*+•]|\d+[.)])\s+", "", s)
        else:
            para = f"{para} {re.sub(r'^>+ ?', '', s)}".strip()
        i += 1
    flush()
    return points, tables


def _cell(text: str) -> str:
    color = _LIGHTS.get(text.lower())
    return (f'<span class="dot" style="background:{color}"></span>' if color else "") + _html(_cut(text, CELL_CAP))


def _chunks(rows: list[list[str]]) -> list[list[list[str]]]:
    out, cur, size = [], [], 0
    for r in rows:
        n = sum(min(len(c), CELL_CAP) for c in r)
        if cur and (len(cur) >= ROWS_CAP or size + n > CHARS_CAP):
            out.append(cur)
            cur, size = [], 0
        cur.append(r)
        size += n
    if cur:
        out.append(cur)
    if len(out) > 1 and len(out[-1]) == 1 and len(out[-2]) > 2:  # одна строка на слайде — перенести соседнюю
        out[-1].insert(0, out[-2].pop())
    return out


def _slide(title: str, inner: str, kick: str = "") -> str:
    k = f'<p class="kick">{html.escape(kick)}</p>\n' if kick else ""
    return f'<section class="slide">\n{k}<h2>{html.escape(title)}</h2>\n{inner}\n@@NUM@@</section>'


def build(text: str, title: str, query: str, lang: str = "ru") -> str:
    """Готовая HTML-страница презентации."""
    label = "Request:" if lang == "en" else "Запрос:"
    m = re.match(r"^(.*?):\s*(6 Pager.*)$", title)
    kick, name = (m.group(2), m.group(1)) if m else ("", title)
    slides = ['<section class="slide title-slide">\n' + (f'<p class="kick">{html.escape(kick)}</p>\n' if kick else "")
              + f"<h1>{html.escape(name)}</h1>\n"
              f'<p class="query"><b>{label}</b> {html.escape(query)}</p>\n@@NUM@@</section>']
    for sec in re.split(r"^##\s+", text, flags=re.M)[1:]:
        head, _, body = sec.partition("\n")
        head = head.strip()
        if not head or _SKIP.match(head) or (_APPENDIX.match(head) and not _KEEP_APPENDIX.search(head)):
            continue
        faq = _FAQ.match(head)
        kick, name = "", head
        if faq:
            n = int(faq.group(1))
            kick, name = f"FAQ {n}", _FAQ_SHORT["en" if lang == "en" else "ru"][n - 1]
        elif _APPENDIX.match(head):
            name = re.sub(r"^\S+\s+\S+\s*[.—–:-]*\s*", "", head)
            kick = head[:len(head) - len(name)].strip().capitalize()
        points, tables = parse(body)
        if points:
            items = "".join(f"<li>{_html(p)}</li>" for p in points)
            slides.append(_slide(name, f"<ul>{items}</ul>", kick))
        for cap, rows in tables:
            head_row = "".join(f"<th>{_html(c.rstrip('*'))}</th>" for c in rows[0])
            parts = _chunks(rows[1:])
            for k, part in enumerate(parts):
                trs = "".join("<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in r) + "</tr>" for r in part)
                more = f" ({k + 1}/{len(parts)})" if len(parts) > 1 else ""
                slides.append(_slide((cap or name) + more,
                                     f'<div class="tw"><table><thead><tr>{head_row}</tr></thead><tbody>{trs}</tbody></table></div>',
                                     kick or (name if cap else "")))
        if not points and not tables:
            continue
    total = len(slides)
    slides = [s.replace("@@NUM@@", f'<span class="num">{i} / {total}</span>\n') for i, s in enumerate(slides, 1)]
    return (f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{html.escape(title)}</title>\n<style>{CSS}</style>\n"
            "</head>\n<body>\n" + "\n".join(slides) + "\n</body>\n</html>\n")
