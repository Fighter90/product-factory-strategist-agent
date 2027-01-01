"""Six-pager в формате стратегического меморандума (narrative memo) с оформлением по ГОСТ 7.32.

Зачем. Прежний six-pager повторял FAQ-формат (FAQ-1…6). Руководитель
продукта защищает стратегию перед комитетом по меморандуму: Amazon — «введение →
цели → принципы → состояние дел → уроки → стратегические приоритеты → FAQ в
приложении» (narrative memo, ≈6 страниц, детали — в приложениях); практика продуктовых
комитетов добавляет «светофор» согласований (аналитика / финансы), пресс-релиз, трекшн- и
финансовая модель, «что важно обсудить» и «когда следующая защита». Документ для
комитета оформляется по ГОСТ 7.32-2017 (структурные элементы РЕФЕРАТ, СОДЕРЖАНИЕ,
ВВЕДЕНИЕ, ЗАКЛЮЧЕНИЕ, СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ, ПРИЛОЖЕНИЕ А…; разделы
основной части нумеруются «1», «1.1»; таблицы «Таблица N — …»), DOCX — со
стилями ГОСТ (tools/pfs/docx.py, gost=True).

Формат проекта: `project.json → six_pager_format` = "memo" (новые проекты,
`pfs new`) или "faq" (прежние проекты без поля — обратная совместимость).
`pfs export --six-pager --format memo|faq` переключает и запоминает формат.

Сборка — тот же двухшаговый процесс PRO-46: инструмент собирает пакет данных
(six_pager_pack.json/.md) и каркас со слотами и расчётными артефактами
(юнит-экономика, матрица тактик, KPI, решение, светофор); текст по слотам пишет
субагент six-pager-writer по спецификации knowledge/templates/SIX_PAGER_PROMPT.md;
обязательный цикл `pfs check --six-pager` → 0 ошибок. `refresh()` (вызывается
в `pfs finish` и `pfs check --six-pager`) пересчитывает служебные части, которые
зависят от написанного текста: объём документа в реферате и СОДЕРЖАНИЕ.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import core, i18n

FORMATS = ("gate", "memo", "faq")
DEFAULT_NEW = "gate"      # формат новых проектов (pfs new): 6 Pager защиты Gate 1
LEGACY = "faq"            # проекты без поля six_pager_format

# Заголовки H2 меморандума по порядку (RU, ГОСТ: структурные элементы — прописными,
# разделы основной части — «N Название» без точки).
H2_RU = [
    "РЕФЕРАТ",
    "СВЕТОФОР СОГЛАСОВАНИЙ",
    "СОДЕРЖАНИЕ",
    "ВВЕДЕНИЕ",
    "1 Пресс-релиз",
    "2 Цели",
    "3 Принципы",
    "4 Состояние дел",
    "5 Уроки и выводы",
    "6 Стратегические приоритеты",
    "7 Трекшн-модель и экономика",
    "8 Метрики успеха и план проверки",
    "9 Риски",
    "10 Что важно обсудить",
    "11 Следующая защита",
    "ЗАКЛЮЧЕНИЕ",
    "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
    "ПРИЛОЖЕНИЕ А",
]
H2_EN = [
    "ABSTRACT",
    "APPROVALS TRAFFIC LIGHT",
    "CONTENTS",
    "INTRODUCTION",
    "1 Press release",
    "2 Goals",
    "3 Tenets",
    "4 State of the business",
    "5 Lessons learned",
    "6 Strategic priorities",
    "7 Traction model and economics",
    "8 Success metrics and validation plan",
    "9 Risks",
    "10 What we need to discuss",
    "11 Next review",
    "CONCLUSION",
    "REFERENCES",
    "APPENDIX A",
]
SUB_RU = {
    "4 Состояние дел": ["4.1 Рынок и тренды", "4.2 Конкуренты и альтернативы",
                        "4.3 Сегменты и задачи пользователей", "4.4 Путь пользователя сегодня и барьеры"],
    "6 Стратегические приоритеты": ["6.1 Рассмотренные варианты и выбор",
                                    "6.2 Ценностное предложение и путь пользователя завтра",
                                    "6.3 Инициативы и тактики", "6.4 Необходимые возможности",
                                    "6.5 Дорожная карта и вклад инициатив"],
    "7 Трекшн-модель и экономика": ["7.1 Трекшн-модель", "7.2 Юнит-экономика",
                                    "7.3 Сценарии и чувствительность"],
}
SUB_EN = {
    "4 State of the business": ["4.1 Market and trends", "4.2 Competitors and alternatives",
                                "4.3 Segments and user jobs", "4.4 Today's user journey and barriers"],
    "6 Strategic priorities": ["6.1 Options considered and the choice",
                               "6.2 Value proposition and tomorrow's journey",
                               "6.3 Initiatives and tactics", "6.4 Required capabilities",
                               "6.5 Roadmap and initiative contribution"],
    "7 Traction model and economics": ["7.1 Traction model", "7.2 Unit economics",
                                       "7.3 Scenarios and sensitivity"],
}

VOLUME_MARK = "<!-- gost:volume -->"
TOC_MARK = "<!-- gost:toc -->"
WORDS_PER_PAGE = 330   # ГОСТ 7.32: 12 пт, полуторный интервал, поля 30/15/20/20 мм


def fmt_of(pdir: Path) -> str:
    """Формат six-pager проекта: project.json → six_pager_format; без поля — прежний FAQ."""
    meta = core.read_json(pdir / "project.json", {}) or {}
    f = meta.get("six_pager_format")
    return f if f in FORMATS else LEGACY


def set_fmt(pdir: Path, fmt: str) -> None:
    if fmt not in FORMATS:
        raise core.PfsError(f"Формат six-pager: {', '.join(FORMATS)}")
    meta = core.read_json(pdir / "project.json", {}) or {}
    if meta.get("six_pager_format") != fmt:
        meta["six_pager_format"] = fmt
        core.write_json(pdir / "project.json", meta)


def detect(text: str) -> str | None:
    """Формат по самому документу: Executive Summary + «FAQ 1:» — 6 Pager Gate 1; FAQ-1 —
    прежний; РЕФЕРАТ/ABSTRACT + ВВЕДЕНИЕ — меморандум."""
    if re.search(r"^##\s+Executive Summary\s*$", text, re.M) and re.search(r"^##\s+FAQ 1:", text, re.M):
        return "gate"
    if re.search(r"^##\s+FAQ-1\b", text, re.M):
        return "faq"
    if re.search(r"^##\s+(РЕФЕРАТ|ABSTRACT)\s*$", text, re.M) and \
            re.search(r"^##\s+(ВВЕДЕНИЕ|INTRODUCTION)\s*$", text, re.M):
        return "memo"
    return None


# ---------- светофор согласований ----------

def _light(ok: bool, warn: bool, lang: str) -> str:
    if lang == "en":
        return "green" if ok else ("amber" if warn else "red")
    return "зелёный" if ok else ("жёлтый" if warn else "красный")


def traffic_light(pdir: Path, lang: str = "ru") -> str:
    """Таблица «светофор»: кто подтверждает и в каком статусе каждая опора документа.
    Статусы считаются из реестра и проверок, а не вписываются рукой:
    доказательства — pfs check; расчёты — calcs.json и Excel; red team — раздел
    возражений в 03; пробелы — открытые строки «Чего мы не знаем»; решение — D###."""
    from . import check, gaps, sources  # локально: check импортирует sixpager_lint → memo
    en = lang == "en"
    rows: list[tuple[str, str, str, str]] = []
    try:
        qc = check.run(pdir, strict=False, sixpager=False)
        errs, score = len(qc.get("errors", [])), qc.get("score")
    except Exception:  # noqa: BLE001 — светофор не должен ронять сборку
        errs, score = 1, None
    rev = core.read_json(pdir / "outputs" / ".review_state.json")
    conc = sources.concentration(pdir)
    rows.append((
        "Evidence base" if en else "Доказательная база",
        "evidence-auditor, pfs check" if en else "аудитор доказательств (evidence-auditor), pfs check",
        _light(errs == 0 and bool(rev) and not conc and (score or 0) >= 80, errs == 0, lang),
        (f"quality score {score}/100, errors {errs}; review lock: {'yes' if rev else 'no'}" if en else
         f"контроль качества {score}/100, ошибок {errs}; ревизия зафиксирована: {'да' if rev else 'нет'}")
        + ((f"; {conc[1]} of {conc[2]} cited sources come from {conc[0]}" if en else
            f"; {conc[1]} из {conc[2]} цитируемых источников — {conc[0]}") if conc else "")))
    calcs = core.read_json(pdir / "calcs.json", {}) or {}
    books = core.files((pdir / "outputs" / "attachments"), "*.xlsx")
    example = "ПРИМЕР" in str(calcs) or "EXAMPLE" in str(calcs)
    ue = calcs.get("unit_econ") or {}
    gaps_ue = [n for k, n in (("arpu", "ARPU"), ("vc_share", "VC"), ("cac", "CAC"), ("churn_month", "churn"))
               if ue and ue.get(k) is None and not (k == "arpu" and ue.get("tiers"))]
    rows.append((
        "Calculations and financial model" if en else "Расчёты и финансовая модель",
        "data analyst (calc)" if en else "аналитик данных (pfs calc)",
        _light(bool(calcs) and bool(books) and not example and not gaps_ue, bool(calcs), lang),
        (f"calcs.json: {'yes' if calcs else 'no'}; Excel workbooks: {len(books)}"
         + ("; contains EXAMPLE values" if example else "")
         + (f"; no data: {', '.join(gaps_ue)}" if gaps_ue else "") if en else
         f"calcs.json: {'есть' if calcs else 'нет'}; Excel-книг: {len(books)}"
         + ("; есть значения «ПРИМЕР»" if example else "")
         + (f"; нет данных: {', '.join(gaps_ue)}" if gaps_ue else ""))))
    opt = pdir / "outputs" / "03_options.md"
    otext = opt.read_text(encoding="utf-8") if opt.exists() else ""
    red = bool(re.search(r"(?i)red[ -]team|возражени|objection", otext))
    rows.append((
        "Red team objections" if en else "Возражения red team",
        "red-team subagent" if en else "субагент red-team",
        _light(red, bool(otext), lang),
        ("objections recorded in the options analysis" if red else "no objections recorded") if en else
        ("возражения учтены в анализе вариантов" if red else "возражения не записаны")))
    try:
        sit = (pdir / "outputs" / "02_situation.md")
        sit_ok = sit.exists()
        gl = gaps.listed(sit.read_text(encoding="utf-8")) if sit.exists() else []
        open_gaps = [g for g in gl if not g.get("closed")]
    except Exception:  # noqa: BLE001
        open_gaps = []
    rows.append((
        "Data gaps" if en else "Пробелы данных",
        "product lead" if en else "руководитель продукта",
        _light(sit_ok and not open_gaps, sit_ok and len(open_gaps) <= 5, lang),
        ("the situation document (02) is not written" if en else "картина ситуации (02) не написана") if not sit_ok else
        (f"open gaps: {len(open_gaps)} (to be closed by the validation plan)" if en else
         f"открытых пробелов: {len(open_gaps)} (закрываются планом проверки)")))
    decs = core.read_jsonl(pdir / "decisions.jsonl")
    last = decs[-1] if decs else {}
    st = last.get("status") or ("none" if en else "нет")
    rows.append((
        "Decision and commitments" if en else "Решение и обязательства",
        "decision owner" if en else "владелец решения",
        _light(st == "accepted", bool(last), lang),
        ({"accepted": "accepted by the decision owner", "proposed": "proposed, awaiting approval"}.get(st, f"status: {st}")
         if en else {"accepted": "принято владельцем решения", "proposed": "предложено, ждёт утверждения"}
         .get(st, f"статус: {st}"))))
    head = ("| Area | Who confirms | Status | Basis |" if en else
            "| Направление | Кто подтверждает | Статус | Основание |")
    return head + "\n|---|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows)


# ---------- служебные части, зависящие от текста: объём и содержание ----------

def _volume_line(text: str, lang: str, pages_exact: int | None = None) -> str:
    lines = text.splitlines()
    first = next((i for i, l in enumerate(lines) if l.startswith("## ")), 0)  # таблица титула не в счёт
    tables = sum(1 for i, l in enumerate(lines)
                 if i > first and l.lstrip().startswith("|") and not lines[i - 1].lstrip().startswith("|"))
    sources = len(re.findall(r"^\[\^\d+\]:", text, re.M))
    appendices = len(re.findall(r"^##\s+(ПРИЛОЖЕНИЕ|APPENDIX)\s+[A-ZА-Я]\b", text, re.M))
    words = len(re.findall(r"[0-9A-Za-zА-Яа-яЁё][0-9A-Za-zА-Яа-яЁё'’-]*", text))
    pages = max(1, round(words / WORDS_PER_PAGE))
    if pages_exact:  # после сборки PDF — фактический объём (ГОСТ 7.32 п. 5.5.2)
        if lang == "en":
            return (f"Document: {pages_exact} pp., {tables} tables, {sources} sources, "
                    f"{appendices} appendices.")
        return f"Документ: {pages_exact} с., {tables} табл., {sources} источн., {appendices} прил."
    if lang == "en":
        return (f"Document: ~{pages} pp. (estimate for A4, 12 pt, 1.5 spacing), {tables} tables, "
                f"{sources} sources, {appendices} appendices.")
    return (f"Документ: ~{pages} с. (оценка для А4, 12 пт, полуторный интервал), {tables} табл., "
            f"{sources} источн., {appendices} прил.")


def _toc(text: str) -> str:
    out, in_app = [], False
    for l in text.splitlines():
        m = re.match(r"^(#{2,3})\s+(.+?)\s*$", l)
        if not m:
            continue
        title = m.group(2)
        if len(m.group(1)) == 2:
            in_app = bool(re.match(r"^(ПРИЛОЖЕНИЕ|APPENDIX)\b", title))
        elif in_app:  # вопросы FAQ и подразделы приложений — не в содержание
            continue
        if title in ("СОДЕРЖАНИЕ", "CONTENTS"):
            continue
        out.append(("  " if len(m.group(1)) == 3 else "") + f"- {title}")
    return "\n".join(out)


_FN_DEF = re.compile(r"^\[\^(\d+)\]:(.*)$", re.M)
_FN_SID = re.compile(r"\*\*(S\d{3,})\*\*")
_SENTINEL = "\u2063PFS-REFS\u2063"


def renumber_footnotes(pdir: Path, text: str, lang: str = "ru") -> str:
    """Сноски меморандума — по ГОСТ 7.32: сквозные [N] в порядке первого упоминания, в списке
    только процитированные источники. Автор (six-pager-writer) пишет теги [C###]/[S###] прямо
    в тексте или ставит [^N] из уже собранного списка — здесь всё сводится к одной нумерации:
    [^N] → S### по текущему списку, затем общий проход _footnote_plan (теги → [^N], список
    заново). Сноска без S### в определении (написана руками) — список не трогаем."""
    from . import export as ex  # локально: export импортирует memo
    heads = [h for h in (H2_EN if lang == "en" else H2_RU) if h.startswith(("СПИСОК", "REFERENCES"))]
    if not heads or (lang == "en" and i18n.lang_of(pdir) != "en"):
        return text  # EN-версия русского проекта: названия источников в реестре русские, список переводит автор
    m = re.search(rf"^##\s+{re.escape(heads[0])}\s*$", text, re.M)
    if not m:
        return text
    nxt = re.search(r"^##\s", text[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(text)
    section = text[m.end():end]
    nmap: dict[str, str] = {}
    known: dict[str, str] = {}  # сила доказательства из прошлой сборки: теги [C###] в тексте уже стали [^N]
    for n, rest in _FN_DEF.findall(section):
        sid = _FN_SID.search(rest)
        if not sid:
            return text
        nmap[n] = sid.group(1)
        g = re.search(r"(?:сила доказательства|evidence grade) ([A-D])\b", rest)
        if g:
            known[sid.group(1)] = g.group(1)
    body = text[:m.start()] + _SENTINEL + text[end:]
    if not nmap and not re.search(r"\[[CS]\d{3,}\]", body):
        return text
    body = re.sub(r"(?<!\])( ?)\[\^(\d+)\]|\[\^(\d+)\]",
                  lambda x: (x.group(1) or "") + f"[{nmap[x.group(2) or x.group(3)]}]"
                  if (x.group(2) or x.group(3)) in nmap else x.group(0), body)
    body, foot = ex._footnote_plan(pdir, body, gost=True, lang=lang, known=known)
    refs = (f"## {heads[0]}\n\n" + (foot or (
        "> No sources cited: put [C###] tags in the text and run pfs check --six-pager." if lang == "en" else
        "> Нет процитированных источников: проставьте теги [C###] в тексте и выполните pfs check --six-pager.")) + "\n\n")
    return body.replace(_SENTINEL, refs, 1)


def refresh(path: Path, lang: str = "ru", pages: int | None = None, lights: bool = True) -> bool:
    """Пересчитать сноски и список источников, объём (реферат) и СОДЕРЖАНИЕ по текущему тексту.
    lights=False — светофор не трогать: pfs check не меняет оценку в готовом документе, это делает pfs finish.
    True — файл изменён."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    kind = detect(text)
    if kind not in ("memo", "gate"):
        return False
    new = renumber_footnotes(path.parent.parent, text, lang)
    if kind == "gate":
        new = renumber_captions(new)
        new = _refresh_lights(path.parent.parent, new, lang) if lights else new
    new = _final_header_note(new, lang)
    text_for_volume = new
    if VOLUME_MARK in new:
        new = re.sub(rf"^{re.escape(VOLUME_MARK)}.*$",
                     lambda _m: f"{VOLUME_MARK} {_volume_line(text_for_volume, lang, pages)}", new, count=1, flags=re.M)
    if TOC_MARK in new:
        start = new.index(TOC_MARK)
        nxt = re.search(r"^##\s", new[start:], re.M)
        end = start + nxt.start() if nxt else len(new)
        new = new[:start] + TOC_MARK + "\n\n" + _toc(new) + "\n\n" + new[end:]
    if new != text:
        core.atomic_write(path, new)
        return True
    return False



_LIGHT_CAPTION = re.compile(r"^(?:Таблица|Table) \d+ — (?:Светофор готовности|Readiness traffic light).*$", re.M)
_FINAL_NOTE = {
    "ru": "> Полная версия с доказательствами — REPORT.md. Теги [C###] ведут в реестр утверждений, "
          "сноски [^N] — в список источников.",
    "en": "> Full version with the evidence trail: REPORT.md. Tags [C###] point to the claim registry; "
          "numbered notes [^N] point to the references.",
}


def _refresh_lights(pdir: Path, text: str, lang: str) -> str:
    """Светофор — по текущему реестру: документ пишут до решения, а finish собирает его после
    (находка сквозного прогона: «Решение — красный», хотя D001 уже принято)."""
    m = _LIGHT_CAPTION.search(text)
    if not m:
        return text
    rest = text[m.end():]
    tm = re.search(r"(?:\n[ \t]*)*\n(\|[^\n]*(?:\n\|[^\n]*)*)", rest)
    if not tm or tm.start() > 4:
        return text
    try:
        fresh = traffic_light(pdir, lang)
    except Exception:  # noqa: BLE001 — светофор не должен ронять сборку
        return text
    s, e = m.end() + tm.start(1), m.end() + tm.end(1)
    return text[:s] + fresh + text[e:]


def _final_header_note(text: str, lang: str) -> str:
    """Служебная пометка каркаса («собраны командой pfs export…») в готовом документе не нужна:
    когда слотов не осталось, она заменяется обычной сноской на REPORT.md."""
    if core.SIX_PAGER_SLOT_MARK in text or core.EN_DRAFT_MARK in text:
        return text
    note = _FINAL_NOTE["en" if lang == "en" else "ru"]
    return re.sub(r"^> Каркас и пакет данных собраны .*командой `pfs export --six-pager`.*$",
                  lambda _m: note, text, count=1, flags=re.M)

# ---------- каркас ----------

def build(pdir: Path, lang: str = "ru") -> Path:
    """Каркас меморандума: пакет данных + слоты + расчётные артефакты + светофор."""
    from . import export as ex  # локально: export импортирует memo
    meta = core.read_json(pdir / "project.json", {}) or {}
    ex.build_six_pager_pack(pdir)
    en = lang == "en"

    def slot(ru: str, en_what: str) -> str:
        return ex._en_pending(en_what) if en else ex._slot(ru)

    H = H2_EN if en else H2_RU
    S = SUB_EN if en else SUB_RU
    decs = core.read_jsonl(pdir / "decisions.jsonl")
    owner = (decs[-1].get("owner") if decs else None) or meta.get("owner_role", "")
    if en and re.search(r"[а-яё]", owner, re.I):  # EN-документ без кириллицы (BUG B-05)
        owner = "product lead"
    owner = owner[:1].upper() + owner[1:]  # ячейка титульной таблицы — с прописной
    p: list[str] = []
    title = meta.get("title", "")
    cell_title, cell_owner = title.replace("|", "/"), str(owner).replace("|", "/")  # черта ломает таблицу
    p += [f"# {title}: {'strategy memo (six-pager)' if en else 'стратегический меморандум (six-pager)'}", ""]
    if en:
        p += [f"{core.EN_DRAFT_MARK} Assembled {core.now()[:16]} by `pfs export --six-pager` "
              "(memo format: narrative memo, GOST 7.32 layout). The six-pager-writer writes "
              "each section in plain English from outputs/six_pager_pack.md per "
              "knowledge/templates/en/SIX_PAGER_PROMPT.md; mandatory loop: write → `pfs check "
              "--six-pager` → 0 errors.", ""]
    else:
        p += [f"> Каркас и пакет данных собраны {core.now()[:16]} командой `pfs export --six-pager` "
              "(формат меморандума (narrative memo), оформление — ГОСТ 7.32). Текст по слотам пишет "
              "субагент `six-pager-writer` из `outputs/six_pager_pack.md` по спецификации "
              "`knowledge/templates/SIX_PAGER_PROMPT.md`; обязательный цикл: написать → "
              "`pfs check --six-pager` → 0 ошибок. Рабочие документы 02–07 не вставляются — "
              "полная версия с доказательствами в REPORT.md.", ""]
    # Титульный лист (ГОСТ 7.32, п. 6.1 — сокращённо для внутреннего документа)
    p += [("| Field | Value |" if en else "| Поле | Значение |"), "|---|---|",
          (f"| Document | Strategy memo (six-pager) |" if en else
           "| Вид документа | Стратегический меморандум (six-pager) |"),
          (f"| Product / initiative | {cell_title} |" if en else f"| Продукт / инициатива | {cell_title} |"),
          (f"| Owner | {owner} |" if en else f"| Ответственный | {owner} |"),
          (f"| Date | {core.today()} |" if en else f"| Дата | {core.today()} |"), ""]
    p += [f"**{'Request' if en else 'Запрос'}:** {meta.get('question', '')}", ""]

    # РЕФЕРАТ
    p += [f"## {H[0]}", "", f"{VOLUME_MARK} {_volume_line('', lang)}", "",
          slot("КЛЮЧЕВЫЕ СЛОВА — 5–15 слов или словосочетаний прописными буквами в именительном "
               "падеже через запятую; затем текст реферата до 850 знаков: объект, цель, метод, "
               "результат (рекомендация), эффект в числах со сносками, что решает комитет.",
               "KEYWORDS — 5–15 upper-case keywords; then an abstract up to 850 characters: object, "
               "goal, method, result (recommendation), quantified effect, what the committee decides"),
          ""]
    # СВЕТОФОР
    p += [f"## {H[1]}", "", traffic_light(pdir, lang), "",
          ("> Statuses are computed from the registry and checks (`pfs export --six-pager`); "
           "an amber or red line must be addressed in section 10." if en else
           "> Статусы посчитаны из реестра и проверок; жёлтая или красная строка обязательно "
           "разбирается в разделе 10 «Что важно обсудить»."), ""]
    # СОДЕРЖАНИЕ
    p += [f"## {H[2]}", "", TOC_MARK, "", ""]
    # ВВЕДЕНИЕ
    p += [f"## {H[3]}", "",
          slot("Полстраницы, самодостаточно для человека не из команды: проблема пользователя "
               "и бизнеса (числа со сносками), почему сейчас, что предлагаем одной фразой, какое "
               "решение просим у комитета и чего оно стоит. Пишется последним.",
               "half a page, self-sufficient: user and business problem, why now, the proposal in "
               "one sentence, the decision requested and its cost"), ""]
    # 1 Пресс-релиз
    p += [f"## {H[4]}", "",
          slot("Пресс-релиз из будущего (working backwards): заголовок, подзаголовок, дата "
               "запуска, проблема клиента, решение, цитата руководителя, цитата клиента "
               "(пометка «гипотеза»), как начать пользоваться. 150–250 слов.",
               "working-backwards press release: headline, subheading, launch date, customer "
               "problem, solution, leader quote, customer quote (marked hypothesis), how to start"), ""]
    # 2 Цели
    p += [f"## {H[5]}", "",
          slot("Цели — таблица «Цель | Метрика | Сегодня | Цель | Срок | Основание»: 3–6 "
               "измеримых целей (бизнес и продукт); у каждой база → цель → дата и сноска.",
               "goals table: Goal | Metric | Today | Target | Date | Basis (3–6 measurable goals)"), ""]
    # 3 Принципы
    p += [f"## {H[6]}", "",
          slot("4–6 принципов (tenets) формата «Мы выбираем X, даже если Y»: они разрешают "
               "споры о приоритетах без эскалации; каждый связан с данными или ограничением.",
               "4–6 tenets in the form 'We choose X even when Y'"), ""]
    # 4 Состояние дел
    p += [f"## {H[7]}", ""]
    p += [f"### {S[H[7]][0]}", "",
          slot("Объём и динамика рынка диапазонами со сносками; 5–7 трендов с жирным "
               "заголовком и следствием для продукта; окно возможностей и его срок.",
               "market size ranges with footnotes; 5–7 trends with implication for the product"), ""]
    p += [f"### {S[H[7]][1]}", "",
          slot("Таблица «Игрок/способ | Ключевое преимущество | Механика роста | Риск для нас "
               "(Высокий/Средний/Низкий)», включая «ничего не делать» и самодельные решения; "
               "абзац «чего не хватает никому».",
               "competitors table incl. do-nothing and DIY alternatives; what nobody offers"), ""]
    p += [f"### {S[H[7]][2]}", "",
          slot("Сегменты по барьеру входа: таблица «Сегмент | Кто | Размер | Задача (JTBD) | "
               "Чем решают сегодня | Барьер»; расчёт приоритета (ёмкость / стоимость "
               "привлечения / конкуренция) и вывод, какой сегмент первый.",
               "segments by entry barrier with size, JTBD, today's solution; prioritisation"), ""]
    p += [f"### {S[H[7]][3]}", "",
          slot("Путь пользователя сегодня (CJM as-is): таблица «Этап | Действие | Боль | "
               "Потеря в воронке (число со сноской или «пробел»)».",
               "as-is customer journey: Stage | Action | Pain | Funnel loss"), ""]
    # 5 Уроки
    p += [f"## {H[8]}", "",
          slot("Честно: что мы знаем твёрдо (факты силы A–B), что оказалось неверным или "
               "противоречит друг другу, чего не знаем и как узнаем (пробелы → проверка), "
               "что изменило рекомендацию. Без полировки неудач.",
               "brutally honest: what we know (A–B), what proved wrong, what we don't know"), ""]
    # 6 Стратегические приоритеты
    p += [f"## {H[9]}", ""]
    p += [f"### {S[H[9]][0]}", "",
          slot("Таблица вариантов «Вариант | Ставка | Эффект (диапазон) | Затраты | Риск | "
               "Вердикт», включая «оставить как есть» и «закрыть»; самые сильные возражения "
               "red team и почему выбранный вариант их переживает.",
               "options table incl. keep-as-is and exit; strongest red-team objections"), ""]
    p += [f"### {S[H[9]][1]}", "",
          slot("Ценностное предложение для каждого сегмента (USP: для кого, задача, чем лучше "
               "альтернативы, доказательство) и путь пользователя завтра (CJM to-be): что "
               "меняется на каждом этапе 4.4 и какую потерю это снимает.",
               "USP per segment and the to-be journey"), ""]
    p += [f"### {S[H[9]][2]}", ""]
    matrix = None if en else ex._tactics_matrix(pdir, lang)
    p += [slot("3–4 инициативы-драйвера: «**Первый драйвер** — …», ключевые направления, "
               "расчёт эффекта (формула → подстановка → результат), ответ на сильнейшее "
               "возражение; ниже — матрица «Инициатива | Фокус | Потребности | Решения».",
               "3–4 driver initiatives with effect calculations; tactics matrix"), ""]
    if matrix:
        p += [("Матрица тактик (из Outcome-роадмапа 04):"), "", matrix, ""]
    p += [f"### {S[H[9]][3]}", "",
          slot("Необходимые возможности (capabilities): таблица «Возможность | Есть сейчас | "
               "Что нужно | Кто / ресурс (чел.-мес) | Срок» — технологии, данные, процессы, "
               "команда, партнёры, юридические условия.",
               "capabilities table: Capability | Have now | Need | Who / effort | When"), ""]
    p += [f"### {S[H[9]][4]}", "",
          slot("Дорожная карта: таблица по кварталам первого года («Квартал | Что запускаем | "
               "Результат | Контрольная точка») и вехи на 3 года; распределение вклада "
               "инициатив списком с процентами (сумма 100) и обоснованием веса; "
               "параллельные треки.",
               "quarterly roadmap for year 1, milestones to year 3, contribution % list summing to 100"), ""]
    # 7 Трекшн и экономика
    p += [f"## {H[10]}", ""]
    p += [f"### {S[H[10]][0]}", "",
          slot("Трекшн-модель по кварталам: таблица «Метрика | Q1 | Q2 | Q3 | Q4 | Год 2 | "
               "Год 3» (аудитория, активация, удержание, выручка), допущения со сносками.",
               "traction model by quarter: metric × Q1–Q4, year 2, year 3"), ""]
    p += [f"### {S[H[10]][1]}", ""]
    ue = ex._unit_econ_block(pdir, lang)
    if ue:
        p += [ue, ""]
    else:
        p += [slot("Юнит-экономика: формула → подстановка → результат (выручка на "
                   "пользователя, переменные затраты, стоимость привлечения, LTV/CAC, "
                   "окупаемость) — числа совпадают с Excel-приложением.",
                   "unit economics: formula → substitution → result, matching the Excel appendix"), ""]
    p += [f"### {S[H[10]][2]}", "",
          slot("Сценарии «базовый / сдержанный / неблагоприятный» с итогом в деньгах и "
               "порогом решения; чувствительность к 2–3 ключевым допущениям.",
               "base / conservative / adverse scenarios and sensitivity"), ""]
    # 8 Метрики
    kpi = None if en else ex._kpi_table(pdir, lang)
    p += [f"## {H[11]}", "",
          slot("KPI в двух плоскостях (бизнес / продукт): база → цель к сроку → порог "
               "действия; контр-метрики по ударам red team; дизайн проверки (A/B, MDE, срок) "
               "и критерии «продолжаем / меняем / останавливаем».",
               "business and product KPIs: baseline → target → action threshold; counter-metrics"), ""]
    if kpi:
        p += [kpi, ""]
    # 9 Риски
    p += [f"## {H[12]}", "",
          slot("Реестр рисков: таблица «Риск | Тип (продукт/тех/операции/регуляторика/рынок) | "
               "Вероятность | Влияние | Мера | Сигнал раннего предупреждения».",
               "risk register: Risk | Type | Probability | Impact | Mitigation | Early signal"), ""]
    # 10 Что важно обсудить
    p += [f"## {H[13]}", "",
          slot("Решение, которое просим у комитета (что, бюджет, люди, срок), и 3–5 вопросов "
               "для обсуждения: спорные допущения, жёлтые/красные строки светофора, "
               "конфликты с другими командами.",
               "the decision requested (what, budget, people, date) and 3–5 discussion points"), ""]
    dec = None if en else ex._decision_block(pdir, lang)
    if dec:
        p += [dec, ""]
    # 11 Следующая защита
    p += [f"## {H[14]}", "",
          slot("Дата следующей защиты (ГГГГ-ММ-ДД), что покажем к ней (метрики пилота, "
               "закрытые пробелы) и критерии «расширяем / меняем / останавливаем».",
               "next review date (YYYY-MM-DD), what we will show, go / change / stop criteria"), ""]
    # ЗАКЛЮЧЕНИЕ
    p += [f"## {H[15]}", "",
          slot("Пять-семь предложений: вывод, рекомендация, эффект, главное условие успеха, "
               "что произойдёт без решения.",
               "five to seven sentences: conclusion, recommendation, effect, key condition"), ""]
    body = "\n".join(p)
    foot = None
    if not en:
        body, foot = ex._footnote_plan(pdir, body, gost=True)
    p = [body, "", f"## {H[16]}", ""]
    if en:
        p += [ex._en_pending("numbered references in order of first mention: publisher, title, "
                             "[Electronic resource], URL, access date, grade A–D"), ""]
    else:
        p += [foot or ("> Нет процитированных источников: проставьте теги [C###] в документах "
                       "00–07 и пересоберите six-pager."), ""]
    p += [f"## {H[17]} {'Questions and answers (FAQ)' if en else 'Вопросы и ответы (FAQ)'}", "",
          slot("Не меньше 8 вопросов комитета с ответами (подзаголовок ### на вопрос): "
               "внешние (клиент, рынок, конкуренты) и внутренние (деньги, люди, риски, "
               "что если не получится). Детали, не вошедшие в шесть страниц, — здесь.",
               "at least 8 committee questions with answers (### per question)"), ""]
    att = ex.attachments_table(pdir, lang)
    p += [f"## {'APPENDIX B Excel models' if en else 'ПРИЛОЖЕНИЕ Б Excel-модели'}", "",
          att or ("> Not yet: `pfs calc all`." if en else "> Ещё нет: `pfs calc all`."), "",
          ("> Formulas recalculate on open (Excel / Numbers / LibreOffice). Full evidence — REPORT.md."
           if en else
           "> Формулы пересчитываются при открытии (Excel / Numbers / LibreOffice). Полная версия "
           "с доказательствами — REPORT.md."), ""]
    path = pdir / "outputs" / ("SIX_PAGER_EN.md" if en else "SIX_PAGER.md")
    core.atomic_write(path, "\n".join(p) + "\n")
    refresh(path, lang)
    core.log(pdir, "action", f"Собран outputs/{path.name} (меморандум (narrative memo), ГОСТ 7.32) "
                             "и пакет данных six_pager_pack", tool="pfs export --six-pager")
    return path


# ---------- 6 Pager защиты Gate 1 («6 вопросов, чтобы защитить новый проект») ----------
#
# Форма комитета продуктового портфеля: шапка (проект, фронтмен, гейт и дата ревью,
# срок от старта до гейта), Executive Summary (цель документа и что просим у ревью),
# Press Release (анонс от лица компании), затем шесть вопросов FAQ 1–6 — по-английски, как
# в оригинале, с русским переводом в скобках, — у каждого своя таблица: сегменты /
# потребности / ценностное предложение; эффект на три года без НДС; стейкхолдеры и их
# опасения; риски с пометкой Blocking / Non blocking; гипотезы / метод / критерий успеха
# и дата Gate 2 (≈ через три месяца); запросы и ресурсы до Gate 2. Источники — по ГОСТ 7.0.100
# (сквозные [N]); расчёты и Excel — в приложениях. DOCX — с типографикой ГОСТ 7.32.

GATE_H2_RU = ["Executive Summary", "Press Release", "FAQ 1", "FAQ 2", "FAQ 3", "FAQ 4", "FAQ 5",
              "FAQ 6", "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", "ПРИЛОЖЕНИЕ А"]
GATE_H2_EN = ["Executive Summary", "Press Release", "FAQ 1", "FAQ 2", "FAQ 3", "FAQ 4", "FAQ 5",
              "FAQ 6", "REFERENCES", "APPENDIX A"]
GATE_DAYS = (60, 120)   # Gate 2 — «примерно через три месяца» (можно меньше, но не больше)

# (вопрос по-английски, перевод) — {co}: компания-заказчик (project.json → company)
GATE_Q = {
    1: ("What customer problem are you going to address? What’s the problem scale? "
        "What is your product idea?",
        "Какую проблему клиента мы решаем? Насколько она масштабна? В чём идея продукта?"),
    2: ("How does this product idea benefit {co}? How does it align with {co}’s strategic moves? "
        "Why now is the right time to do this?",
        "Чем идея полезна {co_ru}? Как она связана со стратегией? Почему сейчас?"),
    3: ("Which stakeholders have signed off on your estimates and assumptions? Were there any "
        "concerns raised during these meetings? What commitments do you have from teams you need "
        "support from?",
        "Кто из стейкхолдеров согласовал оценки и допущения? Какие были опасения? Какие "
        "обязательства получены от команд?"),
    4: ("What are the risks (CX, T&S, etc.) for the customers and {co}?",
        "Какие риски для клиентов и {co_ru}?"),
    5: ("What are the success criteria and estimated date for Gate 2?",
        "Каковы критерии успеха и ожидаемая дата Gate 2?"),
    6: ("Do you have any requests between Gate 1 and Gate 2? What are your available resources "
        "(team size, etc.)?",
        "Какие запросы до Gate 2? Какие ресурсы у команды есть?"),
}
GATE_STAKEHOLDERS_RU = ["Other teams", "Back office (Legal, finance)", "Billing / Pricing",
                        "Customer Support", "Sales", "Marketing"]
BLOCKING_NOTE_RU = ("Примечание — * Blocking Risk: риск, который не даёт перейти на следующий этап и "
                    "запустить продукт, пока нет согласованного плана снижения с выделенными "
                    "ресурсами (если они нужны).")
BLOCKING_NOTE_EN = ("Note — * Blocking Risk: the risk that blocks passing to the next stage and the "
                    "product launch in the absence of an agreed mitigation plan with resource "
                    "allocation (if required).")


def gate_heading(n: int, lang: str = "ru", company: str = "") -> str:
    """Заголовок FAQ N: вопрос по-английски; в RU — с переводом в скобках (как в оригинале)."""
    en_q, ru_q = GATE_Q[n]
    co = company or "the company"
    en_q = en_q.format(co=co)
    if lang == "en":
        return f"FAQ {n}: {en_q}"
    return f"FAQ {n}: {en_q} ({ru_q.format(co_ru=company or 'компании')})"


_CAPTION = re.compile(r"^(Таблица|Table)\s+(\d+|[А-ЯA-Z]\.\d+)\s*([—–-])", re.M)


def renumber_captions(text: str) -> str:
    """Подписи «Таблица N — …» по порядку: в основной части — 1, 2, 3…; в приложении Б —
    «Таблица Б.1» (ГОСТ 7.32 п. 6.6.3). Автор пишет любые номера — здесь они сводятся."""
    out, n, app, k = [], 0, "", 0
    for line in text.splitlines(keepends=True):
        m_app = re.match(r"^##\s+(?:ПРИЛОЖЕНИЕ|APPENDIX)\s+([А-ЯA-Z])\b", line)
        if m_app:
            app, k = m_app.group(1), 0
        elif line.startswith("## "):
            app = ""
        m = _CAPTION.match(line)
        if m:
            if app:
                k += 1
                num = f"{app}.{k}"
            else:
                n += 1
                num = str(n)
            line = f"{m.group(1)} {num} {m.group(3)}" + line[m.end():]
        out.append(line)
    return "".join(out)


def build_gate(pdir: Path, lang: str = "ru") -> Path:
    """Каркас 6 Pager Gate 1: шапка, Executive Summary, Press Release, FAQ 1–6 с таблицами
    шаблона, источники по ГОСТ, приложения (расчёты, Excel). Текст по слотам — six-pager-writer."""
    from . import export as ex  # локально: export импортирует memo
    import datetime as _dt
    meta = core.read_json(pdir / "project.json", {}) or {}
    ex.build_six_pager_pack(pdir)
    en = lang == "en"

    def slot(ru: str, en_what: str) -> str:
        return ex._en_pending(en_what) if en else \
            ex._slot(ru).replace("SIX_PAGER_PROMPT.md", "SIX_PAGER_PROMPT_GATE.md")

    H = GATE_H2_EN if en else GATE_H2_RU
    company = meta.get("company", "")
    decs = core.read_jsonl(pdir / "decisions.jsonl")
    owner = (decs[-1].get("owner") if decs else None) or meta.get("owner_role", "")
    if en and re.search(r"[а-яё]", owner, re.I):
        owner = "product lead"
    owner = owner[:1].upper() + owner[1:]
    title = meta.get("title", "")
    cell_title, cell_owner = title.replace("|", "/"), str(owner).replace("|", "/")  # черта ломает таблицу
    today = core.today()
    try:
        start = _dt.date.fromisoformat(str(meta.get("created", today))[:10])
        life = (_dt.date.fromisoformat(today) - start).days
    except ValueError:
        life = 0
    gate2 = (_dt.date.fromisoformat(today) + _dt.timedelta(days=90)).isoformat()
    y1 = _dt.date.fromisoformat(today).year + 1  # горизонт прогноза: три года после ревью
    p: list[str] = [f"# {title}: 6 Pager — Gate 1", ""]
    if en:
        p += [f"{core.EN_DRAFT_MARK} Assembled {core.now()[:16]} by `pfs export --six-pager` "
              "(Gate 1 six-pager: Executive Summary, Press Release, FAQ 1–6). The six-pager-writer "
              "fills each slot in plain English from outputs/six_pager_pack.md; mandatory loop: "
              "write → `pfs check --six-pager` → 0 errors.", ""]
    else:
        p += [f"> Каркас и пакет данных собраны {core.now()[:16]} командой `pfs export --six-pager` "
              "(6 Pager защиты Gate 1: Executive Summary, Press Release, FAQ 1–6; оформление — ГОСТ "
              "7.32). Текст по слотам пишет субагент `six-pager-writer` из "
              "`outputs/six_pager_pack.md`; обязательный цикл: написать → `pfs check --six-pager` → "
              "0 ошибок. Полная версия с доказательствами — REPORT.md.", ""]
    if en:
        p += ["| Field | Value |", "|---|---|", f"| Project | {cell_title} |",
              f"| Frontman (PM) | {cell_owner} |", f"| Gate and review date | Gate 1, {today} |",
              f"| Product development life time (from kickoff to current gate) | {life} days |",
              "| Review result | pending |", f"| Date | {today} |", ""]
    else:
        p += ["| Поле | Значение |", "|---|---|", f"| Проект | {cell_title} |",
              f"| Фронтмен (PM) | {cell_owner} |", f"| Гейт и дата ревью | Gate 1, {today} |",
              f"| Срок от старта до текущего гейта (product development life time) | {life} дн. |",
              "| Результат ревью | на рассмотрении |", f"| Дата | {today} |", ""]
    # Executive Summary
    p += [f"## {H[0]}", "",
          slot("Цель документа (представить итоги discovery и стратегию) и что просим у ревью: "
               "одобрить стратегию и критерии успеха для перехода к Gate 2. Второй абзац — суть "
               "продукта одной-двумя фразами и ожидаемый эффект в числах со сносками.",
               "purpose of the document and the approval requested at this review; the product in "
               "one or two sentences and the expected effect"), ""]
    p += [("Table 1 — Readiness traffic light (computed from the registry and checks)" if en else
           "Таблица 1 — Светофор готовности (посчитан из реестра и проверок)"), "",
          traffic_light(pdir, lang), ""]
    # Press Release
    p += [f"## {H[1]}", "",
          slot("Анонс от лица компании (working backwards): **заголовок** и подзаголовок; "
               "проблема клиента и партнёров; как продукт её решает; цитата руководителя; цитата "
               "клиента с пометкой «гипотеза». 200–300 слов.",
               "announcement on behalf of the company: headline, customer problem, solution, "
               "leader quote, customer quote (marked hypothesis)"), ""]
    # FAQ 1
    p += [f"## {gate_heading(1, lang, company)}", "",
          slot("Кросс-сегментный контекст и первый фокус; масштаб проблемы и адресуемый рынок "
               "(диапазоны со сносками); ожидаемый эффект одной строкой; видение продукта и чем "
               "оно отличается от того, что есть.",
               "context and first focus; problem scale and addressable market; product vision"), "",
          ("Table 1 — Target segments and value proposition" if en else
           "Таблица 1 — Целевые сегменты и ценностное предложение"), "",
          "| Segment | Needs | Value proposition |", "|---|---|---|",
          "| <!-- slot: segment --> | <!-- slot: 2–4 needs --> | <!-- slot: value --> |" if en else
          "| <!-- slot: сегмент --> | <!-- slot: 2–4 потребности --> | <!-- slot: ценность --> |", ""]
    # FAQ 2
    p += [f"## {gate_heading(2, lang, company)}", "",
          slot("Польза для компании и связь со стратегией; почему сейчас (окно возможностей); "
               "каннибализация существующего продукта и инкрементальная доля эффекта.",
               "benefit to the company, strategic fit, why now, cannibalisation"), "",
          ("Table 2 — Three-year impact forecast (excluding VAT, not a budget)" if en else
           "Таблица 2 — Прогноз эффекта на три года (без НДС, в бюджет не идёт)"), "",
          f"| Metrics | {y1} | {y1 + 1} | {y1 + 2} | Total |", "|---|---|---|---|---|",
          ("| Output: revenue uplift, m (state the currency) | <!-- slot: year 1 --> | <!-- slot --> | <!-- slot: or 'estimate by Gate 2' --> | <!-- slot --> |" if en else
           "| Output: прирост выручки, млн руб. | <!-- slot: год 1 --> | <!-- slot --> | <!-- slot: или «оценка к Gate 2» --> | <!-- slot --> |"),
          ("| Input: <!-- slot: audience, conversion, price, churn; one row per driver --> | <!-- slot --> | <!-- slot --> | <!-- slot --> | — |" if en else
           "| Input: <!-- slot: аудитория, конверсия, чек, отток — по строке на драйвер --> | <!-- slot --> | <!-- slot --> | <!-- slot --> | — |"), "",
          slot("Затраты этапа discovery и известные затраты (команда, инфраструктура) без НДС.",
               "discovery-stage and other known costs, excluding VAT"), ""]
    # FAQ 3
    p += [f"## {gate_heading(3, lang, company)}", "",
          slot("С кем проведён roadshow (бизнес-заказчики, поддерживающие команды, вывод на "
               "рынок); ключевые договорённости о совместном плане. Не придумывайте встречи: "
               "если разговора не было — так и пишите и ставьте дату.",
               "who was spoken to; never invent meetings — state 'not held, planned by DATE'"), "",
          ("Table 3 — Stakeholders and commitments" if en else
           "Таблица 3 — Стейкхолдеры и обязательства"), "",
          "| Stakeholder department | Whom you have spoken to | Concerns, takeaways, agreements |",
          "|---|---|---|"]
    p += [f"| {d} | <!-- slot: {'role, or not held yet' if en else 'роль или «встреча не проведена»'} --> | <!-- slot --> |"
          for d in GATE_STAKEHOLDERS_RU] + [""]
    # FAQ 4
    p += [f"## {gate_heading(4, lang, company)}", "",
          slot("Риски для клиентов (CX, доверие и безопасность) и для компании; блокирующие — с "
               "планом снижения и ресурсом.",
               "risks for customers (CX, T&S) and the company; blocking ones with a mitigation plan"), "",
          ("Table 4 — Risks and mitigation" if en else "Таблица 4 — Риски и план снижения"), "",
          "| Risks | Blocking/Non blocking* | Mitigation Plan |", "|---|---|---|",
          f"| <!-- slot: {'risk' if en else 'риск'} --> | <!-- slot: Blocking / Non blocking --> | <!-- slot --> |", "",
          BLOCKING_NOTE_EN if en else BLOCKING_NOTE_RU, ""]
    # FAQ 5
    p += [f"## {gate_heading(5, lang, company)}", "",
          slot("Самый простой и быстрый способ проверить problem-solution fit и что считаем "
               "успехом и почему.",
               "the simplest and fastest way to validate problem-solution fit; what success is"), "",
          ("Table 5 — Hypotheses and success criteria" if en else
           "Таблица 5 — Гипотезы и критерии успеха"), "",
          "| Hypothesis | Verification method | Success criteria |", "|---|---|---|",
          ("| <!-- slot: hypothesis --> | <!-- slot: method --> | <!-- slot: threshold --> |" if en else
           "| <!-- slot: гипотеза --> | <!-- slot: метод --> | <!-- slot: порог --> |"), "",
          ("Table 6 — Timeline to Gate 2" if en else "Таблица 6 — Таймлайн до Gate 2"), "",
          "| Period | Key outputs |" if en else "| Период | Ключевые результаты |", "|---|---|",
          "| <!-- slot --> | <!-- slot --> |", "",
          f"**GATE2 date:** {gate2}", ""]
    # FAQ 6
    p += [f"## {gate_heading(6, lang, company)}", "",
          slot("Запросы до Gate 2 (люди, бюджет без НДС, доступы) и ресурсы команды сейчас; что "
               "будет, если запрос не удовлетворят: блокер или делаем текущими силами с "
               "ограничениями (дольше, меньше объём).",
               "requests until Gate 2 and current resources; impact if a request is not satisfied"), ""]
    dec = None if en else ex._decision_block(pdir, lang)
    if dec:
        p += [dec, ""]
    body = "\n".join(p)
    foot = None
    if not en:
        body, foot = ex._footnote_plan(pdir, body, gost=True)
    p = [body, "", f"## {H[8]}", ""]
    if en:
        p += [ex._en_pending("numbered references in order of first mention"), ""]
    else:
        p += [foot or "> Нет процитированных источников: проставьте теги [C###] и пересоберите.", ""]
    # ПРИЛОЖЕНИЕ А — расчёты
    p += [f"## {H[9]} {'Calculations' if en else 'Расчёты'}", ""]
    ue = ex._unit_econ_block(pdir, lang) if not en or i18n.lang_of(pdir) == "en" else None
    if ue:
        p += [ue, ""]
    p += [slot("Трекшн-модель, юнит-экономика и сценарии «базовый / сдержанный / "
               "неблагоприятный»: формула → подстановка → результат; числа совпадают с FAQ 2 и Excel.",
               "traction model, unit economics, scenarios"), ""]
    att = ex.attachments_table(pdir, lang)
    p += [f"## {'APPENDIX B Excel models' if en else 'ПРИЛОЖЕНИЕ Б Excel-модели'}", ""]
    if att:
        p += [("Abbreviations in sheet names: MAU — monthly active users; LTV — lifetime value; CAC — "
               "customer acquisition cost; ARPU — average revenue per user; AOV — average order value." if en else
               "Сокращения в названиях листов: MAU — месячная активная аудитория (monthly active users); "
               "LTV — пожизненная ценность клиента (lifetime value); CAC — стоимость привлечения клиента "
               "(customer acquisition cost); ARPU — средняя выручка на пользователя; AOV — средний чек."), ""]
    p += [att or ("> Not yet: `pfs calc all`." if en else "> Ещё нет: `pfs calc all`."), ""]
    path = pdir / "outputs" / ("SIX_PAGER_EN.md" if en else "SIX_PAGER.md")
    core.atomic_write(path, "\n".join(p) + "\n")
    refresh(path, lang)
    core.log(pdir, "action", f"Собран outputs/{path.name} (6 Pager Gate 1) и пакет данных "
                             "six_pager_pack", tool="pfs export --six-pager")
    return path
