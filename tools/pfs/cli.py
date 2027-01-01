"""Командная строка pfs. Все команды работают с активным проектом (projects/.active) или --project."""
from __future__ import annotations

import argparse
import builtins
import importlib.metadata
import json
import os
import re
import shutil
import sys
from pathlib import Path

from . import (ab, audit, calc, check, claims, core, cost, data, decisions, docx, export, extract, finish, gaps, i18n, memo, phrases_en,
               impact, kb, models, participate, project, review, roadmap, route, sources)
from .core import PfsError


def _p(args) -> Path:
    return core.project_dir(getattr(args, "project", None))


def _p_or_hint(args) -> Path | None:
    """Каталог проекта для status/next: без проекта — подсказка вместо ошибки (PRO-67).

    На чистом клоне указателя нет вовсе, а в старых клонах лежит закоммиченный
    битый .active — оба случая не ошибка: печатаем доступные проекты и как
    начать, битый указатель сбрасываем. Явный --project с ошибкой остаётся ошибкой.
    """
    explicit = getattr(args, "project", None)
    if explicit:
        return core.project_dir(explicit)
    try:
        return core.project_dir(None)
    except core.PfsError:
        stale = core.active_slug()
        if stale:
            core.clear_active()
        available = ", ".join(p["slug"] for p in project.list_projects()) or "нет"
        stale_note = f" ({stale})" if stale else ""
        print(f"Активный проект не найден{stale_note}, доступные: {available}. / No active project{stale_note}.")
        print("Создайте новый: pfs new \"<название>\" \"<запрос>\" или выберите: pfs use <slug>"
              " / Create one: pfs new --lang en \"<title>\" \"<request>\" or pick one: pfs use <slug>")
        return None


_OUT_LANG = "ru"


def print(*args, **kw):  # noqa: A001 — служебные строки собираются в разных модулях, перевод один — на выходе
    if _OUT_LANG == "en" and not (args and str(args[0]).lstrip().startswith(("{", "["))):  # JSON не трогаем
        args = tuple(phrases_en.tr(x) if isinstance(x, str) else x for x in args)
    builtins.print(*args, **kw)


def _split(v: str | None) -> list[str]:
    return [x.strip() for x in (v or "").split(",") if x.strip()]


def cmd_new(a):
    pdir = project.create(a.title, a.question, a.slug, lang=getattr(a, "lang", "ru"))
    lang = i18n.lang_of(pdir)
    print(i18n.t(lang, "new_created", slug=pdir.name, agents=i18n.pointers(lang)["agents"]))


def cmd_lang(a):
    """Показать/переключить язык проекта (PRO-57): pfs lang | pfs lang en [--project slug]."""
    pdir = _p(a)
    if getattr(a, "value", None):
        meta = core.read_json(pdir / "project.json", {})
        old = meta.get("lang", "ru")
        meta["lang"] = a.value
        core.write_json(pdir / "project.json", meta)
        print(i18n.t(a.value, "lang_set", lang=a.value, old=old, **i18n.pointers(a.value)))
        return
    lang = i18n.lang_of(pdir)
    print(i18n.t(lang, "lang_current", lang=lang, **i18n.pointers(lang)))


def _say(pdir: Path, ru: str, en: str) -> None:
    """Короткое подтверждение на языке проекта."""
    print(en if i18n.lang_of(pdir) == "en" else ru)


def cmd_use(a):
    core.project_dir(a.slug)
    core.set_active(a.slug)
    print(project.status_text(core.project_dir(a.slug)))


def cmd_list(a):
    for p in project.list_projects():
        mark = "*" if p["slug"] == core.active_slug() else " "
        word = "step" if i18n.active_lang() == "en" else "шаг"
        print(f"{mark} {p['slug']:<40} {word}: {project.step_label(p['stage']):<16} {p['title']}")


def cmd_status(a):
    pdir = _p_or_hint(a)
    if pdir is None:
        return
    print(project.status_text(pdir, brief=a.brief))


# Документ, без которого шаг нельзя закрыть: иначе модель отмечает готовым то, чего нет
STEP_DOCS = {"intake": ["00_brief.md"], "research": ["01_research_plan.md"], "situation": ["02_situation.md"],
             "options": ["03_options.md"], "strategy": ["04_product_strategy.md", "05_comms_strategy.md"],
             "validation": ["06_validation_plan.md"], "review": ["07_quality_review.md"]}


def cmd_step(a):
    pdir = _p(a)
    if a.status == "done":
        absent = [n for n in STEP_DOCS.get(a.step, []) if not (pdir / "outputs" / n).is_file()]
        if absent:
            raise core.PfsError(i18n.t(i18n.lang_of(pdir), "err_step_no_doc", step=a.step, docs=", ".join(absent)))
    st = project.set_step(pdir, a.step, a.status, a.note, a.next)
    lang = i18n.lang_of(pdir)
    # PRO-54: шаг и текущий этап — с номером 1–12 («Шаг 2/12 sources → done»)
    print(i18n.t(lang, "step_marked", step=project.step_label(a.step), status=a.status,
                 stage=project.step_label(st["stage"]), next=st.get("next_action")))
    cards = kb.cards_for(a.step)
    if cards:
        print(i18n.t(lang, "step_cards", cards=", ".join(cards)))
    if a.step == "strategy" and a.status == "done":  # PRO-70: роудмап — вместе со стратегией
        try:
            print(i18n.t(lang, "roadmap_built", roadmap=roadmap.run(pdir)))
        except core.PfsError as exc:
            print(i18n.t(lang, "roadmap_not_built", exc=exc))


def cmd_next(a):
    pdir = _p_or_hint(a)
    if pdir is None:
        return
    print(project.next_text(pdir))


def cmd_questions(a):
    blocks = core.read_json(core.CONFIG / "question_blocks.json", {})
    # PRO-132: EN-варианты блоков лежат в служебном ключе "_en" (структура и id — как у RU-ключей);
    # для проекта с lang=en RU-списки этапов подменяются EN-вариантами.
    en_blocks = blocks.get("_en") if isinstance(blocks.get("_en"), dict) else {}
    key = a.block
    if key is None:
        print("Вопросные блоки по шагам:")
        for stage, items in blocks.items():
            if stage.startswith("_"):
                continue
            ids = ", ".join(b["id"] for b in items) if isinstance(items, list) else ""
            print(f"  {stage}: {ids}")
        print("Подсказка: pfs questions <шаг|id>")
        return
    pdir = _p_or_hint(a)
    lang = i18n.lang_of(pdir)
    if lang == "en" and en_blocks:
        blocks = {**blocks, **en_blocks}
    rows = []
    for stage, items in blocks.items():
        if stage.startswith("_"):
            continue
        if stage == key:
            rows.extend((stage, b) for b in items)
        elif isinstance(items, list):
            rows.extend((stage, b) for b in items if b.get("id") == key)
    if not rows:
        keys = [k for k in blocks if not k.startswith("_")]
        raise core.PfsError(f"Блок не найден: {key}. Шаги: {', '.join(keys)}")
    why_label = "Why" if lang == "en" else "Зачем"
    rec_label = " ←recommended" if lang == "en" else " ←рекомендуется"
    for stage, b in rows:
        opts = " · ".join(
            f"{i + 1}) {o}" + (rec_label if i == b.get("recommended") else "")
            for i, o in enumerate(b.get("options", [])))
        print(f"[{stage}/{b['id']}] {b['q']}\n   {opts}\n   {why_label}: {b.get('why', '')}\n")
    print(i18n.t(lang, "ask_hint"))


def cmd_ask(a):
    pdir = _p(a)
    project.ask_human(pdir, a.question, _split(a.options))
    if core.autopilot():
        # PRO-54: в автопрогоне пауза не ждёт человека — агент отвечает сам рекомендацией
        print(i18n.t(i18n.lang_of(pdir), "ask_autopilot"))
    else:
        print(i18n.t(i18n.lang_of(pdir), "ask_recorded"))


def cmd_answer(a):
    project.answer_human(_p(a), a.answer)
    print(i18n.t(i18n.lang_of(_p(a)), "answer_recorded"))


def cmd_question(a):
    pdir = _p(a)
    project.add_open_question(pdir, a.text, close=a.close)
    _say(pdir, "Открытый вопрос " + ("закрыт" if a.close else "добавлен"),
         "Open question " + ("closed" if a.close else "added"))


def cmd_gap(a):
    pdir = _p(a)
    if a.action == "list":
        print(gaps.list_text(pdir))
        return
    if a.num is None or not (a.claim or "").strip():
        raise core.PfsError("gap close: укажите номер пробела и --claim C### (список: pfs gap list)")
    print(gaps.close(pdir, a.num, a.claim, a.note or "")["message"])
    _say(pdir, "Сверка синхронности: pfs check", "Now verify the documents are in sync: pfs check")


def _date_note(rec: dict, new: bool, lang: str) -> None:
    """Дата, которую передала модель, разошлась со страницей — сказать, что записано."""
    if new and rec.get("published_rejected"):
        print(i18n.t(lang, "source_date_page" if rec.get("published") else "source_date_drop",
                     date=rec.get("published"), was=rec["published_rejected"]))


def cmd_source(a):
    pdir = _p(a)
    if getattr(a, "media", False) or getattr(a, "interview", False):
        # Масштаб (жюри): fetch --media реально скачивает медиа-файл по URL в sources/raw/
        # и регистрирует kind=media с обязательным описанием; --interview — страница с
        # транскриптом регистрируется как интервью-источник (origin=interview).
        if not (a.target and re.match(r"^https?://", a.target)):
            raise core.PfsError("fetch --media/--interview требует http(s)-ссылку на файл/страницу")
        if a.media:
            if not (getattr(a, "desc", None) or "").strip():
                raise core.PfsError('fetch --media требует --desc "что видно/слышимо" — '
                                    "агент не смотрит медиа сам; описание становится частью источника")
            import shutil as _shutil
            _lang = i18n.lang_of(pdir)
            data, ctype = extract.fetch_url(a.target)
            if len(data) > 100_000_000:
                raise core.PfsError("медиа больше 100 МБ — скачайте вручную и используйте pfs media add")
            ext = sources.ext_from_content_type(ctype) or ".bin"
            _tmp = pdir / "sources" / "raw" / ("fetch_media" + ext)
            _tmp.parent.mkdir(parents=True, exist_ok=True)
            _tmp.write_bytes(data)
            try:
                rec = participate.media(pdir, _tmp, a.desc, title=a.title,
                                        origin=a.origin or "public")
            finally:
                _tmp.unlink(missing_ok=True)
            _fl = f" ⚠ подозрительных фраз: {len(rec['injection_flags'])}" if rec.get("injection_flags") else ""
            print(f"✓ Добавлен медиа-источник: {rec['id']} — {rec['title']} ({rec.get('chars', 0)} зн. описания){_fl}")
            print(f"Файл: sources/raw/{rec.get('path', '').split('/')[-1]}")
            return
        a.origin = "interview"

    if a.action == "add":
        if getattr(a, "via_browser", False):
            raise core.PfsError("--via-browser работает только с fetch: pfs source fetch <url> --via-browser")
        if getattr(a, "excerpt", False):
            # PRO-59: режим выписки — origin=excerpt с обязательным первоисточником и датой публикации
            missing = [flag for flag, v in (("--text-file", a.text_file), ("--url", a.url),
                                            ("--published", a.published)) if not v]
            if missing:
                raise core.PfsError("Выписка (--excerpt) требует: --text-file <файл с текстом>, --url <первоисточник>, "
                                    "--published ГГГГ-ММ-ДД (дата публикации/среза). Не указано: " + ", ".join(missing))
            if a.origin and a.origin != "excerpt":
                raise core.PfsError("--excerpt задаёт origin=excerpt — уберите --origin или укажите excerpt")
            a.origin = "excerpt"
        # относительные пути резолвятся от каталога проекта, если файла там нет — от cwd (PRO-36)
        is_url = bool(a.target and re.match(r"^https?://", a.target))
        target = a.target if is_url else (str(core.resolve_input(a.target, pdir)) if a.target else None)
        text_path = core.resolve_input(a.text_file, pdir) if a.text_file else None
        text = sources.assert_safe_local(text_path).read_text(encoding="utf-8") if text_path else None
        if not is_url:
            sources.require_origin(pdir, text_path or (Path(target) if target else None), a.url, a.origin)
        rec, new = sources.add(pdir, target, text=text, url=a.url, title=a.title, origin=a.origin or "public",
                               note=a.note, published=a.published, force=a.force, text_path=text_path)
        flag = f" ⚠ подозрительных фраз: {len(rec['injection_flags'])}" if rec.get("injection_flags") else ""
        if rec.get("weak_content"):  # BUG B-01: пустая/навигационная выписка не несёт доказательств
            _why = ("контент почти пуст" if (rec.get("chars") or 0) < 400
                    else "похоже на меню/навигацию без связного текста")
            flag += (" ⚠ {0} ({1} знаков) — сохраните содержимое страницы в файл и "
                     "пересоздайте: pfs source add --text-file <файл>".format(_why, rec.get('chars')))
        _slang = i18n.lang_of(pdir)
        print(i18n.t(_slang, "source_added" if new else "source_dup",
                     sid=rec['id'], title=rec['title'], chars=rec['chars'], flag=flag))
        _date_note(rec, new, _slang)
        if rec.get("external_path"):
            print(i18n.t(_slang, "source_ext_warn", external=rec['external_path'], path=rec['path']))
        if rec.get("broken_404"):
            print(f"⚠ {sources.BROKEN_MARK}: получено тело страницы 404/403 («Page not found»/«404 Not Found») — "
                  "ссылка недействительна, текст не является целевым материалом; замените источник живой "
                  "страницей или выпиской (pfs source add --text-file <файл> --url <ссылка>)")
        if (text_path or (not is_url and target)) and rec.get("path"):
            print(f"Файл: {(pdir / rec['path']).resolve()}")  # копия в sources/raw/ — след в проекте (PRO-58)
    elif a.action == "fetch":
        if getattr(a, "excerpt", False):
            raise core.PfsError("--excerpt работает с add: pfs source add --text-file <файл> --url <ссылка> "
                                "--excerpt --published ГГГГ-ММ-ДД")
        rec, new, channel = sources.fetch(pdir, a.target, title=a.title, origin=a.origin,
                                          note=a.note, published=a.published, force=a.force,
                                          via_browser=getattr(a, "via_browser", False))
        flag = f" ⚠ подозрительных фраз: {len(rec['injection_flags'])}" if rec.get("injection_flags") else ""
        if rec.get("weak_content"):  # BUG B-01: навигационная шелуха вместо контента
            flag += (" ⚠ похоже на навигационную оболочку — проверьте sources/%s: полезного текста "
                     "может не быть; при пустой выписке — pfs source add --text-file <файл> --excerpt" % rec['id'])
        via = sources.VIA_LABELS.get(channel, channel)
        _slang = i18n.lang_of(pdir)
        print(i18n.t(_slang, "source_fetch_added" if new else "source_fetch_dup",
                     sid=rec['id'], title=rec['title'], chars=rec['chars'],
                     via=via, origin=rec['origin'], flag=flag))
        _date_note(rec, new, _slang)
        if rec.get("broken_404"):
            print(f"⚠ {sources.BROKEN_MARK}: канал вернул тело страницы 404/403 с HTTP 200 — ссылка "
                  "недействительна, текст не является целевым материалом; замените источник живой "
                  "страницей или выпиской (pfs source add --text-file <файл> --url <ссылка>)")
    elif a.action == "update":  # BUG B-04: метаданные и текст без ручного редактирования jsonl
        tf = core.resolve_input(a.text_file, pdir) if getattr(a, "text_file", None) else None
        rec = sources.update(pdir, a.target, title=a.title, origin=a.origin, note=a.note, text_file=tf)
        print(f"{rec['id']} обновлено: title={rec['title']!r} origin={rec['origin']}")
        if getattr(a, "text_file", None):
            print(f"Текст: sources/{rec['id']}.md ({rec.get('chars')} зн.), предыдущий — в sources/raw/")
    elif a.action == "list":
        for s in sources.load(pdir):
            print(f"{s['id']} [{s['origin']}/{s['kind']}] {s['title'][:70]} — {s.get('url') or s.get('path') or ''}")
    elif a.action == "show":
        print(sources.show(pdir, a.target, a.max_chars))
    elif a.action == "refresh":
        res = sources.refresh(pdir, a.target, a.max_chars)
        if res.get("verified"):  # PRO-59: первоисточник ответил напрямую — выписка перепроверена
            print("Первоисточник ответил напрямую — выписка перепроверена (origin=public): сила выше C теперь допустима")
        if not res["changed"]:
            print(f"{a.target}: не изменился")
            return
        old = res["old_chars"] if res["old_chars"] is not None else "?"
        print(f'{res["sid"]} обновлён: chars {old}→{res["new_chars"]} '
              f'(sha {res["old_sha8"]}→{res["new_sha8"]}), флагов-инъекций: {res["flags"]}')
        print("```")
        print(res["preview"])
        print("```")
        print(impact.impact_text(impact.impact(pdir, res["sid"]), i18n.lang_of(pdir)))


def _name_note(pdir, ids: list[str], lang: str) -> None:
    for c in claims.load(pdir):
        names = claims.unknown_names(pdir, c) if c["id"] in ids else []
        if names:
            print("⚠ " + i18n.t(lang, "warn_unknown_name", cid=c["id"], names=", ".join(names), sids=", ".join(c["sources"])))


def cmd_claim(a):
    pdir = _p(a)
    if a.action == "add":
        c = claims.add(pdir, a.text, a.kind, _split(a.source), _split(a.from_ref), a.confidence, a.note, a.quote, grade=a.grade, need_quote=True)
        _cl = i18n.lang_of(pdir)
        print(i18n.t(_cl, "claim_recorded", cid=c['id'], kind=i18n.t(_cl, f"kind_{c['kind']}")))
        _name_note(pdir, [c["id"]], _cl)
    elif a.action == "add-batch":
        res = claims.add_batch(pdir, core.resolve_input(a.text, pdir), need_quote=True)
        _bl = i18n.lang_of(pdir)
        print(i18n.t(_bl, "batch_created", n=len(res['created']), m=res['skipped']))
        if res["created"]:
            print(i18n.t(_bl, "batch_new", ids=", ".join(res["created"])))
            _name_note(pdir, res["created"], _bl)
    elif a.action == "list":
        rows = [c for c in claims.load(pdir) if (a.all or c["status"] == "active") and (not a.kind or c["kind"] == a.kind)]
        print(claims.table(rows, i18n.lang_of(pdir)))
    elif a.action == "retract":
        claims.retract(pdir, a.id, a.reason)
        print(impact.impact_text(impact.impact(pdir, a.id), i18n.lang_of(pdir)))
    elif a.action == "rebase":
        ids = [a.id] if a.id else [c["id"] for c in claims.load(pdir) if c["status"] == "active"]
        for cid in ids:
            ch = claims.rebase(pdir, cid)
            if ch:
                print(f"{cid}: {', '.join(ch)}")
    elif a.action == "retag":
        res = claims.retag(pdir, a.from_ref, a.to)
        lang = i18n.lang_of(pdir)
        print(i18n.t(lang, "retag_done", frm=res["from"], to=res["to"], files=res["files"], n=res["replacements"]))
        print(i18n.t(lang, "retag_hint", to=res["to"]))
    elif a.action == "supersede":
        new = claims.supersede(pdir, a.id, a.text, a.kind, _split(a.source) or None, a.confidence, a.reason or "",
                               _split(a.from_ref) if a.from_ref else None, grade=a.grade, note=a.note, quote=a.quote, need_quote=True)
        print(i18n.t(i18n.lang_of(pdir), "claim_superseded", old=a.id, new=new["id"]))
        print(impact.impact_text(impact.impact(pdir, a.id), i18n.lang_of(pdir)))
    elif a.action == "annotate":
        rec = claims.annotate(pdir, a.id, a.note, a.quote)
        print(f"{rec['id']}: " + ("note/quote saved" if i18n.lang_of(pdir) == "en" else "пояснение/цитата записаны"))
    elif a.action == "fix-source":
        rec = claims.fix_source(pdir, a.id, _split(a.source), a.quote)
        lang = i18n.lang_of(pdir)
        print(i18n.t(lang, "fix_source_done", cid=a.id, src=", ".join(rec["sources"])))
        print(i18n.t(lang, "fix_source_hint", cid=a.id))


def cmd_check(a):
    pdir = _p(a)
    # PRO-50: strict продвигает числовые расхождения в ошибки; PRO-47: --six-pager
    # включает линтер содержания six-pager (в --strict — автоматически, если файл есть)
    if a.six_pager or a.strict:  # меморандум: объём в реферате и СОДЕРЖАНИЕ — по текущему тексту
        memo.refresh(pdir / "outputs" / "SIX_PAGER.md", i18n.lang_of(pdir), lights=False)
    res = check.run(pdir, strict=a.strict, sixpager=a.six_pager or a.strict)
    if a.six_pager and not res.get("sixpager_checked"):
        res["warnings"].append(i18n.t(i18n.lang_of(pdir), "warn_doc_missing", name="SIX_PAGER.md"))
    print(json.dumps(res, ensure_ascii=False, indent=2) if a.json else check.report_text(res, i18n.lang_of(pdir)))
    if (a.strict or a.six_pager) and res["errors"]:
        sys.exit(1)


def cmd_review(a):
    pdir = _p(a)
    snap = review.lock(pdir)
    docs = sum(1 for sha in snap["documents"].values() if sha)
    _say(pdir, f"Вердикт review зафиксирован: снимок реестра в outputs/{review.STATE} "
         f"(claims, sources, документов на месте: {docs}/8). Правки реестра после lock "
         "будут помечены «вердикт review устарел» в check/status/export — "
         "после повторной ревизии зафиксируйте снова: pfs review lock.",
         f"Review verdict locked: registry snapshot in outputs/{review.STATE} "
         f"(claims, sources, documents in place: {docs}/8). Registry edits after the lock will be flagged "
         "as a stale review in check/status/export; after another review lock again: pfs review lock.")


def cmd_impact(a):
    pdir = _p(a)
    print(impact.impact_text(impact.impact(pdir, a.id), i18n.lang_of(pdir)))


def cmd_decision(a):
    pdir = _p(a)
    if a.action in ("done", "rebase", "status") and not a.id:
        raise core.PfsError(f"decision {a.action}: --id D### is required (see: pfs decision list)"
                            if i18n.lang_of(pdir) == "en" else
                            f"decision {a.action}: укажите решение через --id D### (список: pfs decision list)")
    if a.action == "add":
        d = decisions.add(pdir, a.title, a.decision, a.owner, _split(a.grounds), a.option, a.metric, a.review,
                          a.trigger, a.commit, _split(a.rejected))
        print(i18n.t(i18n.lang_of(pdir), "decision_recorded", did=d['id']))
    elif a.action == "list":
        print(decisions.table(decisions.load(pdir), i18n.lang_of(pdir)))
    elif a.action == "due":
        print(decisions.due_text(decisions.due(pdir, a.on)))
    elif a.action == "done":
        decisions.update_commitment(pdir, a.id, a.commitment, "done", a.note)
        _say(pdir, "Обязательство выполнено", "Commitment done")
    elif a.action == "rebase":
        ch = ", ".join(decisions.rebase(pdir, a.id, a.note or ""))
        _say(pdir, ch or "Основания актуальны", ch or "Grounds are up to date")
    elif a.action == "status":
        decisions.set_status(pdir, a.id, a.status, a.note or "")
        _say(pdir, "Статус решения обновлён", "Decision status updated")


def cmd_log(a):
    pdir = _p(a)
    if a.usd or a.human_minutes:
        cost.add_manual(pdir, a.message, a.usd, a.human_minutes)
    else:
        core.log(pdir, a.kind, a.message, step=a.step)
    print(i18n.t(i18n.lang_of(pdir), "log_written"))


def cmd_cost(a):
    pdir = _p(a)
    if getattr(a, "plan_month", None):
        cost.set_plan_tariff(pdir, a.plan_month)  # PRO-62: тариф подписки → доля подписки в отчёте
        print(f"Тариф подписки: ${a.plan_month:g}/мес")
    if a.window:
        print(f"Окно учёта: {cost.set_window(pdir, a.since, a.until)}")
    if a.transcript:
        s = cost.record_session(pdir, a.session or Path(a.transcript).stem, Path(a.transcript), a.since, a.until)
        print(_session_line(s))
    elif a.session is not None:  # алиас --transcript с авто-детектом транскрипта в корне проекта (PRO-30)
        path = cost.find_transcript(pdir, a.session)
        s = cost.record_session(pdir, path.stem, path, a.since, a.until)
        print(f"Транскрипт: {path.name}")
        print(_session_line(s))
    print(cost.summary_text(pdir, i18n.lang_of(pdir)))


def _session_line(s: dict) -> str:
    """«Сессия учтена…»: фактическая оплата; для план-сессий — и эквивалент по API-ценам,
    когда он отличается от факта (у обычных сессий он равен факту — хвост не дублируем) (PRO-62)."""
    mark = " (plan)" if any(t.get("plan") for t in s["models"].values()) else ""
    line = f"Сессия учтена{mark}: ${s['usd']:.4f}"
    if mark or s.get("usd_equivalent") != s.get("usd"):
        line += f" · эквивалент по API-ценам ${s['usd_equivalent']:.2f}"
    return line


def cmd_kb(a):
    if a.action == "search":
        pdir = core.project_dir(a.project) if (a.with_project and core.active_slug()) else None
        scenario = a.scenario
        if not scenario:  # сценарий, закреплённый для активного проекта (pfs route)
            try:
                scenario = core.read_json(core.project_dir(a.project) / "project.json", {}).get("scenario")
            except PfsError:
                pass
        for r in kb.search(a.query, pdir, a.k, scenario=scenario):
            print(f"{r['score']:>6}  {r['id']} › {r['section']}  ({r['path']})\n        {r['snippet']}")
    elif a.action == "index":
        _, problems = kb.build_index()
        kb.build_index_en()
        print(f"knowledge/INDEX.md и knowledge/INDEX_EN.md обновлены; карт RU: {len(kb.cards())}; битых связей: {len(problems)}")
        for p in problems[:30]:
            print("  - " + p)
    elif a.action == "show":
        print(kb.card_path(a.query, lang=getattr(a, "lang", "ru")).read_text(encoding="utf-8"))
    elif a.action == "lint":
        problems = kb.lint()
        en = len(list(core.KNOWLEDGE.joinpath("methods_en").glob("*.md")))
        if problems:
            print(f"pfs kb lint: проблем: {len(problems)} (карт RU: {len(kb.cards())}, EN: {en})")
            for p in problems:
                print("  - " + p)
            sys.exit(1)
        print(f"pfs kb lint: OK — карт RU: {len(kb.cards())}, EN: {en}; проблем нет")


def cmd_data(a):
    pdir = _p(a) if core.active_slug() or a.project else None
    path = Path(a.file)
    if a.action == "profile":
        text = data.profile_text(data.profile(path, a.sheet))
        cmd = f"python3 -m tools.pfs data profile {a.file}" + (f" --sheet {a.sheet}" if a.sheet else "")
    elif a.action == "cohort":
        if not a.user or not a.date:  # N-01: флаги обязательны, у stats — другие (--col/--group)
            raise core.PfsError("cohort: укажите --user <столбец пользователя> и --date <столбец даты>, "
                                "например: pfs data cohort df.csv --user user_id --date dt "
                                "(--col/--group — это флаги stats)")
        text = data.cohort_text(data.cohort_retention(path, a.user, a.date, a.sheet))
        cmd = f"python3 -m tools.pfs data cohort {a.file} --user {a.user} --date {a.date}"
    elif a.action == "funnel":
        if not (a.steps or "").strip():
            raise core.PfsError("funnel: укажите шаги --steps шаг1,шаг2,шаг3")
        text = data.funnel_text(data.funnel(path, a.steps, a.user or "user_id", a.date, a.sheet))
        cmd = f"python3 -m tools.pfs data funnel {a.file} --steps {a.steps}"
        if a.user and a.user != "user_id":
            cmd += f" --user {a.user}"
        if a.date:
            cmd += f" --date {a.date}"
        if a.sheet:
            cmd += f" --sheet {a.sheet}"
    else:
        if not (a.col or "").strip():
            raise core.PfsError("stats: укажите столбец --col имя_столбца")
        text = data.stats_text(data.stats(path, a.col, a.group, a.sheet))
        cmd = f"python3 -m tools.pfs data stats {a.file} --col {a.col}"
        if a.group:
            cmd += f" --group {a.group}"
        if a.sheet:
            cmd += f" --sheet {a.sheet}"
    print(text)
    if pdir and a.save:
        text = phrases_en.tr(text, _OUT_LANG)  # файл анализа — на языке проекта, как и вывод
        print(f"Сохранено: {data.save_analysis(pdir, a.save, text, cmd)}")


def cmd_interview(a):
    pdir = _p(a)
    if a.action == "guide":
        # --topic необязателен (как и написано в доках): без темы гайд строится по персоне
        topic = (a.topic or "").strip() or (a.persona or "").strip()
        print(f"Гайд: {participate.guide(pdir, a.persona, topic)}")
    else:
        if not a.file:
            raise core.PfsError("interview save: укажите файл транскрипта/выжимки")
        rec = participate.save_synthetic(pdir, Path(a.file), a.persona, a.title)
        print(f'{rec["id"]} [синтетика] зарегистрирован — только гипотезы '
              "(facts на синтетике инструмент не примет)")


def cmd_media(a):
    pdir = _p(a)
    path = core.resolve_input(a.file, pdir)
    rec = participate.media(pdir, path, a.desc, a.title, a.origin)
    print(f'{rec["id"]} [{rec["kind"]}] зарегистрирован: raw-файл и описание добавлены')
    print(f"Файл: {path.resolve()}")


def cmd_ux(a):
    pdir = _p(a)
    path = participate.ux_scaffold(pdir, a.source_id, a.focus or "")
    print(f"Каркас разбора: {path} (выводы — только по материалу {a.source_id})")


def cmd_ab(a):
    """Дизайн A/B-теста (PRO-71): документ по M-ab-test-design-template + чек-лист
    M-ab-test-checklist + контекст AI-ревьюера M-ai-experiment-review-context."""
    pdir = _p(a)
    lang = i18n.lang_of(pdir)
    res = ab.design(pdir, hypothesis=a.hypothesis, metric=a.metric, proxy=a.proxy, guardrail=a.guardrail,
                    baseline=a.baseline, mde=a.mde, alpha=a.alpha, power=a.power,
                    traffic=a.traffic, share=a.share, rules=a.rules, split_system=a.split_system)
    for key, label in (("design", "Дизайн A/B-теста (M-ab-test-design-template)"),
                       ("checklist", "Чек-лист запуска (M-ab-test-checklist)"),
                       ("ai_review", "Контекст AI-ревьюера (M-ai-experiment-review-context)")):
        print(f"{label}: {res[key]}")
    if not ab.claim_hypotheses(pdir):
        print(i18n.t(lang, "ab_no_hypothesis"))


def cmd_route(a):
    try:
        pdir = core.project_dir(a.project)
    except PfsError:  # нет активного проекта или указатель битый — маршрут по тексту запроса
        if a.project:
            raise
        pdir = None
    req = a.request or (core.read_json(pdir / "project.json", {}).get("question") if pdir else "")
    res = route.route(req, a.override, a.economy, pdir)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    lang = i18n.lang_of(pdir) if pdir else kb.query_lang(req or "")
    print(route.route_text(res, lang))
    print("Cards by step:" if lang == "en" else "Карты по шагам:")
    for stage in kb.STAGE_CARDS:
        print(f"  {stage}: {', '.join(kb.cards_for(stage))}")


def cmd_models(a):
    if a.action == "show":
        print(models.table(i18n.active_lang()))
    elif a.action == "pick":
        print(json.dumps(models.pick(a.task, economy=a.economy, critical=a.critical), ensure_ascii=False, indent=2))
    elif a.action == "escalate":
        pdir = core.project_dir(a.project) if core.active_slug() else None
        print(json.dumps(models.escalate(pdir, a.task, a.reason or "повторная ошибка проверки"), ensure_ascii=False, indent=2))
    elif a.action == "use":
        models.use_profile(a.task)
        print(f"Активный профиль: {a.task}. Синхронизация субагентов: {models.sync_agents() or 'без изменений'}")
    elif a.action == "sync":
        print(models.sync_agents() or "Модели субагентов уже соответствуют config/models.json")


def cmd_roadmap(a):
    """Роудмап в xlsx (PRO-70): «по проектам» + «по фичам/по проектам» из 04/roadmap.json."""
    pdir = _p(a)
    path = roadmap.run(pdir, spec=a.spec, granularity=a.granularity)
    print(i18n.t(i18n.lang_of(pdir), "roadmap_sheets", path=path.resolve()))



def cmd_audit(a):
    """Оценка готового пакета по 120 критериям → outputs/08_audit.md и .json."""
    res = audit.write(_p(a))
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        en = res["lang"] == "en"
        print((f"Audit: {res['pass']}/{res['total']} met, {res['fail']} not met, {res['limit']} need the customer" if en else
               f"Оценка: выполнено {res['pass']} из {res['total']}, не выполнено {res['fail']}, нужен заказчик — {res['limit']}"))
        for i in res["items"]:
            if i["status"] != "pass":
                print(f"{'✖' if i['status'] == 'fail' else '…'} {i['id']} {i['title']}: {i['basis'] or '—'}")
        print("outputs/08_audit.md")
    if a.min is not None and res["pass"] < a.min:
        sys.exit(1)


def cmd_export(a):
    pdir = _p(a)
    # снимки сравниваются ДО сборки; «⚠ » для review-пометки — на месте вывода
    for w in export.freshness_warnings(pdir) + [f"⚠ {w}" for w in review.stale_warnings(pdir)]:
        print(w)
    if a.deck:
        print(i18n.t(i18n.lang_of(pdir), "deck_path", path=export.build_deck(pdir)))
        return
    if a.six_pager:
        lang = i18n.lang_of(pdir)  # PRO-79: язык six-pager = язык проекта
        if a.format:  # формат запоминается в project.json → six_pager_format
            memo.set_fmt(pdir, a.format)
        sp_out = export.build_six_pager(pdir, with_calcs=not a.no_calcs, lang=lang)
        if lang == "en":  # основной документ EN-проекта живёт в SIX_PAGER.md (его читает линтер и комитет)
            target = pdir / "outputs" / "SIX_PAGER.md"
            if sp_out != target and sp_out.exists():
                sp_out.rename(target)
            sp_out = target
        print(f"Six-pager: {sp_out}")
        print(i18n.t(lang, "data_pack_path", path=(pdir / "outputs" / "six_pager_pack.md").resolve()))  # PRO-46: вход писателя
        if a.en and lang != "en":  # EN-версия в одном вызове: каркас на английском, секции пишет writer (PRO-53)
            print(f"Six-pager EN: {export.build_six_pager(pdir, with_calcs=not a.no_calcs, lang='en')}")
    else:
        print(i18n.t(i18n.lang_of(pdir), "report_path", path=export.build(pdir)))
    try:  # PRO-70: экспорт вместе со стратегией обновляет и роудмап; нет 04/roadmap.json — не мешаем
        print(i18n.t(i18n.lang_of(pdir), "roadmap_path", path=roadmap.run(pdir)))
    except core.PfsError:
        pass
    export.save_state(pdir)  # реестр попадает в REPORT/SIX_PAGER — фиксируем снимок после сборки


def cmd_calc(a):
    pdir = _p(a)
    if a.which == "scaffold":
        _, found, total = calc.scaffold(pdir)
        _say(pdir, f"Каркас calcs.json: {found}/{total} чисел найдено в 02/04/06/07; "
             "null-поля допишите вручную, затем pfs calc all",
             f"calcs.json scaffold: {found}/{total} numbers found in 02/04/06/07; "
             "fill the null fields by hand, then run pfs calc all")
        return
    for p in calc.run(pdir, a.which):
        _say(pdir, f"{'Таблица' if p.suffix == '.md' else 'Excel-приложение'}: {p}",
             f"{'Table' if p.suffix == '.md' else 'Excel workbook'}: {p}")


def cmd_docx(a):
    pdir = core.project_dir(a.project) if (core.active_slug() or a.project) else None
    src = core.resolve_input(a.file, pdir)
    if not src.exists():
        raise core.PfsError(f"Файл не найден: {src.resolve()}")
    out = docx.convert(src, Path(a.out) if a.out else None)
    print(f"DOCX: {out.resolve()}")


def cmd_finish(a):
    pdir = _p(a)
    # PRO-54: six-pager RU и EN собираются всегда (без вопроса пользователя); --no-en отключает EN
    res = finish.run(pdir, no_deck=a.no_deck, en=not a.no_en, no_pdf=a.no_pdf)
    # предупреждения о несвежем реестре печатает summary_text (PRO-41: без дублей)
    print(check.report_text(res["check"], i18n.lang_of(pdir)))
    print(finish.summary_text(res, i18n.lang_of(pdir)))


DIST_NAME = "product-factory-strategist"  # имя пакета в importlib.metadata (PRO-44)
_DEFAULT = object()  # маркер «не передано» для параметров install_lines


def _dist_info(name: str = DIST_NAME) -> tuple[str | None, Path | None]:
    """Версия и путь до dist-info установленного пакета; (None, None), если пакет не установлен."""
    try:
        dist = importlib.metadata.distribution(name)
    except importlib.metadata.PackageNotFoundError:
        return None, None
    path = getattr(dist, "_path", None)  # PathDistribution: каталог dist-info в site-packages
    if path is None:  # нестандартный Distribution — ищем dist-info по sys.path
        norm = re.sub(r"[^A-Za-z0-9.]+", "_", name)
        for entry in sys.path:
            if entry and os.path.isdir(entry):
                hits = sorted(Path(entry).glob(f"{norm}-*.dist-info"))
                if hits:
                    path = hits[0]
                    break
    return dist.version, (Path(path) if path else None)


def install_mode(dist_path: Path | None, mod_file: Path) -> str:
    """Способ установки: editable (код вне site-packages), venv (код рядом с dist-info), source (без dist-info)."""
    if dist_path is None:
        return "source"
    mod_root = Path(mod_file).resolve().parents[2]  # tools/pfs/cli.py → корень пакета или site-packages
    return "venv" if mod_root == Path(dist_path).resolve().parent else "editable"


def install_lines(mod_file=_DEFAULT, dist_path=_DEFAULT, version=_DEFAULT,
                  pfs_path=_DEFAULT, projects_dir=_DEFAULT) -> list[str]:
    """Строки блока «Установка» для pfs doctor (PRO-44): режим, which pfs, PATH, projects dir, версия."""
    if mod_file is _DEFAULT:
        mod_file = Path(__file__).resolve()
    if dist_path is _DEFAULT or version is _DEFAULT:
        version_, dist_path_ = _dist_info()
        if dist_path is _DEFAULT:
            dist_path = dist_path_
        if version is _DEFAULT:
            version = version_
    if pfs_path is _DEFAULT:
        pfs_path = shutil.which("pfs")
    if projects_dir is _DEFAULT:
        projects_dir = core.projects_dir()
    mode = install_mode(dist_path, mod_file)
    lines = [
        f"Установка: {mode}; версия: {version or 'нет (пакет не установлен)'}",
        f"  pfs: {pfs_path or 'нет в PATH'}",
    ]
    if pfs_path:
        lines.append("  PATH: ok (каталог с pfs есть в PATH)")
    else:
        hint = Path(sys.executable).resolve().parent
        lines.append(f"  PATH: pfs не найден — проверьте, что bin-каталог окружения есть в PATH ({hint})")
        local = Path.home() / ".local" / "bin"
        if (local / "pfs").exists():
            lines.append(f"  PATH: pfs есть в {local}, но каталог не в PATH — добавьте его в PATH")
    lines += [f"  Python: {sys.executable}", f"  Projects dir: {projects_dir}"]
    return lines


def cmd_doctor(a):
    # install.sh --lang en; без переменной — язык активного проекта
    lang = os.environ.get("PFS_LANG", "").lower() or i18n.active_lang()
    en = lang == "en"

    global _OUT_LANG
    _OUT_LANG = lang

    def L(ru: str, eng: str) -> str:
        return eng if en else ru

    ok = sys.version_info >= (3, 9)
    print(f"Python {sys.version.split()[0]}: {'ok' if ok else L('нужен 3.9+', 'needs 3.9+')}")
    for line in install_lines():
        print(line)
    print(f"pdftotext: {L('есть', 'yes') if shutil.which('pdftotext') else L('нет (PDF: pip install pypdf или brew install poppler)', 'no (PDF: pip install pypdf or brew install poppler)')}")
    from . import docx as _docx
    print(f"LibreOffice (PDF six-pager): {L('есть', 'yes') if _docx.soffice_path() else L('нет или не запускается (brew install --cask libreoffice / apt install libreoffice-writer)', 'missing or does not start (brew install --cask libreoffice / apt install libreoffice-writer)')}")
    try:
        import pypdf  # type: ignore  # noqa: F401
        print(L("pypdf: есть", "pypdf: yes"))
    except ImportError:
        print(L("pypdf: нет (необязательно)", "pypdf: no (optional)"))
    # PRO-59: HTTPS-проверка окружения — TLS-цепочка certifi → truststore → SSL_CERT_FILE
    probes = extract.https_probe()
    line = ", ".join(f"{host}: {status}" for host, status in probes)
    if any(status == "ssl" for _, status in probes):
        print(f"⚠ HTTPS: {line}")
        print(f"  {extract.cert_fix_hint()}")
    elif all(status == "net" for _, status in probes):
        print(f"HTTPS: {line} — " + L("сеть недоступна, TLS-проверка пропущена", "network unavailable, TLS check skipped"))
    else:
        print(f"HTTPS: {line}")
    projects = project.list_projects()
    active = core.active_slug()
    print(L(f"Карт в базе знаний: {len(kb.cards())}; проектов: {len(projects)}; активный: {active}",
            f"Knowledge cards: {len(kb.cards())}; projects: {len(projects)}; active: {active}"))
    if active and active not in {p["slug"] for p in projects}:
        # PRO-67: закоммиченный .active с чужим slug'ом ломал чистый клон
        print(f"⚠ Активный проект '{active}' не найден в {core.projects_dir()} — указатель projects/.active битый")
        if getattr(a, "fix", False):
            core.clear_active()
            print("  исправлено: указатель сброшен — создайте проект (pfs new) или выберите (pfs use <slug>)")
        else:
            print("  исправление: pfs doctor --fix")
    print(L("Профиль моделей", "Model profile") + f": {models.load().get('active_profile')}")
    problems = 0
    for meta in projects:
        issues = sources.audit(core.projects_dir() / meta["slug"])
        if issues:
            problems += len(issues)
            print(f"⚠ Реестр источников [{meta['slug']}]:")
            for i in issues:
                print(f"  - {i}")
    if problems:
        print(f"Реестры источников: проблем {problems} — записи без файла пересоздайте (pfs source add), "
              "файлы-сироты и дубли ID/URL разберите вручную (см. выше)")
    else:
        print(L(f"Реестры источников: ok ({len(projects)} проектов)", f"Source registries: ok ({len(projects)} projects)"))


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="pfs", description="Инструменты агента «Стратег Фабрики продуктов»")
    ap.add_argument("--project", help="slug проекта (по умолчанию активный)")
    sp = ap.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("new", help="создать проект | create a project"); s.add_argument("title"); s.add_argument("question")
    s.add_argument("--slug")
    s.add_argument("--lang", choices=["ru", "en"], default="ru",
                   help="язык проекта (PRO-57): messages, templates and quality-gate headings; ru по умолчанию")
    s.set_defaults(f=cmd_new)
    s = sp.add_parser("lang", help="язык проекта: показать или переключить ru|en (PRO-57)")
    s.add_argument("value", nargs="?", choices=["ru", "en"], help="без значения — показать текущий")
    s.set_defaults(f=cmd_lang)
    s = sp.add_parser("use", help="сделать проект активным"); s.add_argument("slug"); s.set_defaults(f=cmd_use)
    sp.add_parser("list", help="список проектов").set_defaults(f=cmd_list)
    s = sp.add_parser("status", help="где остановились"); s.add_argument("--brief", action="store_true"); s.set_defaults(f=cmd_status)
    s = sp.add_parser("step", help="отметить шаг",
                      epilog='примеры: pfs step intake done --next sources · pfs step situation done --next options · pfs step status',
                      formatter_class=argparse.RawDescriptionHelpFormatter)
    s.add_argument("step"); s.add_argument("status")
    s.add_argument("--note"); s.add_argument("--next", help="следующий шаг (имя); например: --next sources")
    s.set_defaults(f=cmd_step)
    s = sp.add_parser("ask", help="вопрос руководителю (пауза)"); s.add_argument("question"); s.add_argument("--options"); s.set_defaults(f=cmd_ask)
    s = sp.add_parser("answer", help="ответ руководителя"); s.add_argument("answer"); s.set_defaults(f=cmd_answer)
    s = sp.add_parser("question", help="открытый вопрос/пробел"); s.add_argument("text"); s.add_argument("--close", action="store_true"); s.set_defaults(f=cmd_question)
    s = sp.add_parser("gap", help="пробелы исследования: list / close"); s.add_argument("action", choices=["list", "close"])
    s.add_argument("num", nargs="?", type=int, help="номер пробела (pfs gap list)")
    s.add_argument("--claim", help="утверждение C###, закрывающее пробел")
    s.add_argument("--note", help="чем закрыт: короткое пояснение")
    s.set_defaults(f=cmd_gap)

    s = sp.add_parser("source", help="источники (add/fetch/list/show/refresh)")
    s.add_argument("action", choices=["add", "fetch", "list", "show", "refresh", "update"],
                   help="fetch — недоступный URL (403/SSL/JS/таймаут): прямой запрос → r.jina.ai → web.archive.org; "
                        "JS-страница — fetch --via-browser; полный фейл — выписка: add --text-file --origin excerpt")
    s.add_argument("target", nargs="?",
                   help="URL или файл; относительный путь: сначала каталог проекта, затем cwd")
    s.add_argument("--media", action="store_true",
                   help="скачать медиа-файл (изображение/аудио/видео ≤100 МБ) по URL в sources/raw/ и зарегистрировать; требует --desc")
    s.add_argument("--desc", help="описание медиа «что видно/слышимо» — обязательно для --media (агент не смотрит медиа сам)")
    s.add_argument("--interview", action="store_true",
                   help="зарегистрировать страницу с транскриптом интервью (origin=interview)")
    s.add_argument("--text-file", help="файл с текстом выписки (путь: каталог проекта → cwd); с update — заменяет содержимое источника")
    s.add_argument("--url"); s.add_argument("--title")
    s.add_argument("--origin", help="public | excerpt (выписка, первоисточник недоступен) | own | interview | synthetic | agent; "
                                    "для fetch по умолчанию: public при прямом успехе, excerpt при фолбэке (reader/архив)")
    s.add_argument("--excerpt", action="store_true",
                   help="режим выписки (только add): origin=excerpt, обязательны --text-file, --url и --published; "
                        "сила утверждений по выписке — не выше C, пока первоисточник не перепроверен "
                        "(pfs source refresh снимает пометку)")
    s.add_argument("--via-browser", action="store_true",
                   help="только fetch: отрендерить JS-страницу через Playwright (если установлен); "
                        "нет Playwright — команда установки и фолбэк --excerpt")
    s.add_argument("--note"); s.add_argument("--published"); s.add_argument("--force", action="store_true")
    s.add_argument("--max-chars", type=int, default=4000, help="лимит знаков превью (show/refresh)")
    s.set_defaults(f=cmd_source)

    s = sp.add_parser("claim", help="утверждения")
    s.add_argument("action", choices=["add", "add-batch", "list", "retract", "supersede", "rebase", "retag",
                                      "fix-source", "annotate"],
                   help="annotate — дописать происхождение (--note) или цитату (--quote), не меняя утверждение; add-batch — пачка из JSONL-файла или stdin «-» (text/kind/source/grade/quote/from); "
                        "невалидная строка отменяет весь батч; retag — перенумерация тегов [C###] "
                        "во всех outputs одной командой (--from C003 --to C059) с журналом; "
                        "fix-source — перепривязка утверждения к верному источнику с перепроверкой "
                        "цитаты (--id C008 --source S012 [--quote «дословная цитата»], PRO-50)")
    s.add_argument("text", nargs="?"); s.add_argument("--id"); s.add_argument("--kind", choices=claims.KINDS)
    s.add_argument("--source"); s.add_argument("--from", dest="from_ref"); s.add_argument("--to")
    s.add_argument("--confidence", default="medium")
    s.add_argument("--note"); s.add_argument("--quote"); s.add_argument("--reason"); s.add_argument("--all", action="store_true")
    s.add_argument("--grade", choices=claims.GRADES, help="сила доказательства A–D")
    s.set_defaults(f=cmd_claim)

    s = sp.add_parser("check", help="контроль качества"); s.add_argument("--json", action="store_true")
    s.add_argument("--strict", action="store_true")
    s.add_argument("--six-pager", action="store_true",
                   help="линтер содержания SIX_PAGER.md (PRO-47): структура эталона, объём, "
                        "остатки шаблона, таблицы, служебные ID, арифметика, сноски, язык")
    s.set_defaults(f=cmd_check)
    s = sp.add_parser("review", help="lock вердикта review: снимок реестра после ревизии (PRO-27)")
    s.add_argument("action", choices=["lock"],
                   help="lock — sha256 claims/sources и документов 00–07 в outputs/.review_state.json; "
                        "правки реестра после lock дают «⚠ вердикт review устарел» в check/status/export; "
                        "повторный lock после ревизии снимает предупреждение")
    s.set_defaults(f=cmd_review)
    s = sp.add_parser("impact", help="что затронет изменение"); s.add_argument("id"); s.set_defaults(f=cmd_impact)

    s = sp.add_parser("decision", help="решения"); s.add_argument("action", choices=["add", "list", "due", "done", "status", "rebase"])
    s.add_argument("--id"); s.add_argument("--title"); s.add_argument("--decision"); s.add_argument("--owner"); s.add_argument("--grounds")
    s.add_argument("--option"); s.add_argument("--rejected"); s.add_argument("--metric", action="append")
    s.add_argument("--review"); s.add_argument("--trigger", action="append"); s.add_argument("--commit", action="append")
    s.add_argument("--commitment"); s.add_argument("--status"); s.add_argument("--note"); s.add_argument("--on")
    s.set_defaults(f=cmd_decision)

    s = sp.add_parser("log", help="запись в журнал / ручная стоимость"); s.add_argument("message")
    s.add_argument("--kind", default="action"); s.add_argument("--step"); s.add_argument("--usd", type=float, default=0.0)
    s.add_argument("--human-minutes", type=float, default=0.0); s.set_defaults(f=cmd_log)
    s = sp.add_parser("cost", help="стоимость"); s.add_argument("--transcript", help="транскрипт Claude Code (jsonl) или сессия OpenCode (session.json)")
    s.add_argument("--plan-month", type=float, help="фактический тариф подписки, USD/мес — отдельно показать долю подписки проекта (PRO-62)")
    s.add_argument("--session", nargs="?", const="", default=None,
                   help="ID сессии (при --transcript) или транскрипт: путь/часть имени "
                        "(*_session.json / *.jsonl в корне проекта; без --transcript — алиас с авто-детектом, "
                        "без значения — самый свежий)")
    s.add_argument("--since", help="ISO-время начала задачи (UTC), учитывать сообщения после него")
    s.add_argument("--until", help="ISO-время окончания задачи (UTC)")
    s.add_argument("--window", action="store_true", help="сохранить --since/--until в project.json (хук Stop будет их соблюдать)")
    s.set_defaults(f=cmd_cost)

    s = sp.add_parser("kb", help="база знаний"); s.add_argument("action", choices=["search", "index", "show", "lint"]); s.add_argument("query", nargs="?")
    s.add_argument("-k", type=int, default=8); s.add_argument("--with-project", action="store_true")
    s.add_argument("--lang", choices=["ru", "en"], default="ru")
    s.add_argument("--scenario", choices=list(route.SCENARIOS), help="search: сценарий (по умолчанию — закреплённый в проекте)")
    s.set_defaults(f=cmd_kb)

    s = sp.add_parser("data", help="анализ таблиц (profile/cohort/funnel/stats)")
    s.add_argument("action", choices=["profile", "cohort", "funnel", "stats"],
                   help="profile — паспорт таблицы; cohort — удержание; funnel — воронка; stats — статистика столбца")
    s.add_argument("file")
    s.add_argument("--sheet", help="лист Excel")
    s.add_argument("--user", help="столбец пользователя (cohort/funnel); для cohort обязателен вместе с --date")
    s.add_argument("--date", help="столбец даты (cohort/funnel)")
    s.add_argument("--steps", help="шаги воронки через запятую: visit,signup,pay")
    s.add_argument("--col", help="числовой столбец для stats")
    s.add_argument("--group", help="столбец группировки для stats")
    s.add_argument("--save", help="имя файла в analysis/")
    s.set_defaults(f=cmd_data)

    s = sp.add_parser("interview", help="гайд интервью и синтетические респонденты")
    s.add_argument("action", choices=["guide", "save"],
                   help="guide — каркас вопросов; save — транскрипт ИИ-респондента как источник")
    s.add_argument("file", nargs="?", help="файл транскрипта/выжимки (для save)")
    s.add_argument("--persona", required=True, help="персона ИИ-респондента, напр. «Родитель 7–12»")
    s.add_argument("--topic", help="тема интервью (для guide)")
    s.add_argument("--title", help="заголовок источника (для save)")
    s.set_defaults(f=cmd_interview)

    s = sp.add_parser("media", help="медиа-файл как источник: raw-копия + описание")
    s.add_argument("action", choices=["add"], help="add — зарегистрировать")
    s.add_argument("file", help="путь к изображению/аудио/видео (относительный: каталог проекта → cwd)")
    s.add_argument("--desc", required=True, help="что видно/слышимо, без домыслов")
    s.add_argument("--title", help="заголовок источника")
    s.add_argument("--origin", default="own", help="public | own | interview | synthetic | agent")
    s.set_defaults(f=cmd_media)

    s = sp.add_parser("ux", help="каркас UX-разбора источника")
    s.add_argument("action", choices=["scaffold"], help="scaffold — создать analysis/ux_<S###>.md")
    s.add_argument("source_id", help="S### — источник с материалом разбора")
    s.add_argument("--focus", help="фокус разбора, напр. «онбординг»")
    s.set_defaults(f=cmd_ux)

    s = sp.add_parser("ab", help="дизайн A/B-теста: документ по шаблону + чек-лист запуска + контекст AI-ревьюера")
    s.add_argument("--hypothesis", help="C### — гипотеза из реестра (по умолчанию первая активная гипотеза/прогноз или «Гипотеза 1» из 06)")
    s.add_argument("--metric", help="целевая метрика (для доли и ratio — числитель/знаменатель)")
    s.add_argument("--proxy", help="прокси-метрика — помогает заметить эффект раньше")
    s.add_argument("--guardrail", help="защитная метрика и порог недопустимого вреда")
    s.add_argument("--baseline", type=float, help="базовое значение целевой метрики, доля 0<p<1, напр. 0.018")
    s.add_argument("--mde", type=float, help="минимальный обнаружимый эффект в абсолютных долях, напр. 0.01")
    s.add_argument("--alpha", type=float, default=0.05, help="уровень значимости (по умолчанию 0.05)")
    s.add_argument("--power", type=float, default=0.8, help="мощность (по умолчанию 0.8)")
    s.add_argument("--traffic", type=float, help="суточный трафик подходящей аудитории (для расчёта длительности)")
    s.add_argument("--share", type=float, default=0.5, help="доля трафика на тестовую группу (по умолчанию 0.5)")
    s.add_argument("--rules", help="правила решения: порог успеха; отказ; неясный результат")
    s.add_argument("--split-system", help="система сплитования и идентификатор, напр. «Experimentus, ID=user_id»")
    s.set_defaults(f=cmd_ab)

    s = sp.add_parser("route", help="выбор сценария и моделей"); s.add_argument("request", nargs="?")
    s.add_argument("--override"); s.add_argument("--economy", action="store_true"); s.add_argument("--json", action="store_true")
    s.set_defaults(f=cmd_route)
    s = sp.add_parser("models", help="модели под задачи"); s.add_argument("action", choices=["show", "pick", "escalate", "use", "sync"], nargs="?", default="show")
    s.add_argument("task", nargs="?"); s.add_argument("--economy", action="store_true"); s.add_argument("--critical", action="store_true")
    s.add_argument("--reason"); s.set_defaults(f=cmd_models)

    s = sp.add_parser("export", help="собрать REPORT.md, SIX_PAGER.md или deck.html")
    s.add_argument("--deck", action="store_true", help="HTML-дека 16:9 из SIX_PAGER.md")
    s.add_argument("--six-pager", action="store_true",
                   help="six-pager + Excel-приложения: 6 Pager Gate 1 (новые проекты), меморандум "
                        "narrative memo с оформлением по ГОСТ 7.32 или прежний FAQ-1…6")
    s.add_argument("--format", choices=["gate", "memo", "faq"],
                   help="формат six-pager: gate — 6 Pager защиты Gate 1 (Executive Summary, Press Release, "
                        "FAQ 1–6), memo — меморандум (narrative memo, ГОСТ 7.32), faq — FAQ-1…6; "
                        "запоминается в project.json")
    s.add_argument("--en", action="store_true",
                   help="вместе с --six-pager собрать EN-версию (SIX_PAGER_EN.md): каркас на английском, "
                        "секции пишет six-pager-writer из того же пакета данных (spec: SIX_PAGER_PROMPT_EN.md)")
    s.add_argument("--no-calcs", action="store_true", help="не перегенерировать Excel")
    s.set_defaults(f=cmd_export)
    s = sp.add_parser("calc", help="Excel-приложения: юнит-экономика, модель роста, когорты, рынок")
    s.add_argument("which", nargs="?", default="all",
                   choices=["all", "unit-econ", "growth", "cohort", "market", "options", "scaffold"],
                   help="scaffold — каркас calcs.json из 02/04/06/07 (null — дописать вручную); options — взвешенный скоринг вариантов 03 (таблица + лист Excel)")
    s.set_defaults(f=cmd_calc)
    s = sp.add_parser("docx", help="Markdown → DOCX (без зависимостей)")
    s.add_argument("file", help=".md файл (относительный путь: каталог проекта → cwd)"); s.add_argument("--out")
    s.set_defaults(f=cmd_docx)
    s = sp.add_parser("roadmap", help="роудмап в xlsx: «по проектам» и «по фичам/по проектам» (PRO-70)")
    s.add_argument("--spec", help="файл-спецификация roadmap.json (по умолчанию projects/<slug>/roadmap.json; "
                                  "путь: каталог проекта → cwd); без него — этапы outcome-роадмапа из 04")
    s.add_argument("--granularity", choices=["week", "month", "quarter"],
                   help="шаг колонок-периодов с заливкой (по умолчанию quarter)")
    s.set_defaults(f=cmd_roadmap)
    s = sp.add_parser("audit", help="оценка готового пакета по 120 критериям (outputs/08_audit.md); группа L — из outputs/audit_expert.json")
    s.add_argument("--json", action="store_true", help="результат в JSON")
    s.add_argument("--min", type=int, help="код выхода 1, если выполнено меньше N критериев")
    s.set_defaults(f=cmd_audit)
    s = sp.add_parser("next", help="что решать сейчас: шаг, обязательства, устаревшие источники (с командой refresh), пересмотры, открытые вопросы")
    s.set_defaults(f=cmd_next)
    s = sp.add_parser("questions", help="вопросные блоки шага (настраиваемость стратегии)")
    s.add_argument("block", nargs="?", default=None, help="шаг или id блока, напр. options-criteria; без аргумента — обзор всех шагов")
    s.set_defaults(f=cmd_questions)
    s = sp.add_parser("finish", help="собрать финальный пакет одной цепочкой: Excel → REPORT → six-pager RU и EN → DOCX → deck (конец прогона)")
    s.add_argument("--no-deck", action="store_true", help="не собирать HTML-деку")
    s.add_argument("--no-pdf", action="store_true",
                   help="не собирать PDF six-pager (по умолчанию — через LibreOffice, если установлен)")
    s.add_argument("--en", action="store_true",
                   help="устарел: EN-версия six-pager собирается всегда (PRO-54); оставлен для совместимости")
    s.add_argument("--no-en", action="store_true", help="не собирать EN-версию six-pager (SIX_PAGER_EN.md + DOCX)")
    s.set_defaults(f=cmd_finish)
    s = sp.add_parser("doctor", help="проверка установки, окружения и реестров источников")
    s.add_argument("--fix", action="store_true",
                   help="автоисправление: сбросить битый указатель активного проекта (PRO-67)")
    s.set_defaults(f=cmd_doctor)
    return ap


def _out_lang(args) -> str:
    """Язык вывода команды: --lang у pfs new, проект из --project, иначе активный проект; по умолчанию ru."""
    try:
        if getattr(args, "cmd", "") == "new":
            return args.lang
        slug = getattr(args, "project", None)
        return i18n.lang_of(core.projects_dir() / slug) if slug else i18n.active_lang()
    except Exception:  # язык не должен мешать команде и сообщению об ошибке
        return "ru"


def main(argv: list[str] | None = None) -> int:
    if argv is None and len(sys.argv) == 1:
        # дружелюбный запуск без аргументов: краткая шпаргалка вместо usage-ошибки
        import importlib.metadata
        ver = "?"

        try:
            ver = importlib.metadata.version("product-factory-strategist")
        except Exception:
            pass
        print(f"Strategist CLI (pfs) v{ver} — стратег-агент для цифровых продуктов")
        print()
        print("Быстрый старт:")
        print("  pfs new \"<название>\" \"<запрос дословно>\"   # новый проект")
        print("  pfs list / status / next                  # где остановились, что решать")
        print("  pfs finish                                # финальный пакет одной цепочкой")
        print()
        print("Полная справка: pfs --help | Сценарий под задачу: pfs route \"<запрос>\"")
        return 0
    args = build_parser().parse_args(argv)
    global _OUT_LANG
    _OUT_LANG = _out_lang(args)
    try:
        args.f(args)
    except PfsError as exc:
        # PRO-57: язык активного проекта, если определим — иначе ru (сообщение об ошибке без трейсбека)
        print(i18n.t(_OUT_LANG, "error_prefix", msg=exc), file=sys.stderr)
        return 2
    return 0
