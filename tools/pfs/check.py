"""Контроль качества (quality gate): проверяемость, разделение фактов и гипотез, полнота стратегии."""
from __future__ import annotations

import re
from pathlib import Path

from . import calc as calc_mod, claims as claims_mod, core, gaps, i18n, review, sixpager_lint, sources as src_mod
from .impact import TAG, normalize_tags

# PRO-26: числовой кросс-чек. Число — целое или десятичное (в т.ч. русская запятая: «8,5»);
# годы 1900–2099 — даты, а не показатели: без этого исключения любой заголовок
# «Отчёт за 2025 год» давал бы ложную тревогу с каждым числовым утверждением.
# PRO-50: датами являются также «25.09», «25.09.2025» и «2026-11-08», а «041» — это ID
# (ведущий ноль, как в S041), «v1.267.1» — номер версии: всё это не числа утверждения,
# иначе дата проверки «2026-11-08» ловилась как «серьёзное расхождение (08, 11)» с каждым
# источником, а дата в заголовке «Сводка за 25.09» — как ложное несовпадение показателей.
NUM_TOKEN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:[.,]\d+)?")
YEAR_TOKEN = re.compile(r"^(?:19|20)\d{2}$")
LEADING_ZERO_TOKEN = re.compile(r"^0\d+$")
DATE_TOKEN = re.compile(r"(?<![\d.])(?:3[01]|[12]\d|[1-9])\.(?:1[0-2]|0?[1-9])(?:\.(?:\d{2}|\d{4}))?(?![\d.])")
ISO_DATE_TOKEN = re.compile(r"\d{4}-\d{2}-\d{2}")
VERSION_TOKEN = re.compile(r"(?<![\w.])[vV]?\d+(?:\.\d+){2,}(?![\d.])")


def _sections(text: str) -> list[str]:
    return [l.lstrip("#").strip().lower() for l in text.splitlines() if l.startswith("#")]


def _has_section(text: str, name: str) -> bool:
    return any(name.lower() in h for h in _sections(text))


def _section_body(text: str, name: str) -> str:
    lines, out, on, level = text.splitlines(), [], False, 0
    for l in lines:
        if l.startswith("#"):
            lvl = len(l) - len(l.lstrip("#"))
            if on and lvl <= level:
                break
            if name.lower() in l.lower():
                on, level = True, lvl
                continue
        if on:
            out.append(l)
    return "\n".join(out)


def en_sync_warnings(pdir: Path) -> list[str]:
    """Сверка RU↔EN six-pager (PRO-53; сигнал обновлён в PRO-49): RU six-pager несёт
    сквозные сноски [^N] с источниками S### в определениях, сырые теги C###/S### в нём
    больше не пишутся — реестр тегов живёт в REPORT.md. EN отстал, если в RU появились
    источники, которых в EN нет, или RU уже со сносками [^N], а EN написан в старом
    теговом формате без них. EN нет, сигналы совпали или EN — каркас-черновик
    (EN_DRAFT_MARK, его допишет writer) — предупреждений нет. RU-каркас со слотами
    (воркфлоу PRO-46) сверяется наравне с написанным: расчётные артефакты каркаса
    несут сноски-источники, поэтому набор S### в нём уже осмыслен."""
    if i18n.lang_of(pdir) == "en":  # EN-проект: SIX_PAGER.md сам английский, сверять не с чем
        return []
    ru, en = pdir / "outputs" / "SIX_PAGER.md", pdir / "outputs" / "SIX_PAGER_EN.md"
    if not (ru.exists() and en.exists()):
        return []
    en_text = en.read_text(encoding="utf-8")
    if core.EN_DRAFT_MARK in en_text:
        return []
    ru_text = ru.read_text(encoding="utf-8")
    bits: list[str] = []
    missing = sorted(set(re.findall(r"\bS\d{3,}\b", ru_text))
                     - set(re.findall(r"\bS\d{3,}\b", en_text)))
    if missing:
        bits.append(", ".join(missing))
    if re.search(r"\[\^\d+\](?!:)", ru_text) and not re.search(r"\[\^\d+\](?!:)", en_text):
        bits.append("[^n]")
    if not bits:
        return []
    return [i18n.t(i18n.lang_of(pdir), "warn_en_sync", tags="; ".join(bits))]


# PRO-53: EN-линтер. Кириллица — любой русский символ; русская десятичная запятая —
# цифра, запятая и 1–2 цифры НЕ в составе тысячного разряда: «8,5» — нарушение,
# «42,635» (тысячи) и «1,234.5» (EN-формат) — нет.
_CYRILLIC = re.compile(r"[а-яёА-ЯЁ]")
# «Stabilной», «inicialное»: латинское слово, к которому приросло русское окончание, и наоборот.
# «IT-отдел», «API», «PDFы», «SaaS-сервис» — нормальные слова: латинская часть у стыка строчная и не короче 3 букв
_MIXED = re.compile(r"[A-Za-z]*[a-z]{3}[а-яё]{2,}|[А-Яа-яё]{3,}[a-z]{3,}")
_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
_RU_DECIMAL = re.compile(r"\d,\d{1,2}(?!\d)")


def en_style_warnings(pdir: Path) -> list[str]:
    """PRO-53: линтер EN-вывода — в SIX_PAGER_EN.md нет кириллицы, русских десятичных
    запятых и маркера «[RU source — translate]»: EN-версия пишется по-английски из того
    же пакета данных, а не переводится (правила — knowledge/templates/STYLE_EN.md).
    Файла нет — проверять нечего; [] — чисто."""
    path = pdir / "outputs" / "SIX_PAGER_EN.md"
    if not path.exists():
        return []
    tr = lambda key, **kw: i18n.t(i18n.lang_of(pdir), key, **kw)
    lines = path.read_text(encoding="utf-8").splitlines()
    if any(core.EN_DRAFT_MARK in ln for ln in lines):  # ненаписанный черновик: русское название в нём ожидаемо
        return []
    out: list[str] = []

    def hit(regex: re.Pattern, key: str) -> None:
        found = [i for i, ln in enumerate(lines, 1) if regex.search(ln)]
        if not found:
            return
        shown = ", ".join(map(str, found[:5])) + (", …" if len(found) > 5 else "")
        sample = lines[found[0] - 1].strip()[:90]
        out.append(tr(key, lines=shown, n=len(found), sample=sample))

    hit(_CYRILLIC, "warn_en_cyrillic")
    hit(_RU_DECIMAL, "warn_en_dec_comma")
    hit(re.compile(re.escape(core.RU_SOURCE_MARK)), "warn_en_translate_marker")
    return out


def _numbers(text: str) -> dict[float, str]:
    """Числа текста: {значение: как написано}. Годы, даты (25.09, 2026-11-08),
    ID с ведущим нулём (041) и версии (v1.267.1) исключаются (PRO-26, PRO-50)."""
    clean = ISO_DATE_TOKEN.sub(" ", DATE_TOKEN.sub(" ", VERSION_TOKEN.sub(" ", text or "")))
    out: dict[float, str] = {}
    for m in NUM_TOKEN.finditer(clean):
        raw = m.group(0)
        if YEAR_TOKEN.match(raw) or LEADING_ZERO_TOKEN.match(raw):
            continue
        out.setdefault(calc_mod.parse_number(raw), raw)
    return out


def _fmt(nums: dict[float, str]) -> str:
    return ", ".join(nums[k] for k in sorted(nums))


def _source_body(pdir: Path, sid: str) -> str:
    """Тело источника sources/S###.md без служебной шапки (шапка кончается «---»):
    числа цитат сверяются с текстом источника, а не с заголовком из шапки."""
    text = (pdir / "sources" / f"{sid}.md").read_text(encoding="utf-8")
    head = text.find("\n---\n")
    return text[head:] if head != -1 else text


def numeric_items(pdir: Path, claims: dict[str, dict], srcs: dict[str, dict]) -> list[tuple[str, str]]:
    """PRO-26: числовой кросс-чек реестра — ловит расхождение «заголовок 17 vs утверждение 19»,
    которое иначе доживает до финального аудита. Сообщения — на языке проекта (PRO-57).
    Возвращает пары (категория, сообщение): «title» — мягкое «возможно, разные показатели»
    (число подтверждено телом источника), «serious» — серьёзное расхождение, «quote» —
    выдуманная цитата (PRO-50: последние два в check --strict становятся ошибками).
    1) числа активного утверждения против чисел заголовка источника, на который оно ссылается:
       оба набора непусты и не пересекаются → сообщение с парой C###/S### (пересечение хотя бы
       по одному числу расхождением не считается — утверждение вправе содержать числа сверх заголовка);
    2) числа цитаты (quote) против текста sources/S###.md: числа, которых в тексте нет."""
    tr = lambda key, **kw: i18n.t(i18n.lang_of(pdir), key, **kw)
    out: list[tuple[str, str]] = []
    bodies: dict[str, set[float]] = {}
    title_reported: set[str] = set()  # BUG B-11: один мягкий title-варнинг на источник за прогон
    for c in claims.values():
        if c["status"] != "active":
            continue
        cnums = _numbers(c["text"])
        for sid in c["sources"]:
            s = srcs.get(sid)
            if not s:
                continue
            # синтетические интервью-источники: заголовок несёт метаданные персоны
            # (возраст, город), а не числа утверждения — claim-vs-title не проверяем
            if s.get("origin") == "synthetic":
                continue
            if sid not in bodies and (pdir / "sources" / f"{sid}.md").exists():
                bodies[sid] = set(_numbers(_source_body(pdir, sid)))
            body = bodies.get(sid, set())
            tnums = _numbers(s.get("title") or "")
            if tnums and cnums and not (set(tnums) & set(cnums)):
                if set(cnums) & body:
                    # числа подтверждены текстом источника — заголовок может нести
                    # другую метрику (кейс C004/S002: звёзды vs локали), это не устаревание.
                    # BUG B-11: не спамим одно и то же расхождение по каждому утверждению —
                    # мягкий title-варнинг печатается один раз на источник за прогон
                    if sid not in title_reported:
                        title_reported.add(sid)
                        out.append(("title", tr("warn_num_title_mismatch", cid=c["id"], sid=sid,
                                                tnums=_fmt(tnums), cnums=_fmt(cnums))))
                else:
                    out.append(("serious", tr("warn_num_serious", cid=c["id"], sid=sid,
                                              tnums=_fmt(tnums), cnums=_fmt(cnums))))
            quote = c.get("quote")
            if quote:
                if sid in bodies:
                    missing = {v: raw for v, raw in _numbers(quote).items() if v not in bodies[sid]}
                    if missing:
                        out.append(("quote", tr("warn_quote_numbers", cid=c["id"], sid=sid, nums=_fmt(missing))))
    return out


def numeric_warnings(pdir: Path, claims: dict[str, dict], srcs: dict[str, dict]) -> list[str]:
    """Сообщения числового кросс-чека без категорий (совместимость с прежним API)."""
    return [msg for _kind, msg in numeric_items(pdir, claims, srcs)]


# PRO-51: производные числа (LTV, LTV/CAC, CAC платящего) пересчитываются из calcs.json.
# Зазор между меткой и числом — до 12 символов без цифр и «|» (колонки таблиц, где после
# метки идут operands деления «150 / 1500», не проверяем — там не значение); «≥ 3» сразу
# после метки — критерий, а не производное число. Дробные и тысячные: «7,81», «1 500».
CALCS_NUM = r"\d[\d\u00a0\u202f ]*(?:[.,]\d+)?"
CALCS_METRICS = (
    ("LTV/CAC", re.compile(rf"LTV\s*/\s*CAC[^0-9|\n]{{0,12}}")),
    ("LTV", re.compile(rf"\bLTV\b(?!\s*/)[^0-9|\n]{{0,12}}")),
    ("CAC платящего", re.compile(rf"(?<!LTV/)CAC\s+платящ\w*[^0-9|\n]{{0,12}}")),
)
CALCS_DOCS = ("03_options.md", "04_product_strategy.md", "06_validation_plan.md",
              "SIX_PAGER.md", "SIX_PAGER_EN.md")
# BUG B-07: маркеры «другого сценария» в строке — её число не сверяется с calcs.json
_SCENARIO_LINE = re.compile(
    r"статус-кво|сценар\w*|при конверсии|альтернатив\w*|вариант[аы]? [A-ZА-Я]\b|"
    r"status quo|scenario|alternative", re.I)


def _unit_scale(tail: str) -> float:
    """Множитель единицы сразу после числа: «24 тыс. руб.» = 24 000, «1,2 млн» = 1 200 000."""
    low = tail.lower()
    if re.match(r"(тыс|k\b|thousand)", low):
        return 1_000.0
    if re.match(r"(млн|mln|m\b|million)", low):
        return 1_000_000.0
    return 1.0


_DATA_FILE = re.compile(r"[\w./-]+\.(?:csv|tsv)\b")


def unregistered_data(pdir: Path, srcs: dict[str, dict], block: dict, tr) -> list[str]:
    """Документ ссылается на таблицу из папки проекта, которой нет в реестре (или её составил агент): модель без
    доступа к данным сочиняла orders.csv и приводила долю из него как измеренную (живой прогон 31.12.2026)."""
    known = {Path(str(s.get("external_path") or s.get("path") or "")).name: s for s in srcs.values()}
    known.update({str(s.get("title")): s for s in srcs.values()})
    out, seen = [], set()
    for name in [*block.get("documents", {}), "SIX_PAGER.md"]:
        doc = pdir / "outputs" / name
        if not doc.exists():
            continue
        for i, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"(?i)синтетич|synthetic|учебн|illustrat|иллюстра", line):  # честно названо примером
                continue
            for m in _DATA_FILE.finditer(line):
                f = Path(m.group(0)).name
                if (name, f) in seen or not any(p.name == f for p in pdir.rglob(f)):
                    continue
                s = known.get(f) or known.get(Path(f).stem)
                if s is None or s.get("origin") in ("agent", "synthetic"):
                    seen.add((name, f))
                    out.append(tr("err_data_unregistered", name=name, i=i, file=f))
    return out


def calcs_mismatch_errors(pdir: Path) -> list[str]:
    """PRO-51: каждое производное число в 03/04/06 и six-pager должно сходиться с пересчётом
    из calcs.json (единая математика unit_metrics); расхождение — ошибка, а не предупреждение:
    «LTV/CAC 7,81» при взвешенном ARPU и CAC платящего доживало до комитета. calcs.json нет —
    проверять нечего; совпадение с точностью округления (2 знака / 0,5%) тревогой не считается."""
    if not (pdir / "calcs.json").exists():
        return []
    ue = core.read_json(pdir / "calcs.json", {}).get("unit_econ") or {}
    ue = {k: v for k, v in ue.items() if not k.startswith("_") and v is not None}
    if not ue:
        return []
    m = calc_mod.unit_metrics(ue)
    expected = {"LTV/CAC": m["ltv_cac"], "LTV": m["ltv"], "CAC платящего": m["cac_paying"]}
    lang = i18n.lang_of(pdir)
    tr = lambda key, **kw: i18n.t(lang, key, **kw)
    fmt = (lambda v: f"{v:,.2f}") if lang == "en" else (lambda v: f"{v:.2f}".replace(".", ","))
    out: list[str] = []
    for name in CALCS_DOCS:
        path = pdir / "outputs" / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if name == "SIX_PAGER_EN.md" and core.EN_DRAFT_MARK in text:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            for metric, rx in CALCS_METRICS:
                want = expected.get(metric)
                if want is None:
                    continue
                for mo in rx.finditer(line):
                    before = line[max(0, mo.end() - 2):mo.end()]
                    if any(ch in before for ch in ("≥", "≤", ">", "<", "[", "]")):
                        continue  # «LTV/CAC ≥ 3», «≤ 59» — критерий/порог, не значение
                    nm = re.match(CALCS_NUM, line[mo.end():])
                    if not nm:
                        continue
                    tail = line[mo.end() + nm.end():].lstrip()
                    if tail.startswith("/") or tail.startswith(")"):
                        continue  # operand формулы («= 60 / 0,055») или нумерация («; 2) Продукт»)
                    num_txt = nm.group(0)
                    # «LTV/CAC 1,8 → 2,4»: переход «было → стало» — calcs.json описывает целевое
                    # состояние, сверяем число после стрелки, а не исходное
                    arrow = re.match(r"(?:→|->|⇒)\s*(" + CALCS_NUM + ")", tail)
                    if arrow:
                        num_txt = arrow.group(1)
                        tail = tail[arrow.end():].lstrip()
                    got = calc_mod.parse_number(num_txt) * _unit_scale(tail)
                    if abs(got - want) > max(0.011, abs(want) * 0.005):
                        # BUG B-07: строка описывает другой сценарий (статус-кво, альтернативная
                        # конверсия) — её числа не обязаны сходиться с calcs.json одного расчёта
                        if _SCENARIO_LINE.search(line):
                            continue
                        out.append(tr("err_calcs_mismatch", name=name, i=i, metric=metric,
                                      num=num_txt.strip(), expected=fmt(want)))
                        break  # одна ошибка на метрику в строке
    return out


def run(pdir: Path, strict: bool = False, sixpager: bool = False) -> dict:
    """PRO-50: strict — «серьёзное расхождение» чисел утверждения с источником и
    выдуманные цитаты (числа цитаты отсутствуют в тексте источника) считаются
    ошибками, а не предупреждениями; CLI (`pfs check --strict`) завершается с
    кодом 1, если есть хоть одна ошибка. PRO-47: sixpager — плюс линтер содержания
    six-pager (документ комитета: структура, объём, остатки шаблона, таблицы, ID,
    арифметика, сноски, язык)."""
    cfg_all = core.read_json(core.CONFIG / "quality_gate.json", {})
    # PRO-57: язык проекта выбирает блок проверок; EN-заголовки — quality_gate.json → "en".
    lang = i18n.lang_of(pdir)
    block = cfg_all.get(lang) if isinstance(cfg_all.get(lang), dict) and "documents" in cfg_all.get(lang, {}) \
        else cfg_all.get("ru", cfg_all)
    tr = lambda key, **kw: i18n.t(lang, key, **kw)
    kind_label = lambda kind: tr(f"kind_{kind}") if f"kind_{kind}" in i18n.STR.get(lang, {}) else kind
    errors: list[str] = []
    warnings: list[str] = []
    # BUG B-10: «?» в брифе после шага intake — ответы руководителя не дошли до документа
    brief = pdir / "outputs" / "00_brief.md"
    st = core.read_json(pdir / "state.json", {})
    step_order = ["intake", "sources", "research", "discovery", "situation", "options",
                  "choice", "strategy", "validation", "review", "decision", "finish"]
    cur = st.get("step") or st.get("stage") or ""
    if brief.exists() and cur in step_order and step_order.index(cur) > step_order.index("intake"):
        open_rows = [ln.split("|")[1].strip() for ln in brief.read_text(encoding="utf-8").splitlines()
                     if re.match(r"^\|[^|]+\|\s*\?\s*\|$", ln)]
        if open_rows:
            warnings.append(tr("warn_brief_open", rows=", ".join(open_rows[:4]) + ("…" if len(open_rows) > 4 else "")))

    passed: list[str] = []
    claims = {c["id"]: c for c in claims_mod.load(pdir)}
    srcs = {s["id"]: s for s in src_mod.load(pdir)}
    decisions = {d["id"] for d in core.read_jsonl(pdir / "decisions.jsonl")}
    num_re = re.compile(block.get("number_regex", r"\d+%"), re.IGNORECASE)
    exempt = block.get("exempt_line_markers", [])
    # не факты, а метки и пороги: годы («2027 года»), возрасты («7–14 лет»), пороги решений
    # («≥ 13%», «ниже 20%»), кварталы — вырезаются до поиска «числа без тега» (меньше шума в 03/06)
    ignore_re = re.compile(block["number_ignore_regex"], re.IGNORECASE) if block.get("number_ignore_regex") else None

    # 1. Реестр утверждений
    for c in claims.values():
        if c["status"] != "active":
            continue
        if c["kind"] == "fact" and not c["sources"]:
            errors.append(tr("err_fact_no_source", cid=c["id"]))
        if c["kind"] == "fact" and c["sources"] and all(srcs.get(s, {}).get("origin") == "synthetic" for s in c["sources"]):
            errors.append(tr("err_fact_synthetic", cid=c["id"]))
        if c["kind"] == "fact" and c.get("grade") == "D":
            errors.append(tr("err_fact_grade_d", cid=c["id"]))
        stale = [d for d in c["derived_from"] if claims.get(d, {}).get("status") != "active"]
        if stale:
            warnings.append(tr("warn_stale_grounds", cid=c["id"], stale=", ".join(stale)))
        # допущение по определению без источника — достаточно пояснения, откуда оно (бриф, условная база)
        if c["kind"] in ("hypothesis", "forecast", "assumption") and not (c["sources"] or c["derived_from"]) \
                and not (c["kind"] == "assumption" and (c.get("note") or "").strip()):
            warnings.append(tr("warn_no_grounds", cid=c["id"], kind=kind_label(c["kind"])))
        # PRO-59: вывод опирается только на выписки (origin=excerpt) — сила ограничена C,
        # текст мог быть искажён при ручном переносе, нужен refresh первоисточника.
        # Опора считается транзитивно: вывод, построенный только на фактах-выписках
        # (derived_from), предупреждается так же (ревью round 2).
        basis = claims_mod.basis_sources(claims, c["sources"], c["derived_from"])
        if basis and all(srcs.get(s, {}).get("origin") == "excerpt" for s in basis):
            warnings.append(tr("warn_excerpt_only", cid=c["id"], sources=", ".join(basis)))
    # пометки хранятся с момента регистрации — сверяем с текстом: эвристики уточняются, текст обновляется
    def body(sid: str) -> str | None:
        f = pdir / "sources" / f"{sid}.md"
        return _source_body(pdir, sid) if f.exists() else None

    flagged = [s["id"] for s in srcs.values() if s.get("injection_flags")
               and (body(s["id"]) is None or src_mod.scan_injection(body(s["id"])))]
    if flagged:
        warnings.append(tr("warn_injection", ids=", ".join(flagged)))
    # PRO-83: «битые» источники — тело страницы 404/403 (пометка broken_404 при fetch/add)
    # или записи с заголовком страницы ошибки (легаси-регистрации до детекта)
    broken = [s["id"] for s in srcs.values() if s.get("broken_404") or src_mod.is_404_title(s.get("title"))]
    if broken:
        warnings.append(tr("warn_source_404", ids=", ".join(broken)))
    weak = [s["id"] for s in srcs.values() if s.get("weak_content")
            and (body(s["id"]) is None or src_mod.weak_content(body(s["id"])))]
    if weak:  # BUG B-01: навигационная оболочка / мало содержательного текста
        warnings.append(tr("warn_weak_content", ids=", ".join(weak)))

    conc = src_mod.concentration(pdir)
    if conc:
        warnings.append(tr("warn_source_concentration", host=conc[0], n=conc[1], total=conc[2]))

    # 2. Документы
    normalize_tags(pdir)
    errors.extend(unregistered_data(pdir, srcs, block, tr))
    for name, rules in block.get("documents", {}).items():
        path = pdir / "outputs" / name
        if not path.exists():
            warnings.append(tr("warn_doc_missing", name=name))
            continue
        text = path.read_text(encoding="utf-8")
        for sec in rules.get("required_sections", []):
            if not _has_section(text, sec):
                errors.append(tr("err_no_section", name=name, sec=sec))
        # детализация стратегии: разделы, без которых стратегия неполна для комитета, но
        # которые старые проекты могли не вести, — предупреждение, а не ошибка
        for sec in rules.get("recommended_sections", []):
            if not _has_section(text, sec):
                warnings.append(tr("warn_no_section", name=name, sec=sec))
        for i, line in enumerate(text.splitlines(), 1):
            for m in TAG.finditer(line):
                tid = m.group(1)
                if tid.startswith("C"):
                    if tid not in claims:
                        errors.append(tr("err_unknown_claim", name=name, i=i, tid=tid))
                    elif claims[tid]["status"] != "active":
                        by = f" ({tr('err_claim_superseded_by', by=claims[tid]['superseded_by'])})" \
                            if claims[tid].get("superseded_by") else ""
                        errors.append(tr("err_claim_status", name=name, i=i, tid=tid,
                                         status=claims[tid]["status"]) + by)
                elif tid.startswith("S") and tid not in srcs:
                    errors.append(tr("err_unknown_source", name=name, i=i, tid=tid))
                elif tid.startswith("D") and tid not in decisions:
                    errors.append(tr("err_unknown_decision", name=name, i=i, tid=tid))
            probe = ignore_re.sub(" ", line) if ignore_re else line
            if rules.get("numbers_need_tags") and not line.startswith("#") and num_re.search(probe) \
                    and not TAG.search(line) and not any(mk in line for mk in exempt):
                warnings.append(tr("warn_number_no_tag", name=name, i=i, line=line.strip().replace("**", "")[:90]))
        if "min_options" in rules:
            heads = [l for l in text.splitlines() if re.match(rules["option_heading_regex"], l)]
            if len(heads) < rules["min_options"]:
                errors.append(tr("err_too_few_options", name=name, n=len(heads), m=rules["min_options"]))
            low = text.lower()
            if not any(k in low for k in rules.get("status_quo_keywords", [])):
                errors.append(tr("err_no_status_quo", name=name))
            if not any(k in low for k in rules.get("exit_keywords", [])):
                warnings.append(tr("warn_no_exit_option", name=name))
            chunks = re.split(rules["option_heading_regex"], text, flags=re.MULTILINE)[1:]
            for idx, chunk in enumerate(chunks, 1):
                for sec in rules.get("per_option_sections", []):
                    if sec.lower() not in chunk.lower():
                        errors.append(tr("err_option_section", name=name, idx=idx, sec=sec))
        if rules.get("promise_table_section"):
            body = _section_body(text, rules["promise_table_section"])
            rows = [l for l in body.splitlines() if l.startswith("|") and not l.startswith("|---")][1:]
            if not rows:
                errors.append(tr("err_promise_table_empty", name=name))
            for r in rows:
                if not TAG.search(r):
                    errors.append(tr("err_promise_no_tag", name=name, row=r[:80]))
        if not errors or all(not e.startswith(name) for e in errors):
            passed.append(name)

    # 3. Гэп-трекинг: пробел закрыт в 02, но строка 01 всё ещё «открыт»
    used = {s for c in claims.values() if c["status"] == "active" and c["kind"] == "fact" for s in c["sources"]}
    old = [f"{s['id']} — {y}" for s in src_mod.load(pdir) if s["id"] in used for y in [src_mod.outdated(s)] if y]
    if old:  # цена 2018 года в тексте выглядела сегодняшней
        warnings.append(tr("warn_old_sources", items=", ".join(old)))
    for c in claims.values():  # название, которого нет в источнике: «Т-Мобайл» → T-Mobile
        names = claims_mod.unknown_names(pdir, c) if c["status"] == "active" else []
        if names:
            warnings.append(tr("warn_unknown_name", cid=c["id"], names=", ".join(names), sids=", ".join(c["sources"])))
    for w in gaps.sync_warnings(pdir):
        warnings.append(w)
    # 4. Сверка RU↔EN six-pager: источники сносок S### и маркеры [^N]; дописанный
    #    EN six-pager отстал от RU после правок документов (PRO-53/PRO-49)
    warnings.extend(en_sync_warnings(pdir))
    # 4a. PRO-53: линтер EN-вывода — кириллица, русские десятичные запятые, маркер перевода
    warnings.extend(en_style_warnings(pdir))
    # 5. PRO-27: реестр изменился после lock вердикта review — вердикт устарел
    warnings.extend(review.stale_warnings(pdir))
    # 6. PRO-26: числовой кросс-чек — числа активных утверждений против заголовков источников,
    #    числа цитат против текста источников (sources/S###.md); PRO-50: в strict
    #    «серьёзное расхождение» и выдуманная цитата — ошибки, не предупреждения
    for kind, msg in numeric_items(pdir, claims, srcs):
        (errors if strict and kind in ("serious", "quote") else warnings).append(msg)
    # 6. Иероглифы посреди русского или английского текста — сбой языковой модели («из二十 блюд»)
    for name in [*block.get("documents", {}), "SIX_PAGER.md", "SIX_PAGER_EN.md"]:
        doc = pdir / "outputs" / name
        hits = [(i, ln.strip()) for i, ln in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1)
                if _CJK.search(ln)] if doc.exists() else []
        if hits:
            m = _CJK.search(hits[0][1])
            errors.append(tr("err_foreign_script", doc=name, lines=", ".join(str(i) for i, _ in hits[:5]),
                             sample=hits[0][1][max(0, m.start() - 25):m.end() + 25]))
        mixed = [(i, m.group(0)) for i, ln in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1)
                 for m in [_MIXED.search(re.sub(r"`[^`]*`|\]\([^)]*\)|https?://\S+", " ", ln))] if m] if doc.exists() else []
        if mixed:
            errors.append(tr("err_mixed_script", doc=name, lines=", ".join(str(i) for i, _ in mixed[:5]),
                             sample=", ".join(dict.fromkeys(w for _, w in mixed[:5]))))
    # 6a. PRO-51: производные числа (LTV, LTV/CAC, CAC платящего) пересчитываются из calcs.json;
    #     расхождение числа в тексте с пересчётом — ошибка
    try:
        calc_mod.validate(core.read_json(pdir / "calcs.json", {}) or {})
        errors.extend(calcs_mismatch_errors(pdir))
    except core.PfsError as exc:
        errors.append(str(exc))
    # 7. PRO-52: языковой линтер документа комитета — запрещённые англицизмы, жаргон
    #    и аббревиатуры без расшифровки (quality_gate.json → banned_terms)
    warnings.extend(language_warnings(pdir, block, tr))
    # 8. PRO-47: содержание six-pager — документ комитета, а не только теги
    sp_checked = False
    if sixpager:
        sp = sixpager_lint.run(pdir)
        sp_checked = bool(sp.get("checked"))
        errors.extend(sp.get("errors") or [])
        warnings.extend(sp.get("warnings") or [])
    score = max(0, 100 - 10 * len(errors) - 2 * len(warnings))
    return {"errors": errors, "warnings": warnings, "passed": passed, "score": score,
            "sixpager_checked": sp_checked}


def language_warnings(pdir: Path, block: dict, tr) -> list[str]:
    """PRO-52: языковой линтер документа комитета — запрещённые англицизмы, жаргон
    и аббревиатуры без расшифровки. Список — quality_gate.json → banned_terms:
    «replace» — всегда заменяем (термин → как писать по-русски), «decode» — допустимо
    только с расшифровкой при первом упоминании: «SERP (страница результатов поиска)»
    или «SERP — страница результатов поиска». Сканируется outputs/SIX_PAGER.md
    (то, что читает комитет); инлайн-код и формулы не язык документа."""
    banned = block.get("banned_terms") if isinstance(block.get("banned_terms"), dict) else None
    page = pdir / "outputs" / "SIX_PAGER.md"
    if not banned or not page.exists():
        return []
    text = re.sub(r"`[^`]*`", " ", page.read_text(encoding="utf-8"))
    out: list[str] = []
    from . import memo  # локально: memo → check (светофор)
    allow: set[str] = set()
    if memo.detect(text) == "gate":  # «Гейт и дата ревью» — термин формы 6 Pager
        sp = (core.read_json(core.CONFIG / "quality_gate.json", {}) or {}).get("sixpager") or {}
        allow = {t.casefold() for t in ((sp.get("sections_gate") or {}).get("ru") or {})
                 .get("banned_terms_allow", [])}
    for term, instead in (banned.get("replace") or {}).items():
        if term.casefold() in allow:
            continue
        if re.search(rf"(?<![\w-]){re.escape(term)}\w*", text, re.IGNORECASE):
            out.append(tr("warn_banned_term", name=page.name, term=term, instead=instead))
    for abbr, hint in (banned.get("decode") or {}).items():
        if not re.search(rf"(?<![A-Za-z]){re.escape(abbr)}(?![A-Za-z])", text):
            continue
        if not re.search(rf"{re.escape(abbr)}\s*(?:\(|—|–)\s*\S", text):
            out.append(tr("warn_abbrev_undecoded", name=page.name, term=abbr, hint=hint))
    return out


def report_text(res: dict, lang: str = "ru") -> str:
    tr = lambda key, **kw: i18n.t(lang, key, **kw)
    out = [tr("check_header", score=res["score"], errors=len(res["errors"]),
              warnings=len(res["warnings"]))]
    if res["passed"]:
        out.append(tr("check_passed", names=", ".join(res["passed"])))
    out += [f"✖ {e}" for e in res["errors"]]
    out += [f"⚠ {w}" for w in res["warnings"][:40]]
    if len(res["warnings"]) > 40:
        out.append(tr("check_more_warnings", n=len(res["warnings"]) - 40))
    return "\n".join(out)
