"""pfs finish — командная цепочка до финального пакета (PRO-31).

Проблема: пакет собирали вручную шестью разрозненными вызовами, и порядок легко
нарушить — REPORT экспортировали ДО Excel, Приложение E оставалось пустым, а
реестр утверждений в отчёте обрезался до свежих правок. Одна команда фиксирует
порядок: автопроверка check → calc all → REPORT → SIX_PAGER → снимок реестра →
DOCX → deck (→ EN-черновик six-pager) → сводка «что собрано + что устарело».
Повторный вызов идемпотентен: те же файлы пересобираются из текущего реестра.
"""
from __future__ import annotations

import os
from pathlib import Path

from . import calc, check, core, docx, export, i18n, memo, sixpager_lint


def run(pdir: Path, no_deck: bool = False, en: bool = True, no_pdf: bool = False) -> dict:
    """Собрать финальный пакет в правильном порядке.

    Затвор строгий: перед сборкой выполняется pfs check (--strict: «серьёзное
    расхождение» чисел с источником и выдуманные цитаты — тоже ошибки, PRO-50),
    и ЛЮБАЯ его ошибка останавливает сборку; линтер содержания six-pager включён
    для существующего документа (PRO-47); предупреждения сборке не мешают.
    Пакет из невалидного реестра не собираем.
    PRO-54: EN-версия six-pager собирается всегда (en=True по умолчанию;
    en=False / CLI --no-en отключает). PRO-46: текст six-pager пишет субагент
    six-pager-writer, поэтому finish НЕ пересобирает существующий SIX_PAGER.md
    (и написанный SIX_PAGER_EN.md) — только собирает каркас, если документа ещё
    нет / EN — черновик. Это конец прогона: после finish «продолжи» не нужен.
    Возвращает {check, artifacts, missing_docs, stale_warnings} — stale_warnings
    это предупреждения о несвежих основаниях ДО пересборки (свежая сборка их снимает).
    """
    # предупреждение о несвежих основаниях — до сборки; свежая сборка его снимает,
    # поэтому призыв «Пересоберите» в сводке finish неуместен (PRO-63, п.3)
    stale = [w.split("Пересоберите")[0].rstrip(" .—-") + " (снято этой пересборкой)"
             for w in export.freshness_warnings(pdir)]
    # PRO-46: линтер содержания six-pager — для СУЩЕСТВУЮЩЕГО документа (каркас со
    # слотами и написанный writer'ом проверяются одинаково честно); документа нет —
    # finish соберёт каркас сам, и его цикл «написать → 0 ошибок» ещё впереди.
    qc = check.run(pdir, strict=True,
                   sixpager=(pdir / "outputs" / "SIX_PAGER.md").exists())
    if qc["errors"]:  # строгий затвор: любая ошибка check останавливает сборку (см. докстрингу)
        tr = lambda key, **kw: i18n.t(i18n.lang_of(pdir), key, **kw)
        raise core.PfsError(tr("finish_gate_error",
                               errs="\n- ".join(qc["errors"])))
    artifacts: list[Path] = list(calc.run(pdir, "all", examples=False))  # 1. Excel — до REPORT
    artifacts.append(export.build(pdir))                           # 2. REPORT: Приложение E уже полно
    sp = pdir / "outputs" / "SIX_PAGER.md"
    if sp.exists():  # 3. PRO-46: написанный writer'ом документ (или каркас, ждущий записи)
        artifacts.append(sp)  # не затираем: текст пишет six-pager-writer, не finish
    else:
        artifacts.append(export.build_six_pager(pdir, with_calcs=False))
    lang = i18n.lang_of(pdir)
    memo.refresh(sp, lang)  # меморандум: объём в реферате и СОДЕРЖАНИЕ — по написанному тексту
    export.save_state(pdir)  # 4. снимок реестра ПОСЛЕ сборки — свежесть считается от неё
    # DOCX: меморандум — по ГОСТ 7.32 (автоопределение), REPORT — те же поля/шрифт/нумерация
    artifacts.append(docx.convert(pdir / "outputs" / "REPORT.md",
                                  gost=memo.detect(sp.read_text(encoding="utf-8")) in ("memo", "gate")))
    sp_docx = docx.convert(sp)
    artifacts.append(sp_docx)
    pdfs = [sp_docx]
    # EN-проект: основной SIX_PAGER.md уже английский — второй SIX_PAGER_EN.md не нужен
    # (иначе writer переводит SIX_PAGER.md на русский, а EN-линтер ловит в нём кириллицу)
    if en and lang != "en":  # 5. EN-версия RU-проекта — по умолчанию (PRO-54); PRO-46: написанный EN
        en_path = pdir / "outputs" / "SIX_PAGER_EN.md"  # не пересобираем, каркас-черновик — да
        if not en_path.exists() or core.EN_DRAFT_MARK in en_path.read_text(encoding="utf-8"):
            en_path = export.build_six_pager(pdir, with_calcs=False, lang="en")
        memo.refresh(en_path, "en")
        if core.EN_DRAFT_MARK in en_path.read_text(encoding="utf-8"):
            # пустой каркас в пакет комитета не кладём: .md остаётся для six-pager-writer, Word и PDF — нет
            for ext in (".docx", ".pdf"):
                en_path.with_suffix(ext).unlink(missing_ok=True)
        else:
            en_docx = docx.convert(en_path)
            artifacts += [en_path, en_docx]
            pdfs.append(en_docx)
    notes: list[str] = []
    if not (no_pdf or os.environ.get("PFS_NO_PDF")):  # PDF для печати комитету — через LibreOffice, если установлен
        for d in pdfs:
            pdf = docx.to_pdf(d)
            if not pdf:
                notes.append(docx.PDF_SKIP_REASON or "PDF не собран")
                break  # тот же LibreOffice — для второго документа результат тот же
            # объём в реферате — фактический, по свёрстанному PDF; если изменился — пересборка
            md = d.with_suffix(".md")
            n_pages = docx.pdf_pages(pdf)
            if n_pages and memo.refresh(md, "en" if md.name.endswith("_EN.md") else lang, pages=n_pages):
                docx.convert(md)
                pdf = docx.to_pdf(d) or pdf
            artifacts.append(pdf)
    if not no_deck:  # 6. дека из готового SIX_PAGER
        artifacts.append(export.build_deck(pdir))
    missing = [name for name in export.ORDER if not (pdir / "outputs" / name).exists()]
    # Готов ли пакет на самом деле: первый finish собирает только каркас six-pager, и модель
    # принимала «Собрано» за конец работы. Вердикт — последней строкой сводки.
    todo = [i18n.t(lang, "finish_draft_doc", doc=n) for n in missing]
    steps = core.read_json(pdir / "state.json", {}).get("steps") or {}
    opened = [s for s, v in steps.items() if s != "monitoring"
              and (v.get("status") if isinstance(v, dict) else v) not in ("done", "skipped")]
    if opened:
        todo.append(i18n.t(lang, "finish_draft_steps", steps=", ".join(opened)))
    if not calc.has_data(core.read_json(pdir / "calcs.json", {})) and \
            not any(r.get("kind") == "calc-skip" for r in core.read_jsonl(pdir / "log.jsonl")):
        todo.append(i18n.t(lang, "finish_draft_calc"))
    left = len(sixpager_lint.run(pdir).get("errors") or [])
    if left:
        todo.append(i18n.t(lang, "finish_draft_sp", doc="SIX_PAGER.md", n=left))
    if en and lang != "en" and core.EN_DRAFT_MARK in (pdir / "outputs" / "SIX_PAGER_EN.md").read_text(encoding="utf-8"):
        notes.append("английская версия six-pager не написана и в пакет не вошла: перевод в SIX_PAGER_EN.md пишет "
                     "six-pager-writer после русского текста; не нужна — pfs finish --no-en")
    core.log(pdir, "action", ("Собран черновик пакета: " if todo else "Собран финальный пакет: ") + ", ".join(p.name for p in artifacts),
             tool="pfs finish")
    return {"check": qc, "artifacts": artifacts, "missing_docs": missing, "stale_warnings": stale, "notes": notes,
            "todo": todo}


def summary_text(res: dict, lang: str = "ru") -> str:
    """Сводка «что собрано + что устарело»: артефакты, недостающие документы, несвежие основания.
    Язык — параметр (по умолчанию ru; PRO-57: сводка pfs finish — по языку проекта)."""
    tr = lambda key, **kw: i18n.t(lang, key, **kw)
    lines = [tr("finish_built", n=len(res["artifacts"]))
             + "".join(f"\n- {p}" for p in res["artifacts"])]
    if res["missing_docs"]:
        lines.append(tr("finish_missing_docs") + ", ".join(res["missing_docs"]))
    else:
        lines.append(tr("finish_all_docs"))
    if res["stale_warnings"]:
        lines.append(tr("finish_stale") + " ".join(res["stale_warnings"]))
    for note in res.get("notes") or []:
        lines.append("⚠ " + note)
    if res.get("todo"):
        lines += [tr("finish_draft"), *(f"- {t}" for t in res["todo"]), tr("finish_draft_end")]
    else:
        lines.append(tr("finish_ready"))
    return "\n".join(lines)
