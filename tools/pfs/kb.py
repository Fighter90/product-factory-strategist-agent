"""База знаний: поиск BM25 по формулировке, навигация по связям карт, генерация INDEX.md."""
from __future__ import annotations

import math
import re
from pathlib import Path

from . import core

WORD = re.compile(r"[a-zа-яё0-9]+", re.IGNORECASE)
STOP = set("и в во не что он на я с со как а то все она так его но да ты к у же вы за бы по только ее мне было вот от "
           "меня еще нет о из ему теперь когда даже ну ли если уже или ни быть был него до вас нибудь опять уж вам ведь "
           "там потом себя ничего ей может они тут где есть надо ней для мы тебя их чем была сам чтоб без будто чего раз "
           "тоже себе под будет ж тогда кто этот того потому этого какой совсем ним здесь этом один почти мой тем чтобы "
           "нее были куда зачем всех никогда можно при об другой хоть после над больше тот через эти нас про всего них "
           "какая много разве три эту моя впрочем хорошо свою этой перед иногда лучше чуть том нельзя такой им более "
           "всегда конечно всю между the a an of to in is for on and or".split())
# слова вопроса, а не темы: в запросе руководителя они только зашумляют поиск
QUERY_STOP = set("почему просто сделать делать нужно нужен нужны хотим хочу стоит ли наш наша наше наши нашем нашего нашей "
                 "сейчас также очень какие каков каким каком сколько пока помоги помогите дальше ещё первую очередь "
                 "why what how who which should do does did we our us you your it its this that these those with from by at as be "
                 "are was were not no but if so than then them they their there here can could would will have has had after "
                 "before when where into about more most first next make change should need want help me my going up out "
                 "over per every".split())
_ENDINGS = ("иями ями ами иях ях ах ией ой ей ом ем ов ев ия ие ий ый ая яя ое ее ые ых их ую юю "
            "ешь ет ют ут ит ат ят ть а я ы и у ю е о ь").split()



def _area(card: dict) -> str:
    """Область карты: поле `area` (старые базы — `course`)."""
    return card.get("area") or card.get("course") or ""

def stem(w: str) -> str:
    w = w.lower().replace("ё", "е")
    if len(w) > 6:
        return w[:6]  # грубый, но устойчивый стемминг для русского
    if len(w) > 3 and "а" <= w[0] <= "я":  # короткие слова: «цена», «цену», «цены» — одна основа
        for end in _ENDINGS:
            if w.endswith(end) and len(w) - len(end) >= 3:
                return w[:-len(end)]
    return w


def tokens(text: str) -> list[str]:
    return [stem(w) for w in WORD.findall(text) if w.lower() not in STOP and len(w) > 1]


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    meta: dict = {}
    if not m:
        return meta
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.split("#")[0].strip() if not v.strip().startswith('"') else v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k.strip()] = [x.strip().strip('"\'') for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = v.strip('"\'')
    return meta


def _chunks(path: Path, base: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    meta = frontmatter(text)
    body = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)
    out, head, buf = [], meta.get("title", path.stem), []
    for line in body.splitlines():
        if line.startswith("## "):
            if buf:
                out.append({"path": str(path.relative_to(base)), "id": meta.get("id", path.stem), "section": head,
                            "text": "\n".join(buf)})
            head, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if buf:
        out.append({"path": str(path.relative_to(base)), "id": meta.get("id", path.stem), "section": head, "text": "\n".join(buf)})
    for ch in out:
        ch["tags"] = " ".join(meta.get("tags", []) if isinstance(meta.get("tags"), list) else [])
        ch["title"] = meta.get("title", path.stem)
    return out


def _search_files(lang: str | None) -> list[Path]:
    """Файлы поиска: карты и шаблоны нужного языка. Индексы и промпты сборки — навигация и служебные
    тексты, в выдаче они вытесняли сами методики."""
    out = []
    for p in sorted(core.KNOWLEDGE.rglob("*.md")):
        rel = p.relative_to(core.KNOWLEDGE).parts
        if p.name.startswith(("INDEX", "README", "SIX_PAGER_PROMPT", ".")):
            continue
        is_en = rel[0] == "methods_en" or "en" in rel[1:-1] or p.stem.endswith("_EN")
        if lang == "en" and not is_en or lang == "ru" and is_en:
            continue
        out.append(p)
    return out


def query_lang(query: str) -> str:
    """Язык запроса: есть кириллица — русский."""
    return "ru" if re.search(r"[а-яё]", query, re.IGNORECASE) else "en"


def search(query: str, project: Path | None = None, k: int = 8, lang: str | None = "auto",
           scenario: str | None = None) -> list[dict]:
    """BM25 по разделам карт + заголовок и теги с повышенным весом + связь со сценарием запроса.

    lang: auto — по языку запроса (аббревиатуры «LTV CAC» ищутся на обоих языках), ru/en — явно,
    None — без фильтра. scenario — сценарий, закреплённый в проекте: он важнее угаданного по словам.
    Одна карта показывается один раз — лучшим разделом."""
    from . import route  # локально: route не зависит от kb

    if lang == "auto":
        lang = None if re.fullmatch(r"[A-Z0-9 /+-]+", query.strip()) else query_lang(query)
    docs = []
    for p in _search_files(lang):
        docs += _chunks(p, core.ROOT if core.ROOT in p.parents else core.KNOWLEDGE.parent)
    if project:
        for p in core.files((project / "sources"), "S*.md") + core.files((project / "outputs"), "*.md"):
            docs += [{**d, "own": True} for d in _chunks(p, core.ROOT if core.ROOT in p.parents else project)]
    if not docs:
        return []
    toks = [tokens(" ".join([d["title"]] * 2 + [d["section"], d["tags"], d["tags"], d["text"]])) for d in docs]
    n, avg = len(docs), sum(len(t) for t in toks) / len(docs)
    df: dict[str, int] = {}
    for t in toks:
        for w in set(t):
            df[w] = df.get(w, 0) + 1
    words = [w for w in WORD.findall(query) if w.lower() not in QUERY_STOP]
    q = list(dict.fromkeys(tokens(" ".join(words) or query)))
    # запрос руководителя редко называет метод: «уходят через месяц» — это кривые удержания и дюннинг.
    # Карты найденного сценария получают надбавку, соседний сценарий — меньшую.
    boost: dict[str, float] = {}
    ranked = route.classify(query)[:2]
    if scenario in route.SCENARIOS:
        ranked = [(scenario, 9)] + [r for r in ranked if r[0] != scenario][:1]
    for rank, (sid, weight) in enumerate(ranked):
        if weight < 2:
            continue
        for pos, card in enumerate(route.SCENARIOS[sid]["cards"][:6]):
            boost[card] = max(boost.get(card, 0.0), (0.9 if rank == 0 else 0.35) - 0.08 * pos)
    top_idf = max((math.log(1 + (n - df.get(w, 0) + 0.5) / (df.get(w, 0) + 0.5)) for w in q if w in df), default=0.0)
    res = []
    for d, t in zip(docs, toks):
        tf: dict[str, int] = {}
        for w in t:
            tf[w] = tf.get(w, 0) + 1
        score, hit = 0.0, 0
        for w in q:
            if w not in tf:
                continue
            hit += 1
            idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
            score += idf * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(t) / avg))
        if q and hit:
            score *= 0.6 + 0.4 * hit / len(q)  # совпало больше слов запроса — ближе по смыслу
        if boost.get(d["id"]) and q:
            score += boost[d["id"]] * max(top_idf, 1.0) * 2.2
        if score > 0:
            if "/templates/" in "/" + d["path"].replace("\\", "/"):
                score *= 0.6  # шаблон документа — не методика
            snippet = next((l.strip() for l in d["text"].splitlines() if set(tokens(l)) & set(q)), "") \
                or d["text"].strip().splitlines()[0][:160] if d["text"].strip() else d["title"]
            res.append({**{k2: d[k2] for k2 in ("path", "id", "section")}, "score": round(score, 2), "snippet": snippet[:200]})
    best: dict[str, dict] = {}
    for r in sorted(res, key=lambda r: -r["score"]):
        best.setdefault(r["path"], r)
    return list(best.values())[:k]


def cards() -> list[dict]:
    out = []
    for p in core.files((core.KNOWLEDGE / "methods"), "*.md"):
        meta = frontmatter(p.read_text(encoding="utf-8"))
        meta["file"] = p.name
        out.append(meta)
    return out


def build_index() -> tuple[str, list[str]]:
    """INDEX.md: навигация по шагам процесса + проверка битых связей."""
    cs = cards()
    ids = {c.get("id") for c in cs}
    problems = []
    for c in cs:
        rel = c.get("related", []) if isinstance(c.get("related"), list) else []
        for r in rel:
            if r not in ids:
                problems.append(f"{c.get('id')} → {r}: карты нет")
        if not c.get("id"):
            problems.append(f"{c['file']}: нет id во frontmatter")
    stages = ["intake", "research", "options", "strategy", "validation", "after-decision"]
    titles = {"intake": "Постановка задачи", "research": "Исследование", "options": "Варианты",
              "strategy": "Стратегия", "validation": "План проверки", "after-decision": "После решения"}
    lines = ["# Навигация по методическим картам", "",
             "> Сгенерировано `python3 -m tools.pfs kb index`. Поиск: `python3 -m tools.pfs kb search \"запрос\"`.", ""]
    for st in stages:
        lines += [f"## {titles[st]} (`{st}`)", ""]
        for c in cs:
            if st in (c.get("stages") or []):
                lines.append(f"- [{c.get('title', c['file'])}](methods/{c['file']}) `{c.get('id')}` — {', '.join(c.get('tags', [])[:5]) if isinstance(c.get('tags'), list) else ''}")
        lines.append("")
    lines += ["## Все карты по областям", ""]
    for area in sorted({_area(c) for c in cs if _area(c)}):
        group = [c for c in cs if _area(c) == area]
        if group:
            lines.append(f"**{area}**: " + ", ".join(f"[{c.get('id')}](methods/{c['file']})" for c in group))
            lines.append("")
    if problems:
        lines += ["## Битые связи", ""] + [f"- {p}" for p in problems]
    text = "\n".join(lines) + "\n"
    methods = core.KNOWLEDGE / "methods"
    if not methods.is_dir() or not any(methods.glob("*.md")):
        # C-04: на свежем клоне без базы не фабрикуем knowledge/INDEX.md —
        # install.sh примет заглушку за установленную базу и пропустит клонирование
        raise core.PfsError("база знаний не установлена (knowledge/methods пуст) — "
                            "запустите scripts/install.sh, он клонирует публичный репозиторий базы")
    core.atomic_write(core.KNOWLEDGE / "INDEX.md", text)
    return text, problems


def build_index_en() -> str:
    """INDEX_EN.md: навигация по EN-зеркалам (та же группировка по шагам, что в INDEX.md)."""
    en_cards = []
    en_dir = core.KNOWLEDGE / "methods_en"
    for p in sorted(en_dir.glob("*.md")):
        text = p.read_text(encoding="utf-8")
        meta = frontmatter(text)
        meta["file"] = p.name
        en_cards.append(meta)
    stages = ["intake", "research", "options", "strategy", "validation", "after-decision"]
    titles = {"intake": "Frame the task", "research": "Research", "options": "Options",
              "strategy": "Strategy", "validation": "Validation plan", "after-decision": "After the decision"}
    lines = [f"# INDEX EN — knowledge base ({len(en_cards)} EN mirrors)", "",
             "> Regenerated by `python3 -m tools.pfs kb index`. Every EN card mirrors its RU original: "
             "same id, `lang: en` in frontmatter. Search: `python3 -m tools.pfs kb search \"query\"`.", ""]
    for st in stages:
        group = [c for c in en_cards if st in (c.get("stages") or [])]
        if group:
            lines += [f"## {titles[st]} (`{st}`)", ""]
            for c in group:
                tags = ", ".join(c.get("tags", [])[:5]) if isinstance(c.get("tags"), list) else ""
                lines.append(f"- [{c.get('title', c['file'])}](methods_en/{c['file']}) `{c.get('id')}` — {tags}")
            lines.append("")
    lines += ["## All cards by area", ""]
    for area in sorted({_area(c) for c in en_cards if _area(c)}):
        group = [c for c in en_cards if _area(c) == area]
        lines.append(f"**{area}**: " + ", ".join(f"[{c.get('id')}](methods_en/{c['file']})" for c in group))
        lines.append("")
    text = "\n".join(lines) + "\n"
    methods_en = core.KNOWLEDGE / "methods_en"
    if not methods_en.is_dir() or not any(methods_en.glob("*.md")):
        raise core.PfsError("EN-база не установлена (knowledge/methods_en пуст) — "
                            "запустите scripts/install.sh")
    core.atomic_write(core.KNOWLEDGE / "INDEX_EN.md", text)
    return text


def card_path(card_id: str, lang: str = "ru") -> Path:
    """Файл карты: RU — knowledge/methods/<slug>.md, EN — knowledge/methods_en/<slug>.md.

    Язык карты живёт во frontmatter (`lang: en`), а не в суффиксе id; исторические
    id вида `M-…-en` по-прежнему разрешаются в EN-файл."""
    base = card_id[:-3] if card_id.endswith("-en") else card_id
    for c in cards():
        if c.get("id") == base:
            if lang == "en" or card_id.endswith("-en"):
                f = core.KNOWLEDGE / "methods_en" / (base[2:] + ".md")
                if f.exists():
                    return f
                raise core.PfsError(f"EN-версия карты {base} не найдена ({f})")
            return core.KNOWLEDGE / "methods" / c["file"]
    raise core.PfsError(f"Карта {card_id} не найдена")


WIKI = re.compile(r"\[\[([^\]]+)\]\]")


def _h2_sections(body: str) -> list[tuple[str, str]]:
    """(заголовок, текст) каждого раздела H2: контент до следующего `## `."""
    out: list[tuple[str, str]] = []
    head, buf = None, []
    for line in body.splitlines():
        if line.startswith("## "):
            if head is not None:
                out.append((head, "\n".join(buf)))
            head, buf = line[3:].strip(), []
        elif head is not None:
            buf.append(line)
    if head is not None:
        out.append((head, "\n".join(buf)))
    return out


def _lint_card(p: Path, d: str, all_ids: set[str]) -> tuple[list[str], str | None, dict, str]:
    """Проблемы одной карты + её id + frontmatter + текст (для парных проверок)."""
    text = p.read_text(encoding="utf-8")
    meta = frontmatter(text)
    problems: list[str] = []
    cid = meta.get("id")
    if not cid:
        return [f"{d}/{p.name}: нет id во frontmatter"], None, meta, text
    if not cid.startswith("M-"):
        problems.append(f"{d}/{p.name}: id «{cid}» не начинается с M-")
    if cid.endswith("-en"):
        problems.append(f"{d}/{p.name}: id «{cid}» не должен содержать суффикс -en — язык в поле lang")
    expect = cid[2:] if cid.startswith("M-") else cid
    if p.stem != expect:
        problems.append(f"{d}/{p.name}: имя файла не совпадает с id «{cid}» (ожидался {expect}.md)")
    tags = meta.get("tags") if isinstance(meta.get("tags"), list) else []
    dup = sorted({t for t in tags if tags.count(t) > 1})
    if dup:
        problems.append(f"{d}/{p.name}: дубли тегов: {', '.join(dup)}")
    if d == "methods_en":
        if meta.get("lang") != "en":
            problems.append(f"{d}/{p.name}: нет обязательного поля lang: en")
        bad_tags = [t for t in tags if t in ("en", "summary")]
        if bad_tags:
            problems.append(f"{d}/{p.name}: служебные теги «en, summary» не допускаются: {', '.join(bad_tags)}")
        if "RU-версия" in text:
            problems.append(f"{d}/{p.name}: осталась служебная строка «RU-версия»")
        if not [r for r in (meta.get("related") if isinstance(meta.get("related"), list) else [])]:
            problems.append(f"{d}/{p.name}: related пуст — EN-зеркалу нужны связи RU-карты")
    for m in WIKI.findall(text):
        if m not in all_ids:
            problems.append(f"{d}/{p.name}: битая [[ссылка]] → {m}")
    for rel in meta.get("related", []) if isinstance(meta.get("related"), list) else []:
        if rel not in all_ids:
            problems.append(f"{d}/{p.name}: related → {rel}: карты нет")
    for head, content in _h2_sections(re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)):
        if not [l for l in content.splitlines() if l.strip() and not l.strip().startswith("#")]:
            problems.append(f"{d}/{p.name}: пустой раздел «{head}»")
    heads = {h.strip() for h, _ in _h2_sections(text)}
    need = ("Worked example", "When it does not fit", "Sources") if d == "methods_en" \
        else ("Разбор на числах", "Когда не подходит", "Источники")
    for h in need:  # полная карта: пример с расчётом, границы применимости, проверяемые источники
        if h not in heads:
            problems.append(f"{d}/{p.name}: нет раздела «{h}»")
    if need[2] in heads and "](http" not in text.split(f"## {need[2]}", 1)[1]:
        problems.append(f"{d}/{p.name}: в разделе «{need[2]}» нет ни одной ссылки")
    # «prototипы», «разборa»: латиница внутри русского слова ломает поиск и выдаёт небрежность
    mixed = sorted(set(re.findall(r"\b(?=\w*[а-яё])(?=\w*[a-z])[a-zа-яё]{3,}\b", text, re.IGNORECASE)))
    if mixed:
        problems.append(f"{d}/{p.name}: латиница и кириллица в одном слове: {', '.join(mixed[:5])}")
    return problems, cid, meta, text


def lint() -> list[str]:
    """Проверка базы знаний: frontmatter, имена файлов, ссылки, теги, пустые разделы,
    паритет RU/EN по набору id, разделам H2 и объёму (EN ≥ 80% от RU по символам)."""
    all_ids: set[str] = set()
    files: dict[str, list[Path]] = {"methods": [], "methods_en": []}
    for d in files:
        files[d] = core.files((core.KNOWLEDGE / d), "*.md")
        for p in files[d]:
            meta = frontmatter(p.read_text(encoding="utf-8"))
            if meta.get("id"):
                all_ids.add(meta["id"])
    problems: list[str] = []
    cards_by_lang: dict[str, dict[str, tuple[Path, dict, str]]] = {"methods": {}, "methods_en": {}}
    for d in files:
        for p in files[d]:
            pr, cid, meta, text = _lint_card(p, d, all_ids)
            problems += pr
            if cid:
                cards_by_lang[d][cid] = (p, meta, text)
    for cid in sorted(set(cards_by_lang["methods"]) - set(cards_by_lang["methods_en"])):
        problems.append(f"нет EN-зеркала для {cid}")
    for cid in sorted(set(cards_by_lang["methods_en"]) - set(cards_by_lang["methods"])):
        problems.append(f"EN-карта {cid} без RU-оригинала")
    for cid in sorted(set(cards_by_lang["methods"]) & set(cards_by_lang["methods_en"])):
        _, ru_meta, ru_text = cards_by_lang["methods"][cid]
        p_en, en_meta, en_text = cards_by_lang["methods_en"][cid]
        ru_h2 = len(_h2_sections(re.sub(r"^---\n.*?\n---\n", "", ru_text, flags=re.DOTALL)))
        en_h2 = len(_h2_sections(re.sub(r"^---\n.*?\n---\n", "", en_text, flags=re.DOTALL)))
        if ru_h2 and en_h2 != ru_h2:
            problems.append(f"{cid}: EN зеркалит не все разделы RU (H2: {en_h2} против {ru_h2})")
        if len(ru_text) > 0 and len(en_text) < 0.8 * len(ru_text):
            problems.append(f"{cid}: объём EN меньше 80% от RU ({len(en_text)} из {len(ru_text)} символов)")
    return problems

# Обязательные карты по шагам процесса (агент читает их перед шагом; pfs step печатает список).
STAGE_CARDS = {
    "intake": ["M-brief-hypotheses", "M-customers", "M-jtbd", "M-product-context"],
    "sources": ["M-source-criticism", "M-research-types"],
    "research": ["M-research-types", "M-quant-methods", "M-ab-testing", "M-sql-for-pm", "M-ai-in-research"],
    "discovery": ["M-jtbd", "M-audience-research", "M-in-depth-interviews", "M-customers", "M-product-frameworks"],
    "situation": ["M-source-criticism", "M-external-environment", "M-competitors", "M-trends-scenarios"],
    "options": ["M-strategy-growth", "M-goals-drivers-bets", "M-risks", "M-cannibalization", "M-data-privacy-check",
                "M-product-frameworks", "M-lean-canvas", "M-double-diamond"],
    "choice": ["M-decision-daci", "M-product-frameworks"],
    "strategy": ["M-usp", "M-product-communication", "M-monetization", "M-unit-economics",
                 "M-traction-model", "M-platforms-types-criteria"],
    "validation": ["M-ab-test-design-template", "M-ab-test-checklist", "M-ab-testing", "M-success-metrics",
                   "M-product-metrics", "M-forecasting-product"],
    "review": ["M-six-pager", "M-source-criticism"],
    "decision": ["M-decision-daci", "M-model-validation"],
    "monitoring": ["M-decision-daci", "M-loyalty-metrics"],
}


def cards_for(stage: str) -> list[str]:
    return STAGE_CARDS.get(stage, [])
