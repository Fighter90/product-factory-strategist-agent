"""Минимальный DOCX-писатель на стандартной библиотеке: Markdown → Word.

Поддерживает: заголовки H1–H4, абзацы, **жирный**, `код`, маркированные и
нумерованные списки, таблицы, блоки кода, цитаты, изображения `![alt](путь)`
(PNG/JPEG/GIF вшиваются в word/media, ширина отображения до ~600 px; путь
относительно исходного .md). Зачем: docx-версии документации и six-pager
без сторонних пакетов.
Запуск: pfs docx <файл.md> [--out файл.docx]
"""
from __future__ import annotations

import os
import re
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"

_IMG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$")
_IMG_CT = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif"}

_STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles %s>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:styleId="Normal" w:default="1"><w:name w:val="Normal"/><w:pPr><w:spacing w:after="120"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="280" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="1F3864"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="27"/><w:color w:val="2E5496"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading4"><w:name w:val="heading 4"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:outlineLvl w:val="3"/></w:pPr><w:rPr><w:b/><w:i/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="CodeBlock"><w:name w:val="Code Block"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="0"/><w:shd w:val="clear" w:fill="F2F2F2"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="400"/><w:shd w:val="clear" w:fill="EEF3FA"/></w:pPr><w:rPr><w:i/><w:color w:val="404040"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="FootnoteText"><w:name w:val="footnote text"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="40"/></w:pPr><w:rPr><w:sz w:val="18"/></w:rPr></w:style>
<w:style w:type="character" w:styleId="FootnoteReference"><w:name w:val="footnote reference"/><w:rPr><w:vertAlign w:val="superscript"/></w:rPr></w:style>
</w:styles>""" % _W


# ГОСТ 7.32-2017: Times New Roman 12 пт, полуторный интервал, абзацный отступ 1,25 см,
# выравнивание по ширине; заголовки структурных элементов — по центру прописными
# полужирным; разделы — с абзацного отступа полужирным; подписи таблиц — над таблицей
# слева «Таблица N — …»; поля 30/15/20/20 мм; номер страницы — внизу по центру.
_GOST_STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles %s>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="ru-RU"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="360" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:styleId="Normal" w:default="1"><w:name w:val="Normal"/><w:pPr><w:ind w:firstLine="709"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:spacing w:before="2400" w:after="480"/></w:pPr><w:rPr><w:b/><w:caps/><w:sz w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:spacing w:before="240" w:after="240"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:caps/><w:sz w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:ind w:firstLine="709"/><w:jc w:val="left"/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2Center"><w:name w:val="heading 2 centered"/><w:basedOn w:val="Heading2"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:caps/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:ind w:firstLine="709"/><w:jc w:val="left"/><w:spacing w:before="120" w:after="60"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading4"><w:name w:val="heading 4"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:outlineLvl w:val="3"/></w:pPr><w:rPr><w:b/><w:i/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:ind w:firstLine="0"/><w:jc w:val="left"/><w:spacing w:before="120"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Bibliography"><w:name w:val="Bibliography"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TitleYear"><w:name w:val="Title Year"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:spacing w:before="1200"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="left"/><w:spacing w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListPara"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/><w:rPr><w:i/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="CodeBlock"><w:name w:val="Code Block"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:spacing w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/><w:sz w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="400" w:firstLine="0"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr></w:style>
</w:styles>""" % _W

# Заголовки структурных элементов ГОСТ: по центру прописными, с новой страницы.
_GOST_STRUCT = re.compile(r"^(РЕФЕРАТ|СВЕТОФОР СОГЛАСОВАНИЙ|СОДЕРЖАНИЕ|ВВЕДЕНИЕ|ЗАКЛЮЧЕНИЕ|"
                          r"СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ|ПЕРЕЧЕНЬ СОКРАЩЕНИЙ.*|ТЕРМИНЫ И ОПРЕДЕЛЕНИЯ|"
                          r"ПРИЛОЖЕНИЕ\s+[А-ЯA-Z]\b.*|ABSTRACT|APPROVALS TRAFFIC LIGHT|CONTENTS|INTRODUCTION|"
                          r"CONCLUSION|REFERENCES|APPENDIX\s+[A-Z]\b.*)$")
_GOST_REFS = re.compile(r"^(СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ|REFERENCES|Источники \(сноски\)|Sources \(footnotes\))$")
_COMMENT_RE = re.compile(r"<!--.*?-->")
_PAGE_BREAK = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
_GOST_TEXT_W = 11906 - 1701 - 851  # ширина набора А4 при полях 30/15 мм, twips


_FN_REF_RE = re.compile(r"\[\^(\d+)\]")           # ссылка на сноску в тексте: [^1]
_FN_DEF_RE = re.compile(r"\[\^(\d+)\]:\s*(.*)$")  # определение сноски: [^1]: текст


def _fn_ref_run(fid: str) -> str:
    return (f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr>'
            f'<w:footnoteReference w:id="{fid}"/></w:r>')


# Дата не рвётся на переносе строки («2027-04-/15»): обычный дефис → неразрывный.
# Даты внутри адресов не трогаем — ссылку должно быть можно скопировать.
_ISO_DATE_RE = re.compile(r"(?<![\w/.-])(\d{4})-(\d{2})-(\d{2})(?![\w/-])")


def _runs(text: str, fn_ids: set[int] | None = None) -> str:
    """Абзацный текст с **жирным**, `кодом` и сносками [^N] → набор w:r.
    fn_ids — номера определённых в документе сносок: только они становятся
    w:footnoteReference (PRO-49); без набора или для неизвестного номера маркер
    остаётся литеральным текстом — ссылка на несуществующую сноску делает DOCX
    невалидным (Word предлагает «восстановить»)."""
    out = []
    text = _ISO_DATE_RE.sub("\\1\u2011\\2\u2011\\3", _COMMENT_RE.sub("", text))
    text = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", text)  # «10 000» не рвётся на переносе
    if fn_ids == "gost":  # ГОСТ 7.32: [1][2][3][5] → [1–3, 5]
        text = re.sub(r"(?:\[\^\d+\]\s*,?\s*){2,}", lambda m: "[" + _compact_refs(
            [int(x) for x in re.findall(r"\d+", m.group(0))]) + "]" + (" " if m.group(0)[-1:] == " " else ""), text)
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`|\[\^\d+\]|(?<![*\w])\*(?![\s*])[^*\n]+?(?<![\s*])\*(?![*\w]))", text):
        if not part:
            continue
        m_fn = _FN_REF_RE.fullmatch(part)
        if m_fn and fn_ids == "gost":  # ГОСТ 7.32: ссылка — номер в квадратных скобках
            out.append(f'<w:r><w:t xml:space="preserve">[{m_fn.group(1)}]</w:t></w:r>')
        elif m_fn and isinstance(fn_ids, set) and int(m_fn.group(1)) in fn_ids:
            out.append(_fn_ref_run(m_fn.group(1)))
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">{escape(part[2:-2])}</w:t></w:r>')
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:  # *курсив*
            out.append(f'<w:r><w:rPr><w:i/></w:rPr><w:t xml:space="preserve">{escape(part[1:-1])}</w:t></w:r>')
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append(f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
                       f'<w:shd w:val="clear" w:fill="F2F2F2"/></w:rPr>'
                       f'<w:t xml:space="preserve">{escape(part[1:-1])}</w:t></w:r>')
        else:
            out.append(f'<w:r><w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return "".join(out)


def _compact_refs(nums: list[int]) -> str:
    """Номера источников по ГОСТ 7.32: по возрастанию, без повторов, подряд идущие — диапазоном."""
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(map(str, nums[i:j + 1])))
        i = j + 1
    return ", ".join(out)


def _p(text: str, style: str | None = None, fn_ids: set[int] | None = None, new_page: bool = False) -> str:
    brk = "<w:pageBreakBefore/>" if new_page else ""
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/>{brk}</w:pPr>' if style else ""
    return f"<w:p>{ppr}{_runs(text, fn_ids)}</w:p>"


def _dims(data: bytes, ext: str) -> tuple[int, int]:
    """(ширина, высота) изображения в пикселях из байтов PNG/JPEG/GIF."""
    if ext == "png" and data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if ext == "gif" and data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        return int.from_bytes(data[6:8], "little"), int.from_bytes(data[8:10], "little")
    if ext in ("jpg", "jpeg") and data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = int.from_bytes(data[i + 2:i + 4], "big")
            if seg < 2:
                break
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h = int.from_bytes(data[i + 5:i + 7], "big")
                w = int.from_bytes(data[i + 7:i + 9], "big")
                return w, h
            i += 2 + seg
    return 0, 0


def _drawing(rid: str, doc_id: int, cx: int, cy: int) -> str:
    """Абзац с инлайн-изображением (EMU = px × 9525 при 96 dpi)."""
    return (f'<w:p><w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0" xmlns:wp="{_WP}">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{doc_id}" name="Picture {doc_id}"/>'
            f'<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="{_A}" noChangeAspect="1"/>'
            f"</wp:cNvGraphicFramePr>"
            f'<a:graphic xmlns:a="{_A}"><a:graphicData uri="{_PIC}">'
            f'<pic:pic xmlns:pic="{_PIC}"><pic:nvPicPr>'
            f'<pic:cNvPr id="{doc_id}" name="Picture {doc_id}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip xmlns:r="{_R}" r:embed="{rid}"/>'
            f"<a:stretch><a:fillRect/></a:stretch></pic:blipFill>"
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f"</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>")


def _tbl(rows: list[list[str]], fn_ids=None, gost: bool = False) -> str:
    if gost:
        return _tbl_gost(rows, fn_ids)
    cols = max(len(r) for r in rows)
    grid = "<w:gridCol/>" * cols
    trs = []
    for ri, row in enumerate(rows):
        tcs = []
        for cell in (row + [""] * (cols - len(row)))[:cols]:
            if ri == 0:
                run = f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">{escape(cell)}</w:t></w:r>'
                tcs.append(f"<w:tc><w:tcPr/><w:p>{run}</w:p></w:tc>")
            else:
                tcs.append(f"<w:tc><w:tcPr/><w:p>{_runs(cell, fn_ids)}</w:p></w:tc>")
        trs.append(f"<w:tr>{''.join(tcs)}</w:tr>")
    borders = "<w:tblBorders>" + "".join(
        f'<w:{side} w:val="single" w:sz="4" w:color="BFBFBF"/>'
        for side in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"
    return (f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/>{borders}</w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{''.join(trs)}</w:tbl>")


_BLOCK_START = re.compile(r"^(?:#{1,6}\s|\||>|[-*•]\s|\d+[.)]\s|```|!\[|\[\^\d+\]:|<!--|(?:---|\*\*\*|___)\s*$"
                          r"|\*\*[^*]{1,60}:\*\*|\*\*[^*]{1,60}\*\*:|(?:Таблица|Table)\s+\S+\s*[—–-])")
_NOT_TEXT = re.compile(r"^(?:#{1,6}\s|\||!\[|<!--|(?:---|\*\*\*|___)\s*$)")


def _join_soft_wraps(lines: list[str]) -> list[str]:
    """Перенос строки внутри абзаца, пункта списка или цитаты — не новый абзац (как в Markdown).
    Жёсткий перенос (два пробела или «\\» в конце) и новый блок остаются отдельными строками."""
    out: list[str] = []
    code = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("```"):
            code = not code
            out.append(ln)
            continue
        prev = out[-1] if out else ""
        p = prev.strip()
        if not code and s and p and not p.startswith("```") and not _NOT_TEXT.match(p) \
                and not prev.endswith(("  ", "\\")) and not p.endswith("-->"):
            if s.startswith(">") and p.startswith(">"):
                rest = s.lstrip("> ")
                if rest and p.lstrip("> ") and not _BLOCK_START.match(rest):
                    out[-1] = f"{prev.rstrip()} {rest}"
                    continue
            elif not _BLOCK_START.match(s):
                out[-1] = f"{prev.rstrip()} {ln.rstrip() if ln.endswith('  ') else s}".rstrip() + \
                    ("  " if ln.endswith("  ") else "")
                continue
        out.append(ln)
    return out


def _drop_empty_cols(rows: list[list[str]]) -> list[list[str]]:
    """Полностью пустая колонка (например, «№» без номеров) места в таблице не занимает."""
    cols = max(len(r) for r in rows)
    keep = [j for j in range(cols) if any(j < len(r) and r[j] for r in rows)]
    return [[r[j] if j < len(r) else "" for j in keep] for r in rows] if keep else rows


_WIDE_COLS = 8          # от стольких колонок таблица идёт на альбомный лист
_GOST_LAND_W = 14570    # ширина набора альбомного листа A4, twips


def _tbl_gost(rows: list[list[str]], fn_ids=None, text_w: int | None = None) -> str:
    """Таблица по ГОСТ 7.32: рамка со всех сторон, шапка по центру полужирным и повтор
    шапки на следующей странице, текст 10 пт с одинарным интервалом."""
    TW = text_w or _GOST_TEXT_W
    cols = max(len(r) for r in rows)
    # ширины колонок — пропорционально длине текста (минимум 8 %), сумма = ширина набора
    def need(j: int) -> float:  # вес колонки: длинное слово не рвётся, длинный текст — шире
        cells = [r[j] if j < len(r) else "" for r in rows]
        word = max((len(w) for c in cells for w in re.findall(r"\S+", c.replace("*", ""))), default=4)
        return max(word * 1.1, min(max(len(c) for c in cells), 80) / 2.2, 5)

    def floor(j: int) -> int:  # самое длинное слово колонки (и полужирной шапки) при 10 пт + поля
        cells = [r[j] if j < len(r) else "" for r in rows]
        word = max((len(w) for c in cells for w in re.findall(r"\S+", c.replace("*", ""))), default=4)
        return min(int(word * 118 + 290), TW // 2)
    lens = [need(j) for j in range(cols)]
    widths = [int(TW * x / sum(lens)) for x in lens]
    floors = [floor(j) for j in range(cols)]
    if sum(floors) <= TW:  # поднять узкие колонки до минимума за счёт широких
        for _ in range(cols):
            short = [j for j in range(cols) if widths[j] < floors[j]]
            if not short:
                break
            deficit = sum(floors[j] - widths[j] for j in short)
            for j in short:
                widths[j] = floors[j]
            rich = [j for j in range(cols) if j not in short and widths[j] > floors[j]]
            spare = sum(widths[j] - floors[j] for j in rich) or 1
            for j in rich:
                widths[j] -= int(deficit * (widths[j] - floors[j]) / spare)
    else:  # слов не вместить все: короткие колонки держат минимум, длинные делят остаток поровну
        lo, hi = 0, max(floors)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            lo, hi = (mid, hi) if sum(min(f, mid) for f in floors) <= TW else (lo, mid - 1)
        widths = [min(f, lo) for f in floors]
    widths[-1] += TW - sum(widths)
    trs = []
    for ri, row in enumerate(rows):
        tcs = []
        for j, cell in enumerate((row + [""] * (cols - len(row)))[:cols]):
            tcpr = f'<w:tcPr><w:tcW w:w="{widths[j]}" w:type="dxa"/></w:tcPr>'
            if ri == 0:
                head = cell.strip("* ")
                tcs.append(f'<w:tc>{tcpr}<w:p><w:pPr><w:pStyle w:val="TableText"/><w:jc w:val="center"/>'
                           f'</w:pPr>{_runs("**" + head + "**" if head else "", fn_ids)}</w:p></w:tc>')
            else:
                tcs.append(f'<w:tc>{tcpr}<w:p><w:pPr><w:pStyle w:val="TableText"/></w:pPr>'
                           f"{_runs(cell, fn_ids)}</w:p></w:tc>")
        trpr = "<w:trPr><w:tblHeader/></w:trPr>" if ri == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
        trs.append(f"<w:tr>{trpr}{''.join(tcs)}</w:tr>")
    borders = "<w:tblBorders>" + "".join(
        f'<w:{side} w:val="single" w:sz="4" w:color="000000"/>'
        for side in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{TW}" w:type="dxa"/>{borders}'
            '<w:tblLayout w:type="fixed"/></w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{''.join(trs)}</w:tbl>")


def _toc_field(entries: list[tuple[int, str]]) -> str:
    """СОДЕРЖАНИЕ: поле TOC Word с кэшем-списком заголовков (Word обновит номера страниц
    при открытии — settings.xml updateFields; LibreOffice покажет кэш)."""
    if not entries:
        return ""
    first, rest = entries[0], entries[1:]

    def para(lvl: int, text: str, begin: bool = False, end: bool = False) -> str:
        fld = ""
        if begin:
            fld = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
                   '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
                   '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
        tail = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if end else ""
        return (f'<w:p><w:pPr><w:pStyle w:val="TOC{min(lvl, 2)}"/></w:pPr>{fld}'
                f'<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r>{tail}</w:p>')
    out = [para(first[0], first[1], begin=True, end=not rest)]
    for k, (lvl, text) in enumerate(rest):
        out.append(para(lvl, text, end=k == len(rest) - 1))
    return "".join(out)


def _footnotes_xml(footnotes: list[tuple[int, str]]) -> str:
    """word/footnotes.xml: разделители + сноски как настоящие footnotes Word (PRO-49).
    id сноски = номер из markdown-определения [^N]: текст."""
    items = ['<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>',
             '<w:footnote w:type="continuationSeparator" w:id="0">'
             "<w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>"]
    for fid, text in footnotes:
        items.append(f'<w:footnote w:id="{fid}">'
                     f'<w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr>'
                     f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
                     # текст сноски — через инлайн-форматтер тела: «**S001**» из
                     # _footnote_line становится жирным w:b-run, а не литеральными «**»
                     f'<w:r><w:t xml:space="preserve"> </w:t></w:r>'
                     f"{_runs(text)}</w:p></w:footnote>")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f"<w:footnotes {_W}>{''.join(items)}</w:footnotes>")


def _sect_gost(land: bool = False, title: bool = False) -> str:
    """Раздел документа по ГОСТ: поля 30/15/20/20 мм, книжный или альбомный лист A4."""
    size = '<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>' if land else '<w:pgSz w:w="11906" w:h="16838"/>'
    mar = ('<w:pgMar w:top="1701" w:right="1134" w:bottom="851" w:left="1134" ' if land else
           '<w:pgMar w:top="1134" w:right="851" w:bottom="1134" w:left="1701" ')
    return (f'<w:sectPr xmlns:r="{_R}"><w:footerReference w:type="default" r:id="rId8"/>{size}{mar}'
            f'w:header="709" w:footer="709" w:gutter="0"/>{"<w:titlePg/>" if title else ""}</w:sectPr>')


def md_to_docx_xml(md_text: str, base_dir: Path | None = None,
                   media: list[tuple[str, bytes]] | None = None,
                   footnotes: list[tuple[int, str]] | None = None,
                   gost: bool = False) -> str:
    """Markdown → XML тела документа (word/document.xml).

    media — список, куда складываются (имя_файла, байты) найденных изображений;
    save() вшивает их в word/media и прописывает связи.
    footnotes — список, куда складываются (id, текст) сносок из определений [^N]:
    текст; save() собирает из них word/footnotes.xml (PRO-49), строки определений
    в тело документа не попадают. Сбор двухпроходный: сначала все определения
    (дедуп — первое определение побеждает), затем ссылки [^N] становятся
    w:footnoteReference только для определённых номеров; ссылка без определения
    остаётся литеральным текстом (иначе невалидный DOCX). Без footnotes-коллектора
    ссылки не эмиттятся вовсе — footnotes.xml никто не соберёт.
    """
    body: list[str] = []
    media = media if media is not None else []
    lines = _join_soft_wraps(md_text.splitlines())
    landscape = False
    defs: dict[int, str] = {}
    for ln in lines:  # проход 1: все определения, до любой ссылки в тексте
        m_fn = _FN_DEF_RE.match(ln.strip())
        if m_fn:
            defs.setdefault(int(m_fn.group(1)), m_fn.group(2).strip())
    fn_ids = set(defs) if footnotes is not None else None
    if gost:  # ГОСТ 7.32: ссылки — [N], список источников — нумерованные абзацы
        fn_ids, footnotes = "gost", None
    i, n = 0, len(lines)
    tbl_no, cur_head, in_refs, first_h2 = 0, "", False, True
    app_letter, app_no = "", 0  # ГОСТ 7.32 п. 6.6.3: в приложении — «Таблица Б.1»
    while i < n:
        s = lines[i].strip()
        if gost:
            s = _COMMENT_RE.sub("", s).strip()
            if s == "" and _COMMENT_RE.search(lines[i]):
                i += 1
                continue
            if s.startswith(">") and re.search(r"(?i)каркас|pfs export|six-pager-writer|EN draft", s):
                i += 1  # служебная пометка инструмента — не текст документа комитета
                continue
        if s.startswith("```"):
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                body.append(f'<w:p><w:pPr><w:pStyle w:val="CodeBlock"/></w:pPr>'
                            f'<w:r><w:t xml:space="preserve">{escape(lines[i])}</w:t></w:r></w:p>')
                i += 1
            i += 1
            continue
        m_def = _FN_DEF_RE.match(s)
        if m_def and gost:  # ГОСТ 7.0.100: «N. Описание» с абзацного отступа
            ref = re.sub(r"\s*—\s*\*\*S\d{3,}\*\*\.?\s*$", "", m_def.group(2)).rstrip(" .") + "."
            body.append(_p(f"{m_def.group(1)}. {ref}", "Bibliography", fn_ids=fn_ids))  # S### — только в MD
            i += 1
            continue
        if m_def:  # определение [^N]: собрано проходом 1 → word/footnotes.xml, из тела прочь
            i += 1
            continue
        m_img = _IMG_RE.match(s)
        if m_img:
            src = Path(m_img.group(2))
            if base_dir is not None and not src.is_absolute():
                src = base_dir / src
            data = src.read_bytes() if src.is_file() else b""
            if data:
                ext = src.suffix.lstrip(".").lower()
                media.append((f"image_{len(media) + 1}.{ext or 'png'}", data))
                w_px, h_px = _dims(data, ext)
                w_px = w_px or 600
                h_px = h_px or max(1, round(w_px * 0.6))
                scale = min(1.0, 600 / w_px)
                cx, cy = int(w_px * scale * 9525), int(h_px * scale * 9525)
                body.append(_drawing(f"rId{len(media) + 10}", len(media), cx, cy))
            else:
                body.append(_p(m_img.group(1) or m_img.group(2), fn_ids=fn_ids))
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m and gost:
            lvl, title = len(m.group(1)), m.group(2).strip()
            cur_head = re.sub(r"^\d+(\.\d+)*\s+", "", title)
            cur_head = re.sub(r"^(FAQ \d+):.*$", r"\1", cur_head)  # 6 Pager: подпись — «FAQ N»
            if lvl == 2:
                m_app = re.match(r"^(?:ПРИЛОЖЕНИЕ|APPENDIX)\s+([А-ЯA-Z])\b", title)
                app_letter, app_no = (m_app.group(1), 0) if m_app else ("", app_no)
                if m_app:
                    cur_head = re.sub(r"^(?:ПРИЛОЖЕНИЕ|APPENDIX)\s+[А-ЯA-Z]\s*[.—–:-]*\s*", "", title)
            if cur_head.isupper() and len(cur_head) > 3:  # подпись — с прописной, не капсом
                cur_head = cur_head[0] + cur_head[1:].lower()
            if lvl == 1:
                body.append(_p(title, "Title", fn_ids=fn_ids))
            elif lvl == 2 and _GOST_STRUCT.match(title):
                if first_h2 and body:  # ГОСТ 7.32 п. 6.10: год составления — внизу титульного листа
                    yr = re.search(r"\|\s*(?:Дата|Date)\s*\|\s*((?:19|20)\d\d)", md_text)
                    if yr:
                        body.append(_p(yr.group(1), "TitleYear"))
                # структурный элемент — с новой страницы; отдельный абзац-разрыв давал пустой лист,
                # когда предыдущая страница заполнена до конца
                body.append(_p(title.upper(), "Heading2Center", fn_ids=fn_ids, new_page=bool(body)))
            else:
                body.append(_p(title, f"Heading{lvl}", fn_ids=fn_ids))
            if lvl == 2:
                first_h2 = False
                in_refs = bool(_GOST_REFS.match(title))
            if lvl == 2 and title in ("СОДЕРЖАНИЕ", "CONTENTS"):  # статичный список → поле TOC
                entries, j = [], i + 1
                while j < n and not lines[j].startswith("## "):
                    mm = re.match(r"^(\s*)-\s+(.+)$", lines[j])
                    if mm:
                        entries.append((1 if not mm.group(1) else 2, mm.group(2).strip()))
                    j += 1
                body.append(_toc_field(entries))
                i = j
                continue
            i += 1
            continue
        if m:
            body.append(_p(m.group(2), f"Heading{len(m.group(1))}", fn_ids=fn_ids))
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|?\s*$", lines[i + 1]):
            rows = [[c.strip() for c in s.strip("|").split("|")]]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if gost:  # ГОСТ 7.32 п. 6.6: «Таблица N — Наименование» над таблицей слева
                prev = body[-1] if body else ""
                if 'w:val="Caption"' in prev:  # подпись написал автор: только счётчик
                    if app_letter:
                        app_no += 1
                    else:
                        tbl_no += 1
                elif not first_h2:  # таблица титульного листа — без подписи и номера
                    if app_letter:
                        app_no += 1
                        num = f"{app_letter}.{app_no}"
                    else:
                        tbl_no += 1
                        num = str(tbl_no)
                    word = "Table" if re.search(r"[A-Za-z]", cur_head) and not re.search(r"[А-Яа-я]", cur_head) else "Таблица"
                    cap = f"{word} {num} — {cur_head}" if cur_head else f"{word} {num}"
                    body.append(_p(cap, "Caption", fn_ids=fn_ids))
            rows = _drop_empty_cols(rows)
            if gost and not first_h2 and max(len(r) for r in rows) >= _WIDE_COLS:
                at = len(body)  # подпись и заголовок раздела переезжают на альбомный лист вместе с таблицей
                while at and re.search(r'w:val="(?:Caption|Heading\d)"', body[at - 1]):
                    at -= 1
                body.insert(at, f"<w:p><w:pPr>{_sect_gost(title=not landscape)}</w:pPr></w:p>")
                landscape = True
                body.append(_tbl_gost(rows, fn_ids, text_w=_GOST_LAND_W))
                body.append(f"<w:p><w:pPr>{_sect_gost(land=True)}</w:pPr></w:p>")
                continue
            body.append(_tbl(rows, fn_ids, gost=gost))
            if gost:
                body.append("<w:p/>")  # пустая строка после таблицы
            continue
        if gost and re.match(r"^(?:Таблица|Table)\s+(?:\d+|[А-ЯA-Z]\.\d+)\s*[—–-]", s):  # подпись автора
            nxt = next((lines[k].strip() for k in range(i + 1, n) if lines[k].strip()), "")
            if nxt.startswith("|"):
                body.append(_p(s, "Caption", fn_ids=fn_ids))
                i += 1
                continue
        if s.startswith(">"):
            body.append(f'<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr>{_runs(s.lstrip("> "), fn_ids)}</w:p>')
            i += 1
            continue
        if re.match(r"^[-*•]\s+", s):
            mark = "– " if gost else "• "  # ГОСТ 7.32: перечисления — через тире
            body.append(_p(mark + re.sub(r"^[-*•]\s+", "", s), fn_ids=fn_ids))
            i += 1
            continue
        if not s or s in ("---", "***", "___"):
            i += 1
            continue
        body.append(_p(s, fn_ids=fn_ids))
        i += 1
    if footnotes is not None:
        footnotes.extend(defs.items())  # порядок первого определения; дубли уже отброшены
    if gost:  # поля 30/15/20/20 мм; номер страницы внизу по центру; на титуле номера нет
        sect = _sect_gost(title=not landscape)
    else:
        sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:document {_W}><w:body>{"".join(body)}{sect}</w:body></w:document>')


_FOOTER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<w:ftr {_W}><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>'
           '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
           '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
           '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
           '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
_SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             f'<w:settings {_W}><w:updateFields w:val="true"/></w:settings>')


def save(path: Path, md_text: str, base_dir: Path | None = None, gost: bool = False) -> Path:
    """Собрать .docx из markdown-текста (атомарно, без зависимостей).

    base_dir — каталог для разрешения относительных путей изображений.
    Сноски [^N] в тексте и определения [^N]: текст собираются в word/footnotes.xml
    (настоящие footnotes Word, PRO-49); без сносок часть не создаётся. Ссылка [^N]
    без определения остаётся литеральным текстом — невалидных ссылок на
    несуществующие сноски не возникает; повторные определения дедуплицируются.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    media: list[tuple[str, bytes]] = []
    footnotes: list[tuple[int, str]] = []
    doc_xml = md_to_docx_xml(md_text, base_dir=base_dir, media=media, footnotes=footnotes, gost=gost)
    exts = sorted({n.rsplit(".", 1)[1] for n, _ in media})
    parts = {
        "[Content_Types].xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.styles+xml"/>'
            + (f'<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.'
               f'wordprocessingml.footnotes+xml"/>' if footnotes else "")
            + ('<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.'
               'wordprocessingml.footer+xml"/>'
               '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.'
               'wordprocessingml.settings+xml"/>' if gost else "")
            + "".join(f'<Default Extension="{e}" ContentType="{_IMG_CT[e]}"/>' for e in exts) + "</Types>",
        "_rels/.rels":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{_R}/'
            'officeDocument" Target="word/document.xml"/></Relationships>',
        "word/document.xml": doc_xml,
        "word/styles.xml": _GOST_STYLES if gost else _STYLES,
        "word/_rels/document.xml.rels":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            # связь со styles.xml обязательна: без неё Word и LibreOffice игнорируют стили
            # (заголовки, шрифт, отступы) — так было во всех DOCX до этой правки
            f'<Relationship Id="rId6" Type="{_R}/styles" Target="styles.xml"/>'
            + (f'<Relationship Id="rId9" Type="{_R}/footnotes" Target="footnotes.xml"/>' if footnotes else "")
            + (f'<Relationship Id="rId8" Type="{_R}/footer" Target="footer1.xml"/>'
               f'<Relationship Id="rId7" Type="{_R}/settings" Target="settings.xml"/>' if gost else "")
            + "".join(f'<Relationship Id="rId{idx + 10}" Type="{_R}/image" Target="media/{name}"/>'
                      for idx, (name, _) in enumerate(media, 1))
            + "</Relationships>",
    }
    if footnotes:
        parts["word/footnotes.xml"] = _footnotes_xml(footnotes)
    if gost:
        parts["word/footer1.xml"] = _FOOTER
        parts["word/settings.xml"] = _SETTINGS
    for name, data in media:
        parts[f"word/media/{name}"] = data
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".docx")
    with os.fdopen(fd, "wb") as fh:
        with zipfile.ZipFile(fh, "w", zipfile.ZIP_DEFLATED) as z:
            for name, content in parts.items():
                z.writestr(name, content)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)
    return path


def convert(md_path: Path, out: Path | None = None, gost: bool | None = None) -> Path:
    """Конвертировать .md файл в .docx (по умолчанию рядом, с суффиксом .docx).
    gost=None — автоматически: меморандум (РЕФЕРАТ + ВВЕДЕНИЕ) оформляется по ГОСТ 7.32."""
    out = out or md_path.with_suffix(".docx")
    text = md_path.read_text(encoding="utf-8")
    if gost is None:
        from . import memo
        gost = memo.detect(text) in ("memo", "gate")
    return save(out, text, base_dir=md_path.parent, gost=gost)


def to_pdf(docx_path: Path, timeout: int = 180) -> Path | None:
    """DOCX → PDF через LibreOffice (soffice --headless), если он установлен; иначе None.
    PDF нужен для печати комитету; без LibreOffice шаг пропускается без ошибки."""
    import shutil
    import subprocess
    global PDF_SKIP_REASON
    exe = soffice_path()
    if not exe:
        PDF_SKIP_REASON = ("LibreOffice не найден или не запускается — PDF не собран "
                           "(macOS: brew install --cask libreoffice; Linux: apt install libreoffice-writer)")
        return None
    pdf = docx_path.with_suffix(".pdf")
    before = pdf.stat().st_mtime if pdf.exists() else None
    try:
        subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(docx_path.parent),
                        str(docx_path)], check=True, capture_output=True, timeout=timeout)
    except (subprocess.SubprocessError, OSError) as exc:
        PDF_SKIP_REASON = f"LibreOffice завершился с ошибкой — PDF не собран: {exc}"
        return None
    if not pdf.exists() or (before is not None and pdf.stat().st_mtime == before):
        PDF_SKIP_REASON = "LibreOffice не создал PDF (закройте открытый LibreOffice и повторите)"
        return None  # старый PDF не выдаём за свежий
    PDF_SKIP_REASON = ""
    return pdf


PDF_SKIP_REASON = ""


def soffice_path() -> str | None:
    """Путь к рабочему LibreOffice: shim Homebrew без самого приложения (битая ссылка
    на /Applications/LibreOffice.app) считается отсутствующим."""
    import shutil
    import subprocess
    for name in ("soffice", "libreoffice"):
        exe = shutil.which(name)
        if not exe:
            continue
        try:
            subprocess.run([exe, "--version"], check=True, capture_output=True, timeout=60)
            return exe
        except (subprocess.SubprocessError, OSError):
            continue
    app = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    return str(app) if app.exists() else None


def pdf_pages(pdf: Path) -> int | None:
    """Число страниц PDF: pypdf, если установлен, иначе подсчёт объектов /Type /Page."""
    try:
        import pypdf  # type: ignore
        return len(pypdf.PdfReader(str(pdf)).pages)
    except Exception:  # noqa: BLE001 — нет pypdf или файл нестандартный: грубый подсчёт
        pass
    try:
        n = len(re.findall(rb"/Type\s*/Page(?![s\w])", pdf.read_bytes()))
    except OSError:
        return None
    return n or None
