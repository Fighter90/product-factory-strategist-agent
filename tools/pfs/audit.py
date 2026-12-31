"""pfs audit — построчная оценка готового пакета по 120 критериям (12 групп по 10).

Группы A–K проверяются кодом по документам, реестрам и расчётам. Группа L — экспертная:
оценка и обоснование берутся из outputs/audit_expert.json, без записи критерий не засчитан.
Статусы: pass — выполнен, fail — нет, limit — упирается в данные или людей, которых
у агента нет (внутренние цифры, согласования). limit не считается выполненным.
Результат: outputs/08_audit.md и outputs/08_audit.json; в REPORT не входит.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from . import check, core, i18n, sixpager_lint, sources as src_mod

DOCS = ("00_brief", "01_research_plan", "02_situation", "03_options", "04_product_strategy",
        "05_comms_strategy", "06_validation_plan", "07_quality_review", "SIX_PAGER")
TAG = re.compile(r"\[C(\d{3,4})\]")
DATE = re.compile(r"20\d\d-\d\d-\d\d|\b\d{1,2}\s+(?:январ|феврал|март|апрел|ма[йя]|июн|июл|август|сентябр|октябр|ноябр|декабр"
                  r"|January|February|March|April|May|June|July|August|September|October|November|December)", re.I)
STATUSES = ("pass", "fail", "limit")

GROUPS = {
    "A": ("Задача и план исследования", "Task and research plan"),
    "B": ("Источники", "Sources"),
    "C": ("Утверждения", "Claims"),
    "D": ("Картина ситуации", "Situation"),
    "E": ("Варианты", "Options"),
    "F": ("Продуктовая стратегия", "Product strategy"),
    "G": ("Коммуникации", "Communications"),
    "H": ("План проверки", "Validation plan"),
    "I": ("Экономика", "Economics"),
    "J": ("Документ для комитета", "Committee document"),
    "K": ("Решение и обязательства", "Decision and commitments"),
    "L": ("Экспертная оценка", "Expert judgement"),
}


class Ctx:
    """Прочитанный один раз пакет проекта и помощники разбора Markdown."""

    def __init__(self, pdir: Path):
        self.pdir, self.out = pdir, pdir / "outputs"
        self.lang = i18n.lang_of(pdir)
        self.doc = {n: self._read(n) for n in DOCS}
        self.claims = {c["id"]: c for c in core.read_jsonl(pdir / "claims.jsonl")}
        self.active = [c for c in self.claims.values() if c.get("status", "active") == "active"]
        self.sources = core.read_jsonl(pdir / "sources.jsonl")
        decs = core.read_jsonl(pdir / "decisions.jsonl")
        live = [d for d in decs if d.get("status") not in ("superseded", "rejected", "cancelled")]
        self.dec = live[-1] if live else {}
        self.calcs = core.read_json(pdir / "calcs.json", {})
        self.expert = core.read_json(self.out / "audit_expert.json", {})
        self._check = self._lint = None

    def _read(self, name: str) -> str:
        p = self.out / f"{name}.md"
        return re.sub(r"<!--.*?-->", "", p.read_text(encoding="utf-8"), flags=re.S) if p.is_file() else ""

    @property
    def check(self) -> dict:
        if self._check is None:
            self._check = check.run(self.pdir, strict=True, sixpager=True)
        return self._check

    @property
    def lint(self) -> dict:
        if self._lint is None:
            self._lint = sixpager_lint.run(self.pdir)
        return self._lint

    def kind(self, *kinds: str) -> list[dict]:
        return [c for c in self.active if c.get("kind") in kinds]

    def sec(self, doc: str, *names: str) -> str:
        """Тело первого раздела, в заголовке которого есть одно из имён."""
        for n in names:
            body = check._section_body(self.doc[doc], n)
            if body.strip():
                return body
        return ""

    def field(self, *names: str) -> str:
        """Значение строки таблицы 00 по названию поля."""
        table = [[c.strip() for c in line.strip().strip("|").split("|")]
                 for line in self.doc["00_brief"].splitlines() if line.startswith("|")]
        for n in names:
            for cells in table:
                if len(cells) >= 2 and n.lower() in cells[0].lower():
                    return cells[1]
        return ""

    def options(self) -> list[tuple[str, str]]:
        parts = re.split(r"^## (?=(?:Вариант|Option)\s+[A-ZА-Я])", self.doc["03_options"], flags=re.M)[1:]
        out = []
        for p in parts:
            head, _, body = p.partition("\n")
            out.append((head, re.split(r"^## ", body, flags=re.M)[0]))
        return out

    def hypotheses(self) -> list[str]:
        parts = re.split(r"^## (?=(?:Гипотеза|Hypothesis)\s+\d)", self.doc["06_validation_plan"], flags=re.M)[1:]
        return [re.split(r"^## ", p, flags=re.M)[0] for p in parts]


def rows(body: str) -> list[list[str]]:
    """Строки данных первой таблицы раздела (без шапки)."""
    out, seen = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?|—", c) for c in cells):
                seen = True
            elif seen:
                out.append(cells)
        elif out:
            break
    return out


def bullets(body: str) -> int:
    return len(re.findall(r"^\s*(?:[-*]|\d+\.)\s+\S", body, re.M))


def _all(items, test) -> tuple[bool, str]:
    items = list(items)
    bad = [i for i, x in enumerate(items, 1) if not test(x)]
    return bool(items) and not bad, f"{len(items) - len(bad)}/{len(items)}"


def _has(text: str, rx: str) -> bool:
    return re.search(rx, text, re.I) is not None


def _n(n: int, need: int) -> tuple[bool, str]:
    return n >= need, f"{n} (≥ {need})"


def _ids(items) -> str:
    items = sorted(items)
    return ", ".join(items[:8]) + (" …" if len(items) > 8 else "") if items else "0"


def _norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", (s or "").lower())


def _quote_ok(c: Ctx, cl: dict) -> bool:
    """Цитата есть в сохранённом тексте источника (с точностью до знаков и разметки)."""
    q = cl.get("quote")
    if not q:
        return False
    texts = _norm(" ".join(check._source_body(c.pdir, s) for s in cl.get("sources") or []))
    parts = [_norm(p) for p in re.split(r"…|\.\.\.|\|", q)]
    return all(p in texts for p in parts if len(p) > 3)


def _origin(cl: dict) -> str:
    """Пояснение о происхождении без служебной пометки «замещает C###: …»."""
    return re.sub(r"\(?замещает C\d+:.*$", "", cl.get("note") or "").strip()


def _date(s) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def _workday(c: Ctx, s) -> bool:
    d = _date(s)
    return bool(d) and sixpager_lint.non_working_day(d, c.lang) is None


def _weights(c: Ctx) -> tuple[bool, str]:
    """Веса сравнения дают 100%, а взвешенные суммы пересчитываются."""
    data = rows(c.sec("03_options", "Сравнение", "Comparison"))
    ws, scores, total = [], [], None
    for r in data:
        nums = [re.match(r"\**\s*(\d+(?:[.,]\d+)?)", x) for x in r[2:]]
        vals = [float(m.group(1).replace(",", ".")) for m in nums if m]
        w = re.search(r"(\d+(?:[.,]\d+)?)\s*%", r[1]) if len(r) > 1 else None
        if w:
            ws.append(float(w.group(1).replace(",", ".")) / 100)
            scores.append(vals)
        elif re.search(r"сумм|итог|score|total", r[0], re.I) and vals:
            total = vals
    if not ws or total is None:
        return False, "—"
    calc_t = [round(sum(w * s[i] for w, s in zip(ws, scores) if i < len(s)), 2) for i in range(len(total))]
    ok = abs(sum(ws) - 1) < 0.005 and all(abs(a - b) <= 0.051 for a, b in zip(calc_t, total))
    return ok, f"Σ = {sum(ws):.0%}; {calc_t}"


def _forecast(c: Ctx, need_cost: bool = False) -> tuple[bool, str]:
    """Таблица прогноза по годам в six-pager; need_cost — есть строка затрат."""
    for m in re.finditer(r"^\|[^\n]*20\d\d[^\n]*\|\n(?:\|[^\n]*\n)+", c.doc["SIX_PAGER"], re.M):
        t = m.group(0)
        if len(set(re.findall(r"20\d\d", t.splitlines()[0]))) >= 3:
            if not need_cost:
                return True, "3"
            line = next((l for l in t.splitlines()[2:] if _has(l.split("|")[1], r"затрат|cost|расход")), "")
            return bool(re.search(r"\d", line)), line[:80] or "—"
    return False, "—"


def _fresh(c: Ctx, *ext: str) -> tuple[bool, str]:
    md = c.out / "SIX_PAGER.md"
    ps = [c.out / f"SIX_PAGER.{e}" for e in ext]
    ok = md.exists() and all(p.exists() and p.stat().st_size > 5000 for p in ps)
    return ok, ", ".join(f"{p.name}: {p.stat().st_size // 1024 if p.exists() else 0} KB" for p in ps)


def _footnotes(c: Ctx) -> tuple[bool, str]:
    t = c.doc["SIX_PAGER"]
    defs = set(re.findall(r"^\[\^(\d+)\]:", t, re.M))
    used = set(re.findall(r"\[\^(\d+)\](?!:)", t))
    return bool(defs) and defs == used, f"{len(used)}/{len(defs)}"


def _tags(c: Ctx) -> set[str]:
    return {f"C{m}" for n in DOCS if n != "07_quality_review" for m in TAG.findall(c.doc[n])}


def _sum_words(c: Ctx) -> int:
    return len(re.findall(r"\S+", re.split(r"\n\s*\|", re.sub(r"\[\^?\w+\]", "", c.sec("SIX_PAGER", "Executive Summary")))[0]))


def _spread(c: Ctx) -> set[str]:
    return {re.sub(r"^https?://(?:www\.)?|/.*$", "", s.get("url") or "") for s in c.sources if s.get("url")}


# (id, RU, EN, проверка(ctx) → bool | (bool, основание))
AUTO = [
    ("A1", "Запрос заказчика приведён дословно", "The request is quoted verbatim", lambda c: len(c.field("дословн", "запрос", "verbatim")) > 40),
    ("A2", "Есть уточнённый вопрос", "There is a refined question", lambda c: "?" in c.field("уточн", "refined")),
    ("A3", "Названо решение, ради которого идёт работа", "The decision this work serves is named", lambda c: len(c.field("решени", "decision")) > 30),
    ("A4", "Цель и критерий успеха записаны", "Goal and success criterion are written down", lambda c: len(c.field("цель", "goal")) > 30),
    ("A5", "Указан получатель и формат", "Recipient and format are stated", lambda c: len(c.field("получател", "адресат", "recipient")) > 10),
    ("A6", "Ограничения перечислены", "Constraints are listed", lambda c: len(c.field("ограничен", "constraint")) > 20),
    ("A7", "Сказано, какие данные есть и каких нет", "Available and missing data are stated", lambda c: len(c.field("данные", "available data")) > 20),
    ("A8", "Указано, что вне рамок", "Out-of-scope items are listed", lambda c: len(c.field("вне ", "за рамк", "не вход", "out of scope")) > 10),
    ("A9", "Срок задан датой", "The deadline is a date", lambda c: bool(DATE.search(c.field("дедлайн", "deadline", "срок")))),
    ("A10", "Не меньше четырёх вопросов, которые могут изменить решение", "At least four questions that could change the decision", lambda c: _n(len(rows(c.sec("01_research_plan", "Вопросы, которые", "Questions that could"))), 4)),
    ("B1", "Не меньше 10 источников", "At least 10 sources", lambda c: _n(len(c.sources), 10)),
    ("B2", "У каждого источника есть адрес или файл", "Every source has a URL or a file", lambda c: _all(c.sources, lambda s: s.get("url") or s.get("path"))),
    ("B3", "У каждого источника есть дата обращения", "Every source has an access date", lambda c: _all(c.sources, lambda s: s.get("retrieved"))),
    ("B4", "Текст каждого источника сохранён", "The text of every source is stored", lambda c: _all(c.sources, lambda s: len(check._source_body(c.pdir, s["id"])) > 200)),
    ("B5", "Источники из пяти и более разных сайтов", "Sources come from five or more sites", lambda c: _n(len(_spread(c)), 5)),
    ("B6", "Больше половины источников используются в действующих утверждениях", "Most sources back active claims", lambda c: (lambda u: (len(u) * 2 > len(c.sources), f"{len(u)}/{len(c.sources)}"))({s for x in c.active for s in x.get("sources") or []})),
    ("B7", "Есть источники высшей силы (A или B)", "There are top-grade sources (A or B)", lambda c: _n(sum(x.get("grade") in ("A", "B") for x in c.kind("fact")), 3)),
    ("B8", "У каждого факта есть цитата", "Every fact has a quote", lambda c: _all(c.kind("fact"), lambda x: x.get("quote"))),
    ("B9", "Цитаты находятся в сохранённых текстах", "Quotes are found in the stored texts", lambda c: (lambda bad: (not bad, _ids(bad) if bad else f"{len(c.kind('fact'))}/{len(c.kind('fact'))}"))([x["id"] for x in c.kind("fact") if not _quote_ok(c, x)])),
    ("B10", "Команд внутри текстов источников не найдено", "No instructions hidden in source texts", lambda c: _all(c.sources, lambda s: not src_mod.scan_injection(check._source_body(c.pdir, s["id"]).split("\n", 6)[-1]))),
    ("C1", "Не меньше 25 действующих утверждений", "At least 25 active claims", lambda c: _n(len(c.active), 25)),
    ("C2", "Факты опираются на источники", "Facts rest on sources", lambda c: _all(c.kind("fact"), lambda x: x.get("sources"))),
    ("C3", "Выводы и прогнозы опираются на другие утверждения", "Inferences and forecasts rest on other claims", lambda c: _all(c.kind("inference", "forecast"), lambda x: x.get("derived_from"))),
    ("C4", "У допущений и гипотез указано происхождение", "Assumptions and hypotheses state their origin", lambda c: _all(c.kind("assumption", "hypothesis"), lambda x: x.get("derived_from") or x.get("sources") or _origin(x))),
    ("C5", "Слабые источники (D) не выданы за факты", "Weak sources (D) are not presented as facts", lambda c: _all(c.kind("fact"), lambda x: x.get("grade") != "D")),
    ("C6", "Факты, выводы, гипотезы, прогнозы и допущения разделены", "Facts, inferences, hypotheses, forecasts and assumptions are kept apart", lambda c: _n(len({x["kind"] for x in c.active}), 5)),
    ("C7", "Все теги в документах есть в реестре", "All tags in the documents exist in the registry", lambda c: (lambda bad: (not bad, _ids(bad)))(_tags(c) - set(c.claims))),
    ("C8", "Документы не ссылаются на заменённые утверждения", "Documents do not cite superseded claims", lambda c: (lambda bad: (not bad, _ids(bad)))(_tags(c) - {x["id"] for x in c.active} & set(c.claims))),
    ("C9", "Действующие утверждения не стоят на заменённых", "Active claims do not rest on superseded ones", lambda c: (lambda bad: (not bad, _ids(bad)))({x["id"] for x in c.active for d in x.get("derived_from") or [] if c.claims.get(d, {}).get("status", "active") != "active"})),
    ("C10", "Проверка pfs check без ошибок", "pfs check reports no errors", lambda c: (not c.check["errors"], f"{len(c.check['errors'])}")),
    ("D1", "Короткий ответ дан в начале", "A quick answer comes first", lambda c: len(c.sec("02_situation", "Короткий ответ", "Quick answer")) > 200),
    ("D2", "Не меньше трёх трендов рынка с выводом для продукта", "At least three market trends with implications", lambda c: _n(len(re.findall(r"→", c.sec("02_situation", "Рынок", "Market"))), 3)),
    ("D3", "Размер рынка или потерь дан числом с тегом", "Market size or loss is a tagged number", lambda c: bool(re.search(r"\d[^\n]*\[C\d+\]", c.sec("02_situation", "Рынок", "Market")))),
    ("D4", "Не меньше трёх альтернатив в таблице конкурентов", "At least three rows in the competitor table", lambda c: _n(len(rows(c.sec("02_situation", "Конкуренты", "Competitors"))), 3)),
    ("D5", "Среди альтернатив есть «ничего не делать» или «своими силами»", "Doing nothing or DIY is among the alternatives", lambda c: _has(c.sec("02_situation", "Конкуренты", "Competitors").split("\n", 3)[-1], r"ничего не|сам(?:и|ому|остоятельн)|бесплатн|DIY|do nothing|spreadsheet|free")),
    ("D6", "Не меньше двух сегментов", "At least two segments", lambda c: _n(len(rows(c.sec("02_situation", "Сегменты", "Segments"))), 2)),
    ("D7", "Для гипотез указано, что их подтвердит и что опровергнет", "Hypotheses say what would confirm and refute them", lambda c: _n(sum(len(r) >= 4 for r in rows(c.sec("02_situation", "Гипотезы и прогнозы", "Hypotheses and forecasts"))), 2)),
    ("D8", "Пробелы названы вместе со способом закрыть", "Gaps come with a way to close them", lambda c: _n(sum(len(r) >= 4 for r in rows(c.sec("02_situation", "Чего мы не знаем", "What we don't know"))), 3)),
    ("D9", "Противоречия источников разобраны", "Contradictions between sources are addressed", lambda c: len(c.sec("02_situation", "Противоречия", "Contradictions")) > 80),
    ("D10", "Известное подкреплено тегами", "Known facts carry tags", lambda c: _n(len(TAG.findall(c.sec("02_situation", "Что известно", "What we know"))), 5)),
    ("E1", "Не меньше четырёх вариантов", "At least four options", lambda c: _n(len(c.options()), 4)),
    ("E2", "Есть вариант «оставить как есть»", "Keeping things as they are is an option", lambda c: any(_has(h, r"как есть|as is|status quo") for h, _ in c.options())),
    ("E3", "Есть вариант закрыть направление", "Shutting down is an option", lambda c: any(_has(h, r"закрыть|свернуть|wind down|shut down|exit") for h, _ in c.options())),
    ("E4", "У каждого варианта указано, что должно быть правдой", "Each option says what would have to be true", lambda c: _all(c.options(), lambda o: _has(o[1], r"должно быть (?:правдой|верно)|have to be true"))),
    ("E5", "У каждого варианта есть прогноз эффекта", "Each option has an effect forecast", lambda c: _all(c.options(), lambda o: _has(o[1], r"\*\*(?:Эффект|Ожидаемый эффект|Effect)"))),
    ("E6", "У каждого варианта есть затраты", "Each option has costs", lambda c: _all(c.options(), lambda o: _has(o[1], r"затрат|cost"))),
    ("E7", "У каждого варианта есть возражения", "Each option has objections", lambda c: _all(c.options(), lambda o: _has(o[1], r"возражени|objection"))),
    ("E8", "У каждого варианта указано, что его опровергнет", "Each option says what would refute it", lambda c: _all(c.options(), lambda o: _has(o[1], r"опроверг|refute"))),
    ("E9", "Веса дают 100%, суммы баллов сходятся", "Weights add up to 100% and totals recompute", _weights),
    ("E10", "Рекомендация говорит, при чём она изменится", "The recommendation says when it would change", lambda c: _has(c.sec("03_options", "Рекомендация", "Recommendation"), r"измен|если|change|if ")),
    ("F1", "Есть видение", "There is a vision", lambda c: len(c.sec("04_product_strategy", "Видение", "Vision")) > 150),
    ("F2", "Цели с числом и датой", "Goals have a number and a date", lambda c: any(re.search(r"\d", " ".join(r[2:4])) and re.search(r"20\d\d", " ".join(r)) for r in rows(c.sec("04_product_strategy", "Видение", "Vision")))),
    ("F3", "Сегменты с задачей и приоритетом", "Segments have a job and a priority", lambda c: _n(sum(len(r) >= 5 for r in rows(c.sec("04_product_strategy", "Аудитория", "Audience"))), 1)),
    ("F4", "Разобраны альтернативы и их слабые места", "Alternatives and their weaknesses are covered", lambda c: _n(len(rows(c.sec("04_product_strategy", "Альтернативы", "Alternatives"))), 3)),
    ("F5", "Ценностное предложение по шагам клиента", "Value proposition by customer step", lambda c: _n(len(rows(c.sec("04_product_strategy", "Ценностное", "Value proposition"))), 3)),
    ("F6", "У инициатив есть владельцы", "Initiatives have owners", lambda c: (lambda r: (len(r) >= 2 and all(len(x[-1]) > 2 for x in r), f"{len(r)}"))(rows(c.sec("04_product_strategy", "Выбранное направление", "Chosen direction")))),
    ("F7", "Дорожная карта с контрольными точками", "Roadmap has checkpoints", lambda c: (lambda r: (len(r) >= 3 and all(len(x[-1]) > 5 for x in r), f"{len(r)}"))(rows(c.sec("04_product_strategy", "Дорожная карта", "Roadmap")))),
    ("F8", "Перечислены нужные возможности команды", "Required capabilities are listed", lambda c: _n(len(rows(c.sec("04_product_strategy", "Необходимые возможности", "Required capabilities"))), 2)),
    ("F9", "Не меньше трёх осознанных отказов", "At least three conscious trade-offs", lambda c: _n(bullets(c.sec("04_product_strategy", "Осознанные отказы", "Conscious trade-offs")), 3)),
    ("F10", "Не меньше четырёх рисков с ранним признаком", "At least four risks with an early signal", lambda c: _n(sum(len(r) >= 6 and len(r[-1]) > 3 for r in rows(c.sec("04_product_strategy", "Риски", "Risks"))), 4)),
    ("G1", "Описаны аудитория и ситуация", "Audience and situation are described", lambda c: len(c.sec("05_comms_strategy", "Аудитория", "Audience")) > 150),
    ("G2", "Назван главный барьер", "The main barrier is named", lambda c: len(c.sec("05_comms_strategy", "Барьер", "Barrier")) > 100),
    ("G3", "Ключевое сообщение — одна фраза", "The key message is one sentence", lambda c: bool(re.search(r"[«\"“][^»\"”]{20,220}[»\"”]", c.sec("05_comms_strategy", "Ключевое сообщение", "Key message")))),
    ("G4", "Не меньше трёх подтверждений с тегами", "At least three tagged proof points", lambda c: _n(sum(bool(TAG.search(" ".join(r))) for r in rows(c.sec("05_comms_strategy", "Подтверждение", "Proof"))), 3)),
    ("G5", "У каналов есть роль и метрика", "Channels have a role and a metric", lambda c: _n(sum(len(r) >= 4 and len(r[-1]) > 3 for r in rows(c.sec("05_comms_strategy", "каналов", "channels"))), 3)),
    ("G6", "Каждое обещание связано с функцией продукта", "Every promise maps to a product feature", lambda c: (lambda r: (len(r) >= 3 and all(len(x) >= 3 and len(x[1]) > 5 for x in r), f"{len(r)}"))(rows(c.sec("05_comms_strategy", "обещаний", "Promises")))),
    ("G7", "Оценён риск обещать лишнее", "The risk of overpromising is assessed", lambda c: (lambda r: (len(r) >= 3 and all(len(x[-1]) > 5 for x in r), f"{len(r)}"))(rows(c.sec("05_comms_strategy", "обещаний", "Promises")))),
    ("G8", "Есть другие формулировки или список запретов", "There are alternative wordings or a do-not-say list", lambda c: _has(c.doc["05_comms_strategy"], r"не говорим|альтернативн|alternative wording|do not say|never say")),
    ("G9", "Нет обещаний гарантированного результата", "No guaranteed results are promised", lambda c: not _has(c.sec("05_comms_strategy", "Ключевое сообщение", "Key message"), r"гарантир|guarantee|100\s*%")),
    ("G10", "Сообщение ссылается на продуктовую стратегию", "Messages refer to the product strategy", lambda c: _has(c.doc["05_comms_strategy"][:1500], r"04_product_strategy|продуктов\w+ стратеги|product strategy|Initiative|Инициатив")),
    ("H1", "Не меньше трёх гипотез к проверке", "At least three hypotheses to test", lambda c: _n(len(c.hypotheses()), 3)),
    ("H2", "У каждой есть ожидаемое изменение", "Each has an expected change", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"### .*(?:изменени|change)"))),
    ("H3", "У каждой есть база сравнения", "Each has a comparison baseline", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"### .*(?:сравнива|baseline)"))),
    ("H4", "У каждой есть окно наблюдения", "Each has an observation window", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"### .*(?:окно|наблюден|window)"))),
    ("H5", "У каждой есть контрметрики с порогом", "Each has counter-metrics with thresholds", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"### .*(?:контр|нежелат|counter)"))),
    ("H6", "Критерии решения записаны заранее", "Decision criteria are set in advance", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"### .*(?:критери|criteria)"))),
    ("H7", "У каждой есть владелец", "Each has an owner", lambda c: _all(c.hypotheses(), lambda h: _has(h, r"владел|ответствен|owner"))),
    ("H8", "Посчитан размер выборки", "Sample size is calculated", lambda c: _has(c.doc["06_validation_plan"], r"(?:мощност|выборк|power|per arm|sample size)[^\n]*\d|\d[^\n]*(?:в группе|на группу|per arm)")),
    ("H9", "Сроки проверки названы датами", "Test timing is given as dates", lambda c: _n(len(DATE.findall(c.doc["06_validation_plan"])), 3)),
    ("H10", "Есть разговоры с клиентами", "Customer interviews are planned", lambda c: _has(c.doc["06_validation_plan"], r"\d+\s*[–-]\s*\d+\s+(?:интервью|interviews)|интервью|interviews")),
    ("I1", "Входные данные расчётов сохранены", "Calculation inputs are stored", lambda c: bool(c.calcs.get("unit_econ"))),
    ("I2", "Числа юнит-экономики сходятся с расчётом", "Unit economics match the calculation", lambda c: (lambda e: (not e and bool(c.calcs), f"{len(e)}"))(check.calcs_mismatch_errors(c.pdir))),
    ("I3", "Формула выручки написана", "The revenue formula is written", lambda c: _has(c.sec("04_product_strategy", "Экономика", "Economics"), r"(?:формула|formula)|=.*[×*]")),
    ("I4", "Исходные цифры названы допущениями", "Input numbers are called assumptions", lambda c: _has(c.sec("04_product_strategy", "Экономика", "Economics"), r"допущени|условн|assum|illustrative")),
    ("I5", "Затраты даны в деньгах", "Costs are given in money", lambda c: _has(c.sec("04_product_strategy", "Экономика", "Economics"), r"\$\s?\d|\d[\d\s,.]*\s*(?:млн|тыс\w*\.?)?\s*₽")),
    ("I6", "Посчитан срок возврата вложений", "Payback time is calculated", lambda c: _has(c.sec("04_product_strategy", "Экономика", "Economics"), r"окупа|возвра|payback|pays back")),
    ("I7", "Есть сценарии или чувствительность", "There are scenarios or a sensitivity check", lambda c: _has(c.sec("04_product_strategy", "Экономика", "Economics"), r"сценари|чувствительн|scenario|sensitiv|при \+")),
    ("I8", "Есть прогноз на три года", "There is a three-year forecast", _forecast),
    ("I9", "В прогнозе есть затраты, а не только выручка", "The forecast shows costs, not only revenue", lambda c: _forecast(c, True)),
    ("I10", "Сказано, при каких цифрах план не окупается", "It says when the plan does not pay back", lambda c: _has(c.doc["SIX_PAGER"], r"не окуп|не хватает|не возвращ|не верн|does not (?:clearly )?pay back|not pay back|short of")),
    ("J1", "Шесть вопросов FAQ на месте", "All six FAQ sections are present", lambda c: _n(len(re.findall(r"^## FAQ\s*-?\s*\d", c.doc["SIX_PAGER"], re.M)), 6)),
    ("J2", "Executive Summary до 220 слов", "Executive Summary is within 220 words", lambda c: (lambda n: (60 <= n <= 220, str(n)))(_sum_words(c))),
    ("J3", "Есть пресс-релиз будущего запуска", "There is a future press release", lambda c: len(c.sec("SIX_PAGER", "Press Release")) > 400),
    ("J4", "Структура документа без ошибок", "The document structure has no errors", lambda c: (not c.lint["errors"], f"{len(c.lint['errors'])}")),
    ("J5", "Замечаний к языку и объёму нет", "No remarks on language or length", lambda c: (not c.lint["warnings"], f"{len(c.lint['warnings'])}")),
    ("J6", "Все сноски ведут в список источников", "All footnotes resolve", _footnotes),
    ("J7", "У каждой ссылки в списке есть адрес", "Every reference has a URL", lambda c: _all(re.findall(r"^\[\^\d+\]:.*$", c.doc["SIX_PAGER"], re.M), lambda l: "http" in l)),
    ("J8", "Собраны DOCX и PDF", "DOCX and PDF are built", lambda c: _fresh(c, "docx", "pdf")),
    ("J9", "Приложены книги Excel", "Excel workbooks are attached", lambda c: _n(len(core.files(c.out / "attachments", "*.xlsx")), 2)),
    ("J10", "Риски помечены как блокирующие или нет", "Risks are marked blocking or not", lambda c: _has(c.doc["SIX_PAGER"], r"non[- ]blocking")),
    ("K1", "Решение записано в реестр", "The decision is in the register", lambda c: bool(c.dec.get("id"))),
    ("K2", "У решения есть владелец", "The decision has an owner", lambda c: bool(c.dec.get("owner"))),
    ("K3", "Отклонённые варианты перечислены", "Rejected options are listed", lambda c: _n(len(c.dec.get("rejected_options") or []), 2)),
    ("K4", "Основания решения действуют", "The grounds of the decision are active", lambda c: _all(c.dec.get("grounds") or [], lambda g: c.claims.get(g, {}).get("status", "") == "active")),
    ("K5", "Метрика с базой, целью и сроком", "The metric has a baseline, a target and a date", lambda c: _all(c.dec.get("metrics") or [], lambda m: m.get("baseline") and m.get("target") and _date(m.get("by")))),
    ("K6", "Дата пересмотра — рабочий день", "The review date is a working day", lambda c: _workday(c, (c.dec.get("review") or {}).get("date"))),
    ("K7", "Названо, что заставит пересмотреть решение", "Triggers for a review are named", lambda c: bool((c.dec.get("review") or {}).get("triggers"))),
    ("K8", "Не меньше трёх обязательств с владельцем", "At least three commitments with an owner", lambda c: _n(sum(bool(k.get("owner")) for k in c.dec.get("commitments") or []), 3)),
    ("K9", "Сроки обязательств — рабочие дни до срока цели", "Commitments are due on working days before the target date", lambda c: _all(c.dec.get("commitments") or [], lambda k: _workday(c, k.get("due")) and all((_date(k["due"]) <= (_date(m.get("by")) or dt.date.max)) for m in c.dec.get("metrics") or []))),
    ("K10", "Дата пересмотра та же, что в документе", "The review date matches the document", lambda c: (lambda d: (bool(d) and d in c.doc["SIX_PAGER"], d or "—"))(str((c.dec.get("review") or {}).get("date") or ""))),
]

EXPERT = [
    ("L1", "Цель достижима к названной дате при таком тесте", "The target is reachable by the stated date with this test"),
    ("L2", "Рекомендация следует из доказательств", "The recommendation follows from the evidence"),
    ("L3", "Варианты действительно разные", "The options are genuinely different"),
    ("L4", "На самое сильное возражение дан ответ", "The strongest objection is answered"),
    ("L5", "Обещание клиенту выполнимо", "The promise to customers can be kept"),
    ("L6", "Неудобные выводы экономики сказаны прямо", "Uncomfortable results of the economics are stated plainly"),
    ("L7", "Текст понятен человеку вне проекта", "The text is clear to someone outside the project"),
    ("L8", "Нет выдуманных фактов о компании", "No facts about the company are invented"),
    ("L9", "Базовые цифры подтверждены данными заказчика", "Baseline figures are confirmed by the customer's data"),
    ("L10", "Команды подтвердили оценки и сроки", "Teams have confirmed the estimates and dates"),
]


def run(pdir: Path) -> dict:
    c, items = Ctx(pdir), []
    for cid, ru, en, fn in AUTO:
        try:
            res = fn(c)
        except Exception as e:  # noqa: BLE001 — битый документ не должен ронять оценку
            res = (False, f"{type(e).__name__}: {e}")
        ok, why = res if isinstance(res, tuple) else (res, "")
        items.append({"id": cid, "title": en if c.lang == "en" else ru, "status": "pass" if ok else "fail",
                      "basis": why, "by": "code"})
    for cid, ru, en in EXPERT:
        e = c.expert.get(cid) or {}
        st = e.get("status") if e.get("status") in STATUSES and str(e.get("why") or "").strip() else "fail"
        none = "not rated" if c.lang == "en" else "не оценён"
        items.append({"id": cid, "title": en if c.lang == "en" else ru, "status": st,
                      "basis": e.get("why") or none, "by": "expert"})
    count = {s: sum(i["status"] == s for i in items) for s in STATUSES}
    return {"total": len(items), **count, "lang": c.lang, "items": items}


def report_md(res: dict) -> str:
    en = res["lang"] == "en"
    word = {"pass": "yes", "fail": "no", "limit": "needs the customer"} if en else \
           {"pass": "да", "fail": "нет", "limit": "нужен заказчик"}
    head = (f"# Audit against {res['total']} criteria\n\nMet: {res['pass']}. Not met: {res['fail']}. "
            f"Cannot be met without the customer's data or people: {res['limit']}.\n\n"
            "Groups A–K are checked by code, group L is a written judgement of the author of the documents, not of an "
            "independent reviewer. The audit checks completeness and consistency; it does not prove that the strategy will work." if en else
            f"# Оценка по {res['total']} критериям\n\nВыполнено: {res['pass']}. Не выполнено: {res['fail']}. "
            f"Не выполнить без данных или людей заказчика: {res['limit']}.\n\n"
            "Группы A–K проверяет код. Группа L — письменная оценка автора документов, не независимого рецензента. "
            "Оценка показывает полноту и согласованность. Она не доказывает, что стратегия сработает.")
    out = [head]
    for g, (ru, eng) in GROUPS.items():
        its = [i for i in res["items"] if i["id"][0] == g]
        out += ["", f"## {g}. {eng if en else ru}: {sum(i['status'] == 'pass' for i in its)}/{len(its)}", "",
                "| # | Criterion | Met | Basis |" if en else "| № | Критерий | Выполнен | Основание |", "|---|---|---|---|"]
        out += [f"| {i['id']} | {i['title']} | {word[i['status']]} | {str(i['basis']).replace('|', '/') or '—'} |" for i in its]
    return "\n".join(out) + "\n"


def write(pdir: Path) -> dict:
    res = run(pdir)
    core.atomic_write(pdir / "outputs" / "08_audit.md", report_md(res))
    core.write_json(pdir / "outputs" / "08_audit.json", res)
    core.log(pdir, "action", f"Оценка по критериям: {res['pass']}/{res['total']}, limit {res['limit']}", tool="pfs audit")
    return res
