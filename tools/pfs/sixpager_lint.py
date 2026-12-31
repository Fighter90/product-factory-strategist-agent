"""PRO-47: линтер содержания six-pager — документ комитета, а не только теги.

Сломанный six-pager проходил `pfs check --strict` со счётом 100/100, а evidence-auditor
ставил ему 21 из 22: прежняя проверка смотрела на теги [C###] у чисел и обязательные
заголовки рабочих документов, но не на документ, который реально читает комитет.
Этот модуль проверяет содержание outputs/SIX_PAGER.md по эталону
(knowledge/templates/SIX_PAGER_PROMPT.md):
  1. структура эталона — FAQ-1…6 с подпунктами, без лишних заголовков рабочих документов;
  2. объём основного текста — не больше max_words (quality_gate.json);
  3. остатки шаблона — «заполните», «__%», ячейки «…», «Сегмент 1», «Инициатива 1»,
     абзац-инструкция «KPI в двух направлениях…»;
  4. таблицы — пустые ячейки/«—» в столбцах «Потребности» и «Решения», столбец-дубль
     соседнего, склейки «текст. → цель»;
  5. служебные ID без расшифровки — D###, H#, M#, Q#, WBS P#, «[02, Q4]», 0x_*.md, «C→A»;
  6. арифметика — вклад инициатив в FAQ-5 в сумме 100%, одинаковые метрики (ARPU, CAC,
     порог NSM) совпадают между разделами, «формула → подстановка → результат» сходится;
  7. сноски — процитированное есть в списке источников и наоборот;
  8. язык — в EN-версии нет кириллицы; в RU-версии англицизмы только из белого списка
     глоссария (banned_terms → replace);
  9. предупреждения — абзац длиннее 120 слов, таблица шире 6 столбцов.
Пороги, маркеры и паттерны — config/quality_gate.json → "sixpager" (меняйте там, не в коде).

Подключение: check.run(pdir, sixpager=True) — флаг `pfs check --six-pager`,
автоматически в `pfs check --strict` и в затворе `pfs finish`, если файл существует.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from . import core, i18n, memo

_CYRILLIC = re.compile(r"[а-яёА-ЯЁ]")
_CODE_SPAN = re.compile(r"`[^`]*`")
_NUM = r"(?:\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?!\d)(?:[.,]\d+)?|\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])|\d+(?:[.,]\d+)?)"


def _val(raw: str, en: bool = False) -> float:
    """«12 000», «1 200,50», «0,105» и английские «1,200.00», «12,000» → число. Запятая с тремя знаками без точки
    в русском тексте — дробь («0,105», «1,234»), в английском — разряд."""
    t = re.sub(r"[ \u00a0\u202f]", "", raw)
    if en or ("," in t and "." in t) or t.count(",") > 1:
        return float(t.replace(",", ""))
    return float(t.replace(",", "."))


_OPS_SKIP = "×·*/−–—+=≈<>≥≤"
_CUR_SKIP = " \t$€₽"


_AGREED = re.compile(r"(?i)\bсогласован[оаы]?\b|\bодобр(?:ен[оаы]?|или|ил|ила)\b|\bподтверди(?:л|ла|ли)\b|\bдоговорились\b"
                     r"|\b(?:agreed|approved|confirmed|signed[- ]off)\b")
_AGREED_OK = re.compile(r"(?i)\[[CSD]\d{3}|\[\^\d|\b[KD]\d+\b|не проведен|не состоял|не согласован|не одобр|не подтвер|запланир"
                        r"|not held|not (?:yet )?(?:agreed|approved|confirmed)|planned")


def _cfg() -> dict:
    gate = core.read_json(core.CONFIG / "quality_gate.json", {})
    sp = gate.get("sixpager")
    return sp if isinstance(sp, dict) else {}


def _fmt_num(v: float) -> str:
    return f"{v:g}"


def _is_sep(cells: list[str]) -> bool:
    return bool(cells) and all(re.match(r"^:?-+:?$", c) for c in cells)


def _tables(lines: list[str]) -> list[dict]:
    """Непрерывные блоки строк-таблиц: {start, rows: [(номер строки, ячейки)]}."""
    blocks, cur = [], None
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if cur is None:
                cur = {"start": i, "rows": []}
            cur["rows"].append((i, cells))
        elif cur is not None:
            blocks.append(cur)
            cur = None
    if cur is not None:
        blocks.append(cur)
    return blocks


def _data_rows(rows: list[tuple[int, list[str]]]) -> list[tuple[int, list[str]]]:
    """Строки данных: разделитель «---» пропускается, заголовок — строка 1."""
    if len(rows) > 1 and _is_sep(rows[1][1]):
        return rows[2:]
    return rows[1:]


def _paragraphs(lines: list[str]) -> list[tuple[int, str]]:
    """Абзацы для проверки длины: сплошные строки сливаются, элемент списка — свой абзац;
    заголовки, таблицы и цитаты — не абзацы."""
    blocks: list[tuple[int, str]] = []
    cur: list[str] = []
    start = None
    for i, l in enumerate(lines, 1):
        s = l.strip()
        bullet = bool(re.match(r"^([-*]|\d+[.)])\s+", s))
        special = (not s) or l.startswith(("#", "|", ">")) or bullet
        if special:
            if cur:
                blocks.append((start, " ".join(cur)))
                cur, start = [], None
            if bullet:
                blocks.append((i, s))
        else:
            if not cur:
                start = i
            cur.append(s)
    if cur:
        blocks.append((start, " ".join(cur)))
    return blocks


def run(pdir: Path) -> dict:
    """Проверить содержание outputs/SIX_PAGER.md. Файла нет — {checked: False}."""
    result = {"errors": [], "warnings": [], "checked": False, "points": {}}
    path = pdir / "outputs" / "SIX_PAGER.md"
    cfg = _cfg()
    if not path.exists() or not cfg:
        return result
    lang = i18n.lang_of(pdir)
    en = lang == "en"
    tr = lambda key, **kw: i18n.t(lang, key, **kw)
    text = path.read_text(encoding="utf-8")
    # формат: по самому документу (FAQ-1 или РЕФЕРАТ+ВВЕДЕНИЕ), иначе — по project.json
    fmt = memo.detect(text) or memo.fmt_of(pdir)
    key = {"memo": "sections_memo", "gate": "sections_gate"}.get(fmt, "sections")
    sec = (cfg.get(key) or {}).get(lang) or (cfg.get(key) or {}).get("ru") or {}
    if not sec:
        return result
    result["format"] = fmt
    lines = text.splitlines()
    plain = [_CODE_SPAN.sub(" ", l) for l in lines]  # инлайн-код — не текст документа
    errs: list[tuple[int, str]] = []
    warns: list[str] = []

    def err(point: int, msg: str) -> None:
        errs.append((point, msg))

    # ---------- 1. Структура по эталону ----------
    if fmt == "memo":
        _memo_structure(lines, sec, cfg, lang, err, warns, tr)
    if fmt == "gate":
        _gate_structure(lines, sec, cfg, lang, err, warns, tr)
    faq_nums: list[int] = []
    faq_head: dict[int, int] = {}
    for i, l in enumerate(lines if fmt not in ("memo", "gate") else [], 1):
        m = re.match(r"^##\s+FAQ-(\d)", l)
        if m:
            n = int(m.group(1))
            faq_nums.append(n)  # все вхождения — дубликат вне порядка тоже нарушение
            if n not in faq_head:
                faq_head[n] = i
        elif re.match(r"^##\s+", l) and not any(a in l for a in (sec.get("extra_h2_allowed") or [])):
            err(1, tr("err_sp_extra_h2", i=i, head=l.lstrip("#").strip()[:60]))
    for n in (range(1, 7) if fmt not in ("memo", "gate") else []):
        if n not in faq_head:
            err(1, tr("err_sp_no_section", sec=f"FAQ-{n}"))
    if len(faq_nums) > 1 and faq_nums != sorted(faq_nums):
        err(1, tr("err_sp_bad_order", order=", ".join(f"FAQ-{n}" for n in faq_nums)))
    bounds = sorted(faq_head.items()) + [(10 ** 6, len(lines) + 1)]
    for (n, start), (_, stop) in zip(bounds, bounds[1:]):
        body = "\n".join(lines[start - 1:stop - 1])
        for sub in (sec.get("subpoints") or {}).get(f"FAQ-{n}", []):
            if not re.search(rf"^###\s+{re.escape(sub)}\b", body, re.MULTILINE):
                err(1, tr("err_sp_no_subpoint", faq=f"FAQ-{n}", sub=sub))
    wd_patterns = [re.compile(p) for p in (sec.get("working_doc_headings") or [])]
    for i, l in enumerate(lines, 1):
        m = re.match(r"^#{3,}\s+(.*)", l)
        if m and any(p.search(m.group(1)) for p in wd_patterns):
            err(1, tr("err_sp_working_heading", i=i, head=m.group(1)[:60]))

    # ---------- 2. Объём ----------
    # PRO-46: бюджет основного текста — БЕЗ таблиц и сносок (критерий приёмки):
    # таблицы (матрица тактик, KPI, конкуренты) — данные, не проза документа
    cut, begin = len(lines), 0
    for i, l in enumerate(lines, 1):
        if l.startswith("#") and any(w in l for w in (sec.get("exclude_from_words") or [])):
            cut = i - 1
            break
    if sec.get("words_from"):  # меморандум: шесть страниц — от ВВЕДЕНИЯ до СПИСКА ИСТОЧНИКОВ
        begin = next((i for i, l in enumerate(lines)
                      if re.match(rf"^##\s+{re.escape(sec['words_from'])}\s*$", l)), 0)
    prose = [l for l in lines[begin:cut] if not l.lstrip().startswith("|")]
    body_words = re.findall(r"[0-9A-Za-zА-Яа-яЁё][0-9A-Za-zА-Яа-яЁё'’-]*", "\n".join(prose))
    max_words = sec.get("max_words") or cfg.get("max_words", 3500)
    if len(body_words) > max_words:
        err(2, tr("err_sp_words", n=len(body_words), m=max_words))

    # ---------- 3. Остатки шаблона ----------
    for i, l in enumerate(plain, 1):
        low = l.casefold()
        for marker in (sec.get("template_markers") or []):
            if marker.casefold() in low:
                err(3, tr("err_sp_template", i=i, marker=marker))
        for pat in (sec.get("template_regexes") or []):
            m = re.search(pat, l)
            if m:
                err(3, tr("err_sp_template", i=i, marker=m.group(0)))

    # ---------- 4. Таблицы (+ 9: широкие) ----------
    warn_cols = cfg.get("warn_table_cols", 6)
    req_cols = sec.get("needs_solutions_cols") or []
    for block in _tables(lines):
        rows = block["rows"]
        header = rows[0][1]
        data = _data_rows(rows)
        if len(header) > warn_cols:
            warns.append(tr("warn_sp_wide_table", i=block["start"], n=len(header), m=warn_cols))
        req_idx = [j for j, h in enumerate(header)
                   if any(k.casefold() in h.casefold() for k in req_cols)]
        for i, cells in data:
            if len(cells) != len(header):
                err(4, tr("err_sp_ragged", i=i, n=len(cells), m=len(header)))
            if any(c.startswith("…") for c in cells):
                err(3, tr("err_sp_dots_cell", i=i))
            for j in req_idx:
                if j < len(cells) and cells[j] in ("", "—", "–", "-", "…"):
                    err(4, tr("err_sp_empty_required", i=i, col=header[j]))
            for c in cells:
                if re.search(r"\S\.\s*(?:→|->)", c):
                    err(4, tr("err_sp_glue", i=i))
        if len(data) >= 2:
            for j in range(len(header) - 1):
                col = [(c[j], c[j + 1]) for _, c in data if len(c) == len(header)]
                if col and all(a and b.startswith(a) for a, b in col):
                    err(4, tr("err_sp_dup_col", i=block["start"], col=header[j] or str(j + 1)))
                    break

    # ---------- 5. Служебные ID без расшифровки ----------
    id_patterns = [(name, re.compile(p))
                   for name, p in (cfg.get("service_id_patterns") or {}).items()]
    for i, l in enumerate(plain, 1):
        for name, p in id_patterns:
            hits = list(dict.fromkeys(p.findall(l)))
            if hits:
                err(5, tr("err_sp_service_id", i=i, name=name, ids=", ".join(hits)[:60]))

    # ---------- 6. Арифметика ----------
    # 6a. вклад инициатив в общий результат — сумма 100%
    lead = (sec.get("contrib_lead") or "распределение вклада").casefold()
    for idx, l in enumerate(lines):
        if lead not in l.casefold():
            continue
        vals: list[float] = []
        for nxt in lines[idx + 1:]:
            if not nxt.strip():
                continue  # пустая строка между подводкой и списком — не конец списка
            if not re.match(r"^\s*[-*]\s+", nxt):
                break
            m = re.search(rf"({_NUM})\s*%", nxt)
            if not m:
                break
            vals.append(_val(m.group(1), en))
        if vals:
            total = sum(vals)
            if abs(total - 100) > 0.5:
                err(6, tr("err_sp_contrib_sum", n=_fmt_num(total), m=100))
        break
    # 6b. одни и те же метрики совпадают между разделами
    labels = sec.get("metric_labels") or []
    ignore = [w.casefold() for w in (sec.get("metric_ignore") or [])]
    found: dict[str, dict[float, list[int]]] = {}
    if labels:
        label_re = re.compile(rf"(?i)\b({'|'.join(labels)})\b")
        for i, l in enumerate(plain, 1):
            for m in label_re.finditer(l):
                before = l[max(0, m.start() - 14):m.start()].casefold()
                if any(w in before for w in ignore) or l[max(0, m.start() - 1):m.start()] == "/":
                    continue
                window = l[m.end():m.end() + 16]
                nm = re.search(_NUM, window)
                if not nm:
                    continue
                sep = window[:nm.start()]
                if any(w.casefold() in sep for w in ignore) or any(op in sep for op in _OPS_SKIP):
                    continue
                if any(ch not in _CUR_SKIP for ch in sep):
                    continue
                found.setdefault(m.group(1).upper(), {}) \
                    .setdefault(_val(nm.group(0), en), []).append(i)
    for label, by_val in sorted(found.items()):
        lo, hi = min(by_val), max(by_val)
        if len(by_val) > 1 and (lo == 0 or hi / lo > 1.01):
            detail = "; ".join(f"{_fmt_num(v)} (строки {', '.join(map(str, ls[:4]))})"
                               for v, ls in sorted(by_val.items()))
            err(6, tr("err_sp_metric_mismatch", label=label, values=detail))
    # 6c. формула → подстановка → результат
    calc_cols = sec.get("calc_table_cols") or []
    if len(calc_cols) == 2:
        ops = {"×": "*", "·": "*", "*": "*", "x": "*", "÷": "/", ":": "/", "/": "/",
               "−": "-", "–": "-", "—": "-", "-": "-"}
        for block in _tables(lines):
            header = block["rows"][0][1]
            try:
                ci = next(j for j, h in enumerate(header)
                          if calc_cols[0].casefold() in h.casefold())
                ri = next(j for j, h in enumerate(header)
                          if calc_cols[1].casefold() in h.casefold())
            except StopIteration:
                continue
            for i, cells in _data_rows(block["rows"]):
                if len(cells) <= max(ci, ri):
                    continue
                tail = cells[ci].rsplit("=", 1)[-1]
                m = re.search(rf"({_NUM})\s*([×·*x÷:/−–—-])\s*({_NUM})", tail)
                if not m:
                    continue
                a, b = (_val(m.group(k), en) for k in (1, 3))
                op = ops.get(m.group(2))
                if not op:
                    continue
                got = a * b if op == "*" else a / b if op == "/" else a - b
                rm = re.search(_NUM, cells[ri])
                if not rm:
                    continue
                res = _val(rm.group(0), en)
                if abs(got - res) > max(0.011, 0.01 * abs(res)):
                    err(6, tr("err_sp_calc_mismatch", i=i,
                              expr=f"{_fmt_num(a)} {m.group(2)} {_fmt_num(b)} = {_fmt_num(got)}",
                              res=_fmt_num(res)))

    # ---------- 7. Сноски ----------
    fn_idx = next((k for k, l in enumerate(lines)
                   if l.startswith("#") and (sec.get("footnotes_heading") or "Источники") in l),
                  None)
    if fn_idx is None:
        cited = set(re.findall(r"\[(S\d{3})\]", text))
        if cited:
            err(7, tr("err_sp_no_footnotes", ids=", ".join(sorted(cited))))
    else:
        # PRO-46: текст six-pager пишет writer по спецификации (PRO-49) — маркеры [^N]
        # в тексте и определения `[^N]: **S###** …` внизу. Источники определений —
        # цитированные наравне с прямыми тегами [S###]: документ комитета проходит
        # пункт 7, когда список источников совпадает с процитированным.
        fn_end = len(lines)
        if fmt in ("memo", "gate"):  # список источников — до следующего H2 (дальше приложения)
            fn_end = next((k for k in range(fn_idx + 1, len(lines))
                           if lines[k].startswith("## ")), len(lines))
        body_text = "\n".join(lines[:fn_idx] + lines[fn_end:])  # приложения стоят после списка и тоже цитируют
        # определение сноски: «[^N]: **S###** — …» (FAQ) или «[^N]: Название / издатель. — … —
        # **S###**, сила X.» (ГОСТ 7.0.100, меморандум) — S### ищем в любом месте строки;
        # процитирован источник, чей маркер [^N] стоит в тексте выше списка
        defs: dict[str, str] = {}
        for n, rest in re.findall(r"^\[\^(\d+)\]:(.*)$", text, re.M):
            sm = re.search(r"\bS\d{3}\b", rest)
            if sm:
                defs[n] = sm.group(0)
        used = set(re.findall(r"\[\^(\d+)\](?!:)", body_text))
        cited = set(re.findall(r"\[(S\d{3})\]", body_text)) \
            | {sid for n, sid in defs.items() if n in used or fmt not in ("memo", "gate")}
        listed = set(re.findall(r"\bS\d{3}\b", "\n".join(lines[fn_idx:fn_end])))
        if cited - listed:
            err(7, tr("err_sp_footnote_not_listed", ids=", ".join(sorted(cited - listed))))
        if listed - cited:
            err(7, tr("err_sp_footnote_not_cited", ids=", ".join(sorted(listed - cited))))

    # ---------- 8. Язык ----------
    en_name = cfg.get("en_file") or "SIX_PAGER_EN.md"
    lang_targets = [pdir / "outputs" / en_name] if lang == "ru" else [path]
    for tp in lang_targets:
        if not tp.exists():
            continue
        tp_text = tp.read_text(encoding="utf-8")
        if lang == "ru" and core.EN_DRAFT_MARK in tp_text:
            continue  # EN-каркас ждёт writer'а: название и запрос в нём ещё на языке проекта
        cyr = [(k, l.strip()[:70])
               for k, l in enumerate(tp_text.splitlines(), 1)
               if _CYRILLIC.search(l)]
        if cyr:
            shown = ", ".join(str(k) for k, _ in cyr[:5]) + (", …" if len(cyr) > 5 else "")
            err(8, tr("err_sp_cyrillic", name=tp.name, lines=shown, n=len(cyr), sample=cyr[0][1]))
    gate = core.read_json(core.CONFIG / "quality_gate.json", {})
    block = gate.get(lang) if isinstance(gate.get(lang), dict) and "banned_terms" in gate.get(lang, {}) \
        else gate.get("ru", {})
    allow = {t.casefold() for t in (sec.get("banned_terms_allow") or [])}  # «Гейт» — термин формы
    for term, instead in (((block or {}).get("banned_terms") or {}).get("replace") or {}).items():
        if term.casefold() in allow:
            continue
        first = next((i for i, l in enumerate(plain, 1)
                      if re.search(rf"(?<![\w-]){re.escape(term)}\w*", l, re.IGNORECASE)), None)
        if first is not None:
            err(8, tr("err_sp_banned_term", i=first, term=term, instead=instead))

    # ---------- 9. Предупреждения: длинные абзацы ----------
    limit = cfg.get("warn_paragraph_words", 120)
    for i, chunk in _paragraphs(lines):
        if chunk.startswith("[^"):  # определения сносок — не проза документа
            continue
        n = len(re.findall(r"\S+", chunk))
        if n > limit:
            warns.append(tr("warn_sp_long_para", i=i, n=n, m=limit))

    result["checked"] = True
    result["errors"] = [msg for _, msg in errs]
    result["warnings"] = warns
    result["points"] = dict(Counter(str(p) for p, _ in errs))
    return result


def _section_text(lines: list[str], head_re: str) -> tuple[int, str] | None:
    """(номер строки заголовка, текст раздела H2 до следующего H2) или None."""
    start = next((i for i, l in enumerate(lines) if re.match(head_re, l)), None)
    if start is None:
        return None
    end = next((k for k in range(start + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
    return start + 1, "\n".join(lines[start + 1:end])


def _memo_structure(lines: list[str], sec: dict, cfg: dict, lang: str, err, warns: list[str], tr) -> None:
    """Структура меморандума (narrative memo + ГОСТ 7.32): обязательные H2 по порядку,
    подразделы 4.x/6.x/7.x, реферат (ключевые слова, ≤850 знаков), принципы, цели-таблица,
    дата следующей защиты, FAQ в приложении А. Пороги — quality_gate.json → sixpager.memo."""
    en = lang == "en"
    heads = memo.H2_EN if en else memo.H2_RU
    subs = memo.SUB_EN if en else memo.SUB_RU
    allowed_extra = sec.get("extra_h2_allowed") or []
    h2 = [(i, l[3:].strip()) for i, l in enumerate(lines, 1) if l.startswith("## ")]
    pos: dict[str, int] = {}
    for i, title in h2:
        hit = next((h for h in heads if title == h or title.startswith(h + " ")), None)
        if hit is None:
            if not any(title.startswith(a) for a in allowed_extra):
                err(1, tr("err_sp_extra_h2", i=i, head=title[:60]))
            continue
        pos.setdefault(hit, i)
    for h in heads:
        if h not in pos:
            err(1, tr("err_sp_no_section", sec=h))
    order = [h for h in heads if h in pos]
    if [pos[h] for h in order] != sorted(pos[h] for h in order):
        err(1, tr("err_sp_bad_order", order=", ".join(sorted(order, key=pos.get))))
    for parent, items in subs.items():
        got = _section_text(lines, rf"^##\s+{re.escape(parent)}\s*$")
        if not got:
            continue
        for sub in items:
            num = sub.split(" ", 1)[0]
            if not re.search(rf"^###\s+{re.escape(num)}\s", got[1], re.M):
                err(1, tr("err_sp_no_subpoint", faq=parent, sub=sub))
    mc = cfg.get("memo") or {}
    # реферат: ключевые слова и объём текста
    ab = _section_text(lines, rf"^##\s+{heads[0]}\s*$")
    if ab:
        body = ab[1]
        kw = re.search(r"(?im)^\s*\**(КЛЮЧЕВЫЕ СЛОВА|KEYWORDS)\**\s*[:—–-]?\s*\**\s*(.+)$", body)
        lo, hi = mc.get("keywords", [5, 15])
        if not kw:
            err(1, tr("err_memo_keywords", n=0, lo=lo, hi=hi))
        else:
            words = [w for w in re.split(r"\s*,\s*", kw.group(2).strip(" .*")) if w]
            if not lo <= len(words) <= hi:
                err(1, tr("err_memo_keywords", n=len(words), lo=lo, hi=hi))
        text_lines = [l for l in body.splitlines()
                      if l.strip() and not l.lstrip().startswith((">", "<!--", "|"))
                      and not re.match(r"(?i)^\s*\**(КЛЮЧЕВЫЕ СЛОВА|KEYWORDS)", l)]
        chars = len(" ".join(t.strip() for t in text_lines))
        limit = mc.get("abstract_chars", 850)
        if chars > limit * 1.2:
            err(1, tr("err_memo_abstract_long", n=chars, m=limit))
        elif chars > limit:
            warns.append(tr("err_memo_abstract_long", n=chars, m=limit))
    # принципы: 3–7 пунктов
    te = _section_text(lines, rf"^##\s+{re.escape(heads[6])}\s*$")
    if te:
        n = len(re.findall(r"^\s*(?:[-*]|\d+[.)])\s+", te[1], re.M))
        lo, hi = mc.get("tenets", [3, 7])
        if not lo <= n <= hi:
            err(1, tr("err_memo_tenets", n=n, lo=lo, hi=hi))
    # цели — таблицей
    go = _section_text(lines, rf"^##\s+{re.escape(heads[5])}\s*$")
    if go and not re.search(r"^\s*\|", go[1], re.M):
        err(1, tr("err_memo_goals_table"))
    # следующая защита — с датой
    nx = _section_text(lines, rf"^##\s+{re.escape(heads[14])}\s*$")
    if nx and not re.search(r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}", nx[1]):
        err(1, tr("err_memo_next_date"))
    # FAQ в приложении А — не меньше N вопросов
    fq = _section_text(lines, rf"^##\s+{re.escape(heads[17])}\b")
    if fq:
        n = len(re.findall(r"^###\s+\S", fq[1], re.M))
        need = mc.get("min_faq", 8)
        if n < need:
            err(1, tr("err_memo_faq", n=n, m=need))


# нерабочие дни РФ с постоянной датой: ревью и комитет в такой день не соберутся
_RU_HOLIDAYS = {(1, d) for d in range(1, 9)} | {(2, 23), (3, 8), (5, 1), (5, 9), (6, 12), (11, 4), (12, 31)}


def non_working_day(day, lang: str = "ru") -> str | None:
    """Почему в этот день нельзя назначать ревью: выходной или праздник; рабочий день — None."""
    en = lang == "en"
    if day.weekday() >= 5:
        return ("Saturday", "Sunday")[day.weekday() - 5] if en else ("суббота", "воскресенье")[day.weekday() - 5]
    if (not en and (day.month, day.day) in _RU_HOLIDAYS) or (day.month, day.day) in {(1, 1), (12, 25)}:
        return "public holiday" if en else "праздничный день"
    return None


def _gate_structure(lines: list[str], sec: dict, cfg: dict, lang: str, err, warns: list[str], tr) -> None:
    """Структура 6 Pager Gate 1: Executive Summary → Press Release → FAQ 1–6 по порядку →
    список источников → приложения; таблицы шаблона в FAQ 1, 3, 4, 5 (по заголовкам столбцов),
    прогноз по годам в FAQ 2, дата Gate 2 через 60–120 дней после даты ревью.
    Пороги — quality_gate.json → sixpager.gate."""
    import datetime as _dt
    en = lang == "en"
    heads = memo.GATE_H2_EN if en else memo.GATE_H2_RU
    allowed_extra = sec.get("extra_h2_allowed") or []
    pos: dict[str, int] = {}
    for i, l in enumerate(lines, 1):
        if not l.startswith("## "):
            continue
        title = l[3:].strip()
        hit = next((h for h in heads if title == h or title.startswith(h + ":")
                    or title.startswith(h + " ")), None)
        if hit is None:
            if not any(title.startswith(a) for a in allowed_extra):
                err(1, tr("err_sp_extra_h2", i=i, head=title[:60]))
            continue
        pos.setdefault(hit, i)
    for h in heads:
        if h not in pos:
            err(1, tr("err_sp_no_section", sec=h))
    order = [h for h in heads if h in pos]
    if [pos[h] for h in order] != sorted(pos[h] for h in order):
        err(1, tr("err_sp_bad_order", order=", ".join(sorted(order, key=pos.get))))
    gc = cfg.get("gate") or {}

    def section(h: str) -> str:
        got = _section_text(lines, rf"^##\s+{re.escape(h)}(?::|\s|$)")
        return got[1] if got else ""

    def has_table(body: str, cols: list[str]) -> bool:
        for row in re.findall(r"^\s*\|(.+)\|\s*$", body, re.M):
            low = row.casefold()
            if all(c.casefold() in low for c in cols):
                return True
        return False

    for h, cols in (gc.get("tables") or {}).items():
        body = section(h)
        if body and not has_table(body, cols):
            err(1, tr("err_gate_table", sec=h, cols=" | ".join(cols)))
    f2 = section("FAQ 2")
    if f2 and not (re.search(r"^\s*\|.*(?:20\d\d|Y(?:ear)?\s*1|Год\s*1)", f2, re.M)
                   and re.search(r"^\s*\|\s*Output", f2, re.M | re.I)
                   and re.search(r"^\s*\|\s*Input", f2, re.M | re.I)):
        err(1, tr("err_gate_forecast"))
    # согласование — факт о людях: без тега источника или номера обязательства это выдумка
    for row in re.findall(r"^\s*\|(.+)\|\s*$", section("FAQ 3"), re.M):
        if _AGREED.search(row) and not _AGREED_OK.search(row):
            err(1, tr("err_gate_agreed", row=" | ".join(c.strip() for c in row.split("|"))[:110]))
    f4 = section("FAQ 4")
    if f4 and not re.search(r"(?i)\bnon[- ]blocking\b|\bblocking\b", "\n".join(
            l for l in f4.splitlines() if l.lstrip().startswith("|") and "Blocking/Non" not in l)):
        err(1, tr("err_gate_blocking"))
    f5 = section("FAQ 5")
    m = re.search(r"GATE\s*2\s*date\W*(\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4})", f5, re.I)
    if f5 and not m:
        err(1, tr("err_gate_date", lo=gc.get("gate2_days", [60, 120])[0], hi=gc.get("gate2_days", [60, 120])[1]))
    elif m:
        rv = re.search(r"Gate 1,\s*(\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4})", "\n".join(lines))
        def _d(s: str):
            try:
                return (_dt.date.fromisoformat(s) if "-" in s
                        else _dt.date(int(s[6:]), int(s[3:5]), int(s[:2])))
            except ValueError:  # 31.02 — такой даты нет
                return None
        lo, hi = gc.get("gate2_days", [60, 120])
        g2, g1 = _d(m.group(1)), _d(rv.group(1)) if rv else None
        if g2 is None or (g1 and not lo <= (g2 - g1).days <= hi):
            err(1, tr("err_gate_date", lo=lo, hi=hi))
        why = non_working_day(g2, lang) if g2 else None
        if why:
            err(1, tr("err_gate_day_off", date=m.group(1), why=why))
    dup = sorted({d.group(1) for l in lines for d in re.finditer(r"(\[\^\d+\])\1", l)})
    if dup:
        warns.append(tr("warn_dup_footnote", notes=", ".join(dup)))
    es = section("Executive Summary")
    if es:
        n = len(re.findall(r"[0-9A-Za-zА-Яа-яЁё]+", "\n".join(
            l for l in es.splitlines() if not l.lstrip().startswith(("|", ">", "<!--")))))
        hi = gc.get("exec_summary_words", 220)
        if n > hi:
            warns.append(tr("warn_gate_exec_long", n=n, m=hi))
