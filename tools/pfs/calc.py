"""Excel-приложения к six-pager: юнит-экономика, модель роста, когорты, размер рынка.

Книги строятся по образцу классических расчётов юнит-экономики: лист «Ввод» с редактируемыми параметрами + расчётные листы на
формулах — Excel пересчитывает значения при открытии, руководитель и агент могут
менять допущения, не трогая формулы. В ячейках с формулами лежит кэш значения на
момент генерации, чтобы предпросмотр показывал число до пересчёта.

Параметры берутся из projects/<slug>/calcs.json (секция с именем расчёта);
отсутствующие — заполняются примером из DEFAULTS с пометкой «ПРИМЕР».
Каркас calcs.json собирает pfs calc scaffold из 02/04/06/07: каждое найденное
число — со своим C/S-тегом в _notes, ненайденное — null + подсказка в _hints.
Запуск: pfs calc [all|unit-econ|growth|cohort|market] → outputs/attachments/*.xlsx
"""
from __future__ import annotations

import re
from pathlib import Path

from . import core, i18n, xlsx_en
from .xlsx import Workbook

DEFAULTS: dict[str, dict] = {
    "unit_econ": {
        "arpu": 199, "vc_share": 0.2, "cac": 600, "churn_month": 0.08,
        "note": "ПРИМЕР — замените на данные проекта в calcs.json; каждое значение подкрепите C###",
    },
    "growth": {
        "mau_start": 100000, "mau_growth_month": 0.05, "conv_order": 0.02,
        "orders_per_active": 1.5, "aov": 3500, "take_rate": 0.08, "margin": 0.6,
    },
    "cohort": {
        "sizes": [5000, 6000, 5500, 7000, 6500, 8000],
        "retention": [1.0, 0.55, 0.42, 0.35, 0.30, 0.27, 0.24, 0.22, 0.21, 0.20, 0.19, 0.18],
    },
    "market": {"pam": 120_000_000_000, "tam_share": 0.6, "sam_share": 0.3, "som_share": 0.05},
    "options": {
        "note": "ПРИМЕР — замените веса и баллы на критерии цели брифа; pfs calc options строит таблицу и лист Excel",
        "criteria": [
            {"name": "реализуемость", "weight": 3, "filter": 3},
            {"name": "эффект на метрику цели", "weight": 2},
            {"name": "риски и затраты", "weight": 2},
        ],
        "variants": [
            {"name": "A — оставить как есть", "scores": [3, 2, 3]},
            {"name": "B — ставка на сегмент", "scores": [4, 3, 2]},
            {"name": "C — закрыть направление", "scores": [5, 1, 5]},
        ],
    },
}

MONTHS = 12
NO_DATA = "нет данных"
EXAMPLE = "ПРИМЕР: данных проекта нет, замените"


def _fill_retention(got: list, example: list) -> list:
    """Кривая удержания между известными точками — геометрическая интерполяция, после последней — затухание
    как в примере. Чужие точки примера в кривую проекта не вставляются: удержание выросло бы со временем."""
    vals = (list(got) + [None] * MONTHS)[:MONTHS]
    vals[0] = 1.0 if vals[0] is None else vals[0]
    known = [i for i, v in enumerate(vals) if v is not None]
    for a, b in zip(known, known[1:]):
        for i in range(a + 1, b):
            k = (i - a) / (b - a)
            vals[i] = round(vals[a] ** (1 - k) * vals[b] ** k, 4) if vals[a] > 0 and vals[b] > 0 else vals[b]
    last = known[-1]
    for i in range(last + 1, MONTHS):
        vals[i] = round(vals[last] * example[i] / example[last], 4)
    return vals


def params(section: str, cfg: dict | None) -> dict:
    """Параметры книги. Секции в calcs.json нет — учебный пример целиком. Секция есть — пропуски видны:
    в юнит-экономике «нет данных» (LTV/CAC на выдуманном CAC хуже пустой ячейки), в остальных книгах
    значение примера с пометкой в комментарии (_example)."""
    cfg = cfg or {}
    base = DEFAULTS[section]
    given = {k for k, v in cfg.items() if not k.startswith("_") and k != "note" and v is not None}
    keys = [k for k in base if k != "note"]
    out = _merge(base, cfg)
    out["_notes"] = cfg.get("_notes") or {}
    if not given:
        return {**out, "_example": set(keys)}
    missing = {k for k in keys if k not in given}
    if section == "unit_econ":
        if "tiers" in given:
            missing.discard("arpu")
        out.update({k: None for k in missing})
        out["note"] = cfg.get("note") or ""
        missing = set()
    elif section == "cohort" and "retention" in given:
        got = list(cfg["retention"])
        out["_filled"] = [i for i in range(MONTHS) if i and (i >= len(got) or got[i] is None)]
        out["retention"] = _fill_retention(got, base["retention"])
    out["_example"] = missing
    return out


_SHARES = {"unit_econ": ("vc_share", "churn_month", "cr_free_paid"),
           "growth": ("mau_growth_month", "conv_order", "take_rate", "margin"),
           "market": ("tam_share", "sam_share", "som_share")}


def validate(cfg: dict) -> None:
    """Доли — от 0 до 1. «25» вместо 0,25 давало LTV −420 000 без единого замечания (живой прогон 31.12.2026)."""
    bad: list[str] = []

    def share(name: str, v, low: float = 0.0) -> None:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return
        if not low <= v <= 1:
            bad.append(f"{name} = {v:g}" + (f" (если это {v:g}%, запишите {v / 100:g})" if 1 < v <= 100 else ""))

    for sec, keys in _SHARES.items():
        for k in keys:
            share(f"{sec}.{k}", (cfg.get(sec) or {}).get(k), -1.0 if k in ("mau_growth_month", "margin") else 0.0)
    ue = cfg.get("unit_econ") or {}
    for name, sc in (ue.get("scenarios") or {}).items():
        for k in _SHARES["unit_econ"]:
            share(f"unit_econ.scenarios.{name}.{k}", (sc or {}).get(k))
    for i, t in enumerate(ue.get("tiers") or [], 1):
        share(f"unit_econ.tiers[{i}].share", (t or {}).get("share"))
    for i, v in enumerate((cfg.get("cohort") or {}).get("retention") or []):
        share(f"cohort.retention[M{i}]", v)
    for sec, keys in (("unit_econ", ("arpu", "cac")), ("growth", ("mau_start", "aov")), ("market", ("pam",))):
        for k in keys:
            v = (cfg.get(sec) or {}).get(k)
            if isinstance(v, (int, float)) and v < 0:
                bad.append(f"{sec}.{k} = {v:g}: отрицательным не бывает")
    if bad:
        raise core.PfsError("calcs.json: доли пишутся числом от 0 до 1 — " + "; ".join(bad))


def _why(p: dict, key: str, text: str = "") -> str:
    """Комментарий к параметру: пример, источник числа из документов или пояснение."""
    if key in (p.get("_example") or ()):
        return EXAMPLE
    note = str((p.get("_notes") or {}).get(key) or "")
    auto = re.match(r"(\d\d_\w+\.md) (\[[CS]\d+\]):", note)  # каркас хранит строку документа — в книгу идёт только ссылка
    return f"{auto.group(2)} · {auto.group(1)}" if auto else (note or text)


# ---------- юнит-экономика ----------

def weighted_arpu(p: dict) -> float | None:
    """PRO-51: ARPU средневзвешенный по миксу тарифов Σ(цена × доля) — карта
    M-unit-economics: «ARPU при разных тарифах — средневзвешенный по долям базы,
    не цена топ-тарифа и не среднее арифметическое тарифов»."""
    tiers = [t for t in (p.get("tiers") or []) if isinstance(t, dict)]
    if not tiers:
        return None
    return round(sum((t.get("price") or 0) * (t.get("share") or 0) for t in tiers), 6)


def unit_metrics(p: dict) -> dict:
    """Единая математика юнит-экономики для Excel (unit_econ), six-pager (export)
    и кросс-чека (check). ARPU — из tiers (взвешенный) или из arpu; freemium
    (cr_free_paid задан): CAC платящего = CAC / CR, и LTV/CAC с окупаемостью
    считаются от CAC платящего, а не от «маркетингового» CAC привлечения."""
    arpu = weighted_arpu(p) or (p.get("arpu") or 0)
    vc, churn = p.get("vc_share"), (p.get("churn_month") or 0)
    cac, cr = (p.get("cac") or 0), p.get("cr_free_paid")
    cm = arpu * (1 - vc) if isinstance(vc, (int, float)) else None
    life = 1 / churn if churn else 0.0
    ltv = cm * life if cm is not None else None
    cac_paying = cac / cr if cr else None
    cac_eff = cac_paying if cr else cac
    return {"arpu": arpu, "cm": cm, "life": life, "ltv": ltv, "cac": cac,
            "cr_free_paid": cr, "cac_paying": cac_paying, "cac_eff": cac_eff,
            "ltv_cac": (ltv / cac_eff if ltv and cac_eff else None),
            "payback": (cac_eff / cm if cm and cac_eff else None)}


def _around(v, default: list[float], step: float, top: float) -> list[float]:
    """Пять значений с шагом step, среди которых есть v; нет данных — сетка по умолчанию."""
    if not isinstance(v, (int, float)) or not 0 <= v <= top or any(abs(v - x) < 1e-9 for x in default):
        return default
    below = min(2, int(round(v / step, 6) - (1e-9 if v else 0)))
    start = round(v - below * step, 4)
    if start <= 0:
        start, below = round(v, 4), 0
    grid = [round(start + i * step, 4) for i in range(5)]
    return [x for x in grid if x <= top]


def unit_econ(p: dict) -> Workbook:
    m = unit_metrics(p)
    tiers = [t for t in (p.get("tiers") or []) if isinstance(t, dict)]
    cr = p.get("cr_free_paid")
    wb = Workbook()

    def val(v, **flags):  # пропуск виден в книге; вписанное число сразу оживляет формулы
        return NO_DATA if v is None else ({"v": v, **flags} if flags else v)

    def calc_cell(f, v, digits=2, **flags):
        if v is None:
            return {"f": f'IFERROR({f},"{NO_DATA}")', "cached": NO_DATA, **flags}
        return {"f": f, "cached": round(v, digits), **flags}

    v = wb.sheet("Ввод", widths={1: 36, 2: 13, 3: 52})
    v.row("Параметр", "Значение", "Комментарий")
    r = {"arpu": 2}  # номера строк «Ввод» для формул — зависят от секций
    if tiers:  # PRO-51: микс тарифов вместо цены топ-тарифа
        for i, t in enumerate(tiers):
            v.row(f"Тариф {t.get('name') or i + 1} — цена, ₽/мес", t.get("price") or 0,
                  "цена тарифа из стратегии монетизации [C###]")
            v.row(f"доля тарифа {t.get('name') or i + 1}",
                  {"v": t.get("share") or 0, "pct": True}, "доля в базе платящих")
        v.row("ARPU средневзвешенный, ₽/мес",
              {"f": "+".join(f"B{2 + 2 * i}*B{3 + 2 * i}" for i in range(len(tiers))),
               "cached": round(m["arpu"], 2), "bold": True},
              "Σ(цена × доля) — не цена топ-тарифа (M-unit-economics)")
        r["arpu"] = 2 + 2 * len(tiers)
    else:
        v.row("ARPU — выручка с юнита, ₽/мес", val(p.get("arpu")), _why(p, "arpu", "выручка на одного активного платящего"))
    r["vc"] = r["arpu"] + 1
    v.row("Доля переменных затрат (VC)", val(p.get("vc_share"), pct=True),
          _why(p, "vc_share", "себестоимость обслуживания, платежные комиссии"))
    r["cac"] = r["vc"] + 1
    v.row("CAC — привлечение юнита, ₽", val(p.get("cac")), _why(p, "cac", "маркетинг и промо на одного нового юнита"))
    if cr is not None:  # PRO-51: freemium — конверсия free→paid реально применяется
        r["cr"] = r["cac"] + 1
        v.row("Конверсия free → paid", {"v": cr, "pct": True},
              "доля платящих среди привлечённых (freemium)")
        r["cac_eff"] = r["cr"] + 1
        v.row("CAC платящего (freemium), ₽",
              calc_cell(f"'Ввод'!B{r['cac']}/'Ввод'!B{r['cr']}", m["cac_paying"] if p.get("cac") else None),
              "CAC / конверсия free→paid — деление LTV на «маркетинговый» CAC завышает LTV/CAC")
    else:
        r["cac_eff"] = r["cac"]
    r["churn"] = r["cac_eff"] + 1
    v.row("Отток в месяц (churn)", val(p.get("churn_month"), pct=True), _why(p, "churn_month", "доля ушедших за месяц"))
    if p.get("note"):
        v.row("Примечание", None, p["note"])
    u = wb.sheet("Юнит-экономика", widths={1: 34, 2: 13, 3: 44})
    u.row("Показатель", "Значение", "Как считается")
    arpu_c, vc_c = f"'Ввод'!B{r['arpu']}", f"'Ввод'!B{r['vc']}"
    cac_c, churn_c = f"'Ввод'!B{r['cac_eff']}", f"'Ввод'!B{r['churn']}"
    cm = m["cm"] if m["arpu"] else None
    life = m["life"] or None
    ltv = m["ltv"] if cm is not None and life else None
    has_cac = bool(m["cac_eff"])
    u.row("Валовая маржа юнита (CM), ₽/мес", calc_cell(f"{arpu_c}*(1-{vc_c})", cm), "ARPU × (1 − доля VC)")
    u.row("Средний срок жизни юнита, мес", calc_cell(f"1/{churn_c}", life), "1 / отток")
    u.row("LTV, ₽", calc_cell("B2*B3", ltv), "CM × срок жизни")
    u.row("LTV / CAC платящего" if cr is not None else "LTV / CAC",
          calc_cell(f"B4/{cac_c}", ltv / m["cac_eff"] if ltv is not None and has_cac else None, bold=True),
          "ориентир: ≥ 3; freemium — от CAC платящего" if cr is not None else "ориентир: ≥ 3")
    u.row("Пейбек CAC, мес", calc_cell(f"{cac_c}/B2", m["cac_eff"] / cm if cm and has_cac else None),
          "CAC / CM; ориентир ≤ 12 мес")
    u.row("Доля CAC в LTV", calc_cell(f"{cac_c}/B4", m["cac_eff"] / ltv if ltv and has_cac else None, 3, pct=True),
          "расход на привлечение в lifetime-выручке юнита")
    s = wb.sheet("Чувствительность LTV/CAC", widths={1: 18})
    # сетка — вокруг значений проекта: своя точка обязана быть в таблице (отток 3% при сетке от 4% в неё не попадал)
    vcs = _around(p.get("vc_share"), [0.1, 0.2, 0.3, 0.4, 0.5], 0.1, 0.9)
    churns = _around(p.get("churn_month") or None, [0.04, 0.06, 0.08, 0.10, 0.12], 0.02, 1.0)
    header = ["Отток ↓ / VC →"] + [{"v": x, "pct": True, "bold": True} for x in vcs]
    s.row(*header)
    for ch in churns:
        row_no = len(s.rows) + 1  # номер добавляемой строки
        row = [{"v": ch, "pct": True, "bold": True}]
        for i in range(len(vcs)):
            col = col_ref(i + 2)  # B..F — доли VC в заголовке
            row.append(calc_cell(f"'Ввод'!$B${r['arpu']}*(1-{col}$1)/($A{row_no}*'Ввод'!$B${r['cac_eff']})",
                                 m["arpu"] * (1 - vcs[i]) / (ch * m["cac_eff"]) if m["arpu"] and has_cac else None))
        s.row(*row)
    scen = p.get("scenarios")
    if isinstance(scen, dict) and scen:  # PRO-51: сценарии в одном листе, а не смешение допущений
        s2 = wb.sheet("Сценарии", widths={1: 30, 2: 15, 3: 13, 4: 15})
        names = (("pessimistic", "Пессимистичный"), ("base", "База"), ("optimistic", "Оптимистичный"))
        s2.row("Показатель", *[lbl for _, lbl in names])
        ms = [unit_metrics({**p, **(scen.get(key) or {})}) for key, _ in names]

        def srow(label, key):
            cells = [label]
            for mm in ms:
                val = mm.get(key)
                cells.append({"v": round(val, 4)} if val is not None else "—")
            s2.row(*cells)

        srow("ARPU, ₽/мес", "arpu")
        srow("Валовая маржа (CM), ₽/мес", "cm")
        srow("LTV, ₽", "ltv")
        srow("CAC платящего, ₽", "cac_paying" if cr is not None else "cac")
        srow("LTV / CAC платящего" if cr is not None else "LTV / CAC", "ltv_cac")
        srow("Пейбек CAC, мес", "payback")
        s2.row("Примечание", "у каждого сценария свой набор допущений: не смешивайте CAC органики "
               "и платного канала в одной колонке — разделяйте их по сценариям")
    return wb


def col_ref(n: int) -> str:
    from .xlsx import col_letter
    return col_letter(n)


# ---------- модель роста (traction) ----------

def growth(p: dict) -> Workbook:
    mau, g, conv, freq, aov, take, marg = (p["mau_start"], p["mau_growth_month"], p["conv_order"],
                                           p["orders_per_active"], p["aov"], p["take_rate"], p["margin"])
    wb = Workbook()
    v = wb.sheet("Ввод", widths={1: 40, 2: 13, 3: 46})
    v.row("Параметр", "Значение", "Комментарий")
    v.row("MAU на старте", mau, _why(p, "mau_start"))
    v.row("Рост MAU, %/мес", {"v": g, "pct": True}, _why(p, "mau_growth_month"))
    v.row("Конверсия активного в заказ, %/мес", {"v": conv, "pct": True}, _why(p, "conv_order"))
    v.row("Заказов на активного, шт/мес", freq, _why(p, "orders_per_active"))
    v.row("Средний чек (AOV), ₽", aov, _why(p, "aov"))
    v.row("Take rate — доля платформы в GMV", {"v": take, "pct": True}, _why(p, "take_rate"))
    v.row("Валовая маржа, % от выручки", {"v": marg, "pct": True}, _why(p, "margin"))
    m = wb.sheet("Модель 12 мес", widths={1: 26})
    head = ["Показатель"] + [f"M{i}" for i in range(1, MONTHS + 1)] + ["Σ 12 мес"]
    m.row(*head)
    mau_vals, order_vals = [], []
    for i in range(MONTHS):
        mau_vals.append(mau * (1 + g) ** i)
        order_vals.append(mau_vals[i] * conv * freq)
    def month_row(title, row_no, per_month, total):
        cells = [title]
        for i in range(MONTHS):
            letter = col_ref(i + 2)
            prev = col_ref(i + 1)
            if row_no == 2:
                f = "'Ввод'!B2" if i == 0 else f"{prev}2*(1+'Ввод'!$B$3)"
            else:
                src = {3: "2", 4: "3", 5: "4", 6: "5"}[row_no]
                factors = {3: "*'Ввод'!$B$4*'Ввод'!$B$5", 4: "*'Ввод'!$B$6",
                           5: "*'Ввод'!$B$7", 6: "*'Ввод'!$B$8"}[row_no]
                f = f"{letter}{src}{factors}"
            cells.append({"f": f, "cached": round(per_month(i), 2)})
        cells.append({"f": f"SUM(B{row_no}:M{row_no})", "cached": round(total, 2), "bold": True})
        m.row(*cells)
    month_row("MAU, чел", 2, lambda i: mau_vals[i], sum(mau_vals))
    month_row("Заказы, шт", 3, lambda i: order_vals[i], sum(order_vals))
    month_row("GMV, ₽", 4, lambda i: order_vals[i] * aov, sum(order_vals) * aov)
    month_row("Выручка платформы, ₽", 5, lambda i: order_vals[i] * aov * take, sum(order_vals) * aov * take)
    month_row("Валовая маржа, ₽", 6, lambda i: order_vals[i] * aov * take * marg, sum(order_vals) * aov * take * marg)
    _funnel_sheet(wb, p.get("funnel"))
    return wb


def _funnel_sheet(wb: Workbook, funnel: dict | None) -> None:
    """PRO-51: воронка с явными единицами шагов — визиты, установки, регистрации
    и экспорты разные шаги; конверсия считается только между соседними шагами.
    Секция funnel в calcs.json: {"steps": [{"name": ..., "value": ...}]}."""
    steps = [st for st in ((funnel or {}).get("steps") or []) if isinstance(st, dict)]
    if not steps:
        return
    f = wb.sheet("Воронка", widths={1: 26, 2: 14, 3: 20, 4: 38})
    f.row("Шаг воронки (единица у каждого шага своя)", "Значение/мес", "Конверсия к предыдущему шагу", "Примечание")
    for i, st in enumerate(steps):
        name = st.get("name") or f"Шаг {i + 1}"
        val = st.get("value")
        prev = steps[i - 1].get("value") if i else None
        conv = (val / prev if (isinstance(val, (int, float)) and prev) else None)
        f.row(name, val if val is not None else "—",
              "—" if conv is None else {"f": f"B{i + 2}/B{i + 1}", "cached": conv, "pct": True},
              st.get("note", ""))
    f.row("Примечание", "визиты, установки, регистрации и экспорты — разные шаги: не применяйте "
           "одну конверсию через несколько шагов и не смешивайте единицы")


# ---------- когортное удержание ----------

def cohort(p: dict) -> Workbook:
    sizes = list(p["sizes"])[:MONTHS]
    ret = list(p["retention"])[:MONTHS] + [0.0] * max(0, MONTHS - len(p["retention"]))
    wb = Workbook()
    v = wb.sheet("Ввод", widths={1: 30})
    v.row("Месяц жизни", *[f"M{i}" for i in range(MONTHS)])
    v.row("Удержание, % от когорты", *[{"v": r, "pct": True, "bold": True} for r in ret])
    for i, sz in enumerate(sizes):
        v.row(f"Размер когорты {i + 1} (вход в M{i})", sz)
    for key, label in (("retention", "Удержание"), ("sizes", "Размеры когорт")):
        why = _why(p, key)
        if why:
            v.row(label, why)
    if p.get("_filled"):
        v.row("Расчётные точки удержания", ", ".join(f"M{i}" for i in p["_filled"])
              + ": в документах их нет, кривая достроена между известными точками")
    c = wb.sheet("Когорты", widths={1: 24, 2: 10})
    c.row("Когорта", "Размер", *[f"M{i}" for i in range(MONTHS)])
    for ci, sz in enumerate(sizes):
        r = ci + 2
        cells = [f"Когорта {ci + 1}", {"f": f"'Ввод'!B{3 + ci}", "cached": sz}]
        for j in range(MONTHS):
            from .xlsx import col_letter
            ret_col = col_letter(j + 2)  # B..M в «Ввод»
            cells.append({"f": f"$B{r}*'Ввод'!{ret_col}$2", "cached": round(sz * ret[j], 2)})
        c.row(*cells)
    totals = ["Активные, все когорты", None]
    for j in range(MONTHS):
        letter = col_ref(j + 3)  # C..N в «Когорты»
        total = round(sum(sz * ret[j] for sz in sizes), 2)
        totals.append({"f": f"SUM({letter}2:{letter}{len(sizes) + 1})", "cached": total, "bold": True})
    c.row(*totals)
    k = wb.sheet("Метрики удержания", widths={1: 40, 2: 12, 3: 50})
    k.row("Показатель", "Значение", "Интерпретация")
    for label, idx in (("Retention M1", 1), ("Retention M3", 3), ("Retention M6", 6)):
        from .xlsx import col_letter
        rc = col_letter(idx + 2)
        k.row(label, {"f": f"'Ввод'!{rc}2", "cached": ret[idx], "pct": True},
              "ранний провал M1–M3 — проблема ценности; плато — привычка сформирована")
    return wb


# ---------- размер рынка ----------

PESTEL_KEYS = {"Политико-правовые": "political", "Экономические": "economic", "Социальные": "social",
               "Технологические": "technological", "Экологические": "environmental",
               "Рыночные и конкуренция": "market"}


def market(p: dict) -> Workbook:
    pam, tam, sam, som = p["pam"], p["tam_share"], p["sam_share"], p["som_share"]
    wb = Workbook()
    v = wb.sheet("Ввод", widths={1: 40, 2: 14, 3: 50})
    v.row("Параметр", "Значение", "Комментарий")
    v.row("PAM — рынок-родитель, ₽/год", pam, _why(p, "pam", "внешние обзоры: численность × частота × цена"))
    v.row("Доля TAM от PAM", {"v": tam, "pct": True}, _why(p, "tam_share", "доля рынка, которую закрывает класс решений"))
    v.row("Доля SAM от TAM", {"v": sam, "pct": True}, _why(p, "sam_share", "целевые сегменты, каналы и гео"))
    v.row("Доля SOM от SAM", {"v": som, "pct": True}, _why(p, "som_share", "реалистичная доля за 3 года при текущих ресурсах"))
    v.row("Примечание", "SOM сверьте с bottom-up: модель роста не должна противоречить")
    f = wb.sheet("Воронка", widths={1: 38, 2: 18, 3: 52})
    f.row("Уровень", "₽/год", "Как считаем")
    f.row("PAM — все, кого касается проблема", {"f": "'Ввод'!B2", "cached": pam}, "рынок-родитель")
    f.row("TAM — доступно с нашим классом продукта",
          {"f": "B2*'Ввод'!B3", "cached": round(pam * tam)}, "PAM × доля")
    f.row("SAM — целевой сегмент и гео запуска",
          {"f": "B3*'Ввод'!B4", "cached": round(pam * tam * sam)}, "TAM × доля")
    f.row("SOM — реалистичный захват, 3 года",
          {"f": "B4*'Ввод'!B5", "cached": round(pam * tam * sam * som), "bold": True}, "SAM × доля")
    p_ = wb.sheet("PESTEL", widths={1: 20, 2: 34, 3: 12, 4: 14, 5: 12, 6: 26, 7: 30})
    p_.row("Фактор", "Что происходит", "Тренд ↑/↓/→", "Влияние −3…+3", "Вероятность", "Возможность / угроза", "Действие")
    for dom in ("Политико-правовые", "Экономические", "Социальные", "Технологические", "Экологические", "Рыночные и конкуренция"):
        rows = (p.get("pestel") or {}).get(PESTEL_KEYS[dom]) or [[]]
        for cells in rows:  # факторы среды из calcs.json → market.pestel; пусто — строка-заготовка
            p_.row(dom, *(list(cells) + [""] * 6)[:6])
    return wb


# ---------- взвешенный скоринг вариантов (03) ----------

def options_totals(p: dict) -> list[tuple[str, float, str | None]]:
    """PRO-51: взвешенный скоринг вариантов — Σ(вес × балл), не сумма равных баллов;
    критерий с filter (порог) отсекает вариант с баллом ниже порога ещё до сравнения сумм."""
    criteria = p.get("criteria") or []
    out = []
    for v in p.get("variants") or []:
        scores = list(v.get("scores") or [])
        total, reason = 0.0, None
        for i, c in enumerate(criteria):
            s = scores[i] if i < len(scores) else 0
            w = c.get("weight") if isinstance(c.get("weight"), (int, float)) else 1
            total += w * s
            flt = c.get("filter")
            if reason is None and flt is not None and s < flt:
                reason = f"отсеян фильтром: {c.get('name') or i + 1} = {s} < {flt}"
        out.append((v.get("name") or f"Вариант {len(out) + 1}", round(total, 2), reason))
    return out


def options_table(p: dict, lang: str = "ru") -> str:
    """Markdown-таблица сравнения с числовыми весами и взвешенной суммой —
    вставляется в «Сравнение» 03_options.md; веса видны."""
    tr = xlsx_en._text if lang == "en" else (lambda x: x)
    cell = lambda x: tr(str(x)).replace("|", "/")
    criteria = p.get("criteria") or []
    variants = p.get("variants") or []
    rows = [["Критерий (из цели брифа)", "Вес"] + [v.get("name") or f"Вариант {i + 1}" for i, v in enumerate(variants)]]
    for i, c in enumerate(criteria):
        w = c.get("weight") if isinstance(c.get("weight"), (int, float)) else 1
        flt = c.get("filter")
        mark = "" if flt is None else f" ({'threshold' if lang == 'en' else 'порог'} ≥ {flt})"
        cells = [c.get("name") or f"Критерий {i + 1}", f"{w}{mark}"]
        for v in variants:
            scores = list(v.get("scores") or [])
            cells.append(str(scores[i]) if i < len(scores) else "0")
        rows.append(cells)
    totals = options_totals(p)
    best = max((t for _, t, r in totals if r is None), default=None)
    out = ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows]
    out.insert(1, "|---|---|" + "---|" * len(variants))
    out.append(f"| **{tr('Сумма (взвешенная: Σ вес × балл)')}** | | " + " | ".join(
        (f"**{t:g}**" if r is None else f"~~{t:g}~~") for _, t, r in totals) + " |")
    out.append(f"| {tr('Статус')} | | " + " | ".join(
        cell("лидер" if r is None and t == best else (r or "")) for _, t, r in totals) + " |")
    return "\n".join(out)


def options(p: dict) -> Workbook:
    """Лист «Сравнение» options_scoring.xlsx: веса и пороги-фильтры видны,
    сумма взвешенная, отсеянные варианты помечены."""
    wb = Workbook()
    criteria = p.get("criteria") or []
    variants = p.get("variants") or []
    s = wb.sheet("Сравнение", widths={1: 34, 2: 12})
    s.row("Критерий (из цели брифа)", "Вес",
          *[v.get("name") or f"Вариант {i + 1}" for i, v in enumerate(variants)])
    for i, c in enumerate(criteria):
        cells = [c.get("name") or f"Критерий {i + 1}",
                 {"v": c.get("weight") if isinstance(c.get("weight"), (int, float)) else 1, "bold": True}]
        for v in variants:
            scores = list(v.get("scores") or [])
            cells.append(scores[i] if i < len(scores) else 0)
        s.row(*cells)
    totals = options_totals(p)
    best = max((t for _, t, r in totals if r is None), default=None)
    s.row("Сумма (взвешенная: Σ вес × балл)", None,
          *[{"f": f"SUMPRODUCT($B2:$B{len(criteria) + 1},{col_ref(k)}2:{col_ref(k)}{len(criteria) + 1})", "cached": t,
             "bold": r is None} if criteria else 0 for k, (_, t, r) in enumerate(totals, 3)])
    s.row("Статус", None,
          *[("лидер" if r is None and t == best else (r or "")) for _, t, r in totals])
    s.row("Примечание", p.get("note",
          "вариант с баллом ниже порога фильтра исключается до сравнения сумм"))
    return wb


# ---------- каркас calcs.json из документов ----------

DOCS = ("02_situation.md", "04_product_strategy.md", "06_validation_plan.md", "07_quality_review.md")
ECON_HEADING = re.compile(r"^#{1,6}\s+.*(?:эконом|econom)", re.IGNORECASE)
NUMTOK = r"\d[\d\u00a0\u202f ]*(?:[.,]\d+)?"
TAG_RE = re.compile(r"\[(C|S)(\d{1,4})\]")
RET_ANCHOR = re.compile(r"(?:удержани\w*|retention\w*)[^%\d\[]{0,12}M\s*(?P<m>\d{1,2})", re.IGNORECASE)
RET_PCT = re.compile(rf"({NUMTOK})\s*%")
MULT = {"млрд": 1e9, "млн": 1e6, "тысяч": 1e3, "тыс": 1e3,
        "billion": 1e9, "bn": 1e9, "million": 1e6, "thousand": 1e3, "k": 1e3}
UNIT = r"(?P<u>тысяч\w*|тыс|млн|млрд|billion|bn\b|million|thousand|k\b)"
NOT_PCT = r"(?!\s*%|\d|[.,]\d)"  # «ARPU +15%» — не значение; без \d шаблон отступил бы и взял «1» из «15»
RANGE = rf"(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)"
MONEY = r"(?=₽|\$|€|£|руб|долл|евро)"
NOT_MONTHLY = r"годов|/\s*год|(?:в|за) год|квартал|annual|yearly|(?:per|a|/)\s*(?:year|quarter)|quarterly"

# Спецификации поиска: секция → ключи calcs.json. re — шаблоны с группами n (число)
# и опциональной u (единица: %, млрд, млн…); docs — документы по приоритету,
# econ_first — сначала раздел «Экономика» в 04, потом весь документ.
PARAM_SPECS: dict[str, list[dict]] = {
    "unit_econ": [
        dict(key="arpu", pct=False, skip=NOT_MONTHLY,
             re=[rf"ARPU[^%\d\[]{{0,12}}(?P<n>{NUMTOK}){NOT_PCT}\s*{UNIT}?"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="ARPU с C-тегом из «Экономики» 04, напр.: «ARPU 350 ₽/мес [C001]»"),
        dict(key="vc_share", pct=True,
             re=[rf"(?:переменн\w*|себестоимост\w*|\bVC\b)[^%\d\[]{{0,40}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)",
                 rf"variable\s+cost\w*[^%\d\[]{{0,40}}{RANGE}\s*(?P<u>%)"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="доля переменных затрат, % — «переменные затраты 25% [C001]»; коридор → середина"),
        dict(key="cac", pct=False,
             re=[rf"\bCAC\b[^%\d\[]{{0,12}}(?P<n>{NUMTOK})\s*{UNIT}?\.?\s*{MONEY}",
                 rf"\bCAC\b[^%\d\[/]{{0,12}}[$€£]\s*(?P<n>{NUMTOK})\s*{UNIT}?"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="CAC с валютой — «CAC 700 ₽ [C001]»; LTV/CAC и окупаемость CAC не подходят"),
        dict(key="churn_month", pct=True, skip=NOT_MONTHLY,
             re=[rf"(?:churn|отток\w*)[^%\d\[]{{0,30}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="отток в месяц, % — «churn 8%/мес [C001]» или из критериев 06; коридор → середина"),
    ],
    "growth": [
        dict(key="mau_start", pct=False,
             re=[rf"\bMAU\b[^%\d\[]{{0,25}}(?P<n>{NUMTOK}){NOT_PCT}\s*{UNIT}?"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="MAU на старте — «MAU на старте 50 000 [C001]»"),
        dict(key="mau_growth_month", pct=True, skip=NOT_MONTHLY,
             re=[rf"(?:рост\w*[^%\d\[]{{0,20}}\bMAU\b|\bMAU\b[^%\d\[]{{0,20}}рост\w*)[^%\d\[]{{0,20}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?",
                 rf"(?:grow\w*[^%\d\[]{{0,20}}\bMAU\b|\bMAU\b[^%\d\[]{{0,20}}grow\w*)[^%\d\[]{{0,20}}{RANGE}\s*(?P<u>%)"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="рост MAU, %/мес — «рост MAU 8%/мес [C001]»; коридор → середина"),
        dict(key="conv_order", pct=True,
             re=[rf"конверс\w*[^%\d\[]{{0,60}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,8}}{NUMTOK})?)\s*(?P<u>%)?",
                 rf"conversion\w*[^%\d\[]{{0,60}}{RANGE}\s*(?P<u>%)"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="конверсия активного в заказ, %/мес — «конверсия 4%/мес [C001]»; базлайны из "
                  "«С чем сравниваем» 06 не план (пропускаются); коридор → середина"),
        dict(key="orders_per_active", pct=False,
             re=[rf"заказ\w*[^%\d\[]{{0,30}}активн\w*[^%\d\[]{{0,20}}(?P<n>{NUMTOK})(?!\s*%)",
                 rf"orders\s+per\s+active\w*[^%\d\[]{{0,20}}(?P<n>{NUMTOK}){NOT_PCT}"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="заказов на активного, шт/мес — «заказов на активного 1,5 [C001]»"),
        dict(key="aov", pct=False,
             re=[rf"(?:средн\w*\s*чек\w*|\bAOV\b)[^%\d\[]{{0,15}}(?P<n>{NUMTOK})\s*{UNIT}?\.?\s*{MONEY}",
                 rf"(?:average\s+order(?:\s+value)?|\bAOV\b)[^%\d\[]{{0,15}}[$€£]\s*(?P<n>{NUMTOK})"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="средний чек с валютой — «средний чек 1 200 ₽ [C001]»"),
        dict(key="take_rate", pct=True,
             re=[rf"(?:take\s*rate|комисси\w+[^%\d\[]{{0,15}}платформ\w*)[^%\d\[]{{0,25}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="take rate платформы, % — «take rate 12% [C001]»; коридор → середина"),
        dict(key="margin", pct=True,
             re=[rf"марж\w*[^%\d\[]{{0,40}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?",
                 rf"margin\w*[^%\d\[]{{0,40}}{RANGE}\s*(?P<u>%)"],
             docs=[("04_product_strategy.md", True), ("06_validation_plan.md", False)],
             hint="валовая маржа, % — «валовая маржа 70% [C001]»; коридор → середина"),
    ],
    "cohort": [
        dict(key="sizes", pct=False, re=[], docs=[],
             hint="размеры когорт по месяцам входа — перенесите из воронки 06 вручную, напр.: [150, 200, 260]"),
        dict(key="retention", pct=True, re=[], docs=[],
             hint="кривая удержания M0–M11 — цели M1/M3/M6 из 06 заполняют свои слоты, остальное допишите"),
    ],
    "market": [
        dict(key="pam", pct=False,
             re=[rf"(?:\bPAM\b|рынок\w*|рынка)[^%\d\[]{{0,50}}{RANGE}\s*{UNIT}\w*\.?\s*{MONEY}",
                 rf"(?:\bPAM\b|market\w*)[^%\d\[]{{0,50}}[$€£]\s*{RANGE}\s*{UNIT}",
                 rf"\bPAM\b[^%\d\[]{{0,20}}{RANGE}{NOT_PCT}\s*{UNIT}?"],
             docs=[("02_situation.md", False), ("07_quality_review.md", False)],
             hint="рынок-родитель (PAM) — «рынок — 1,2–2,4 млрд ₽/год [S001]»; коридор → середина"),
        dict(key="tam_share", pct=True,
             re=[rf"\bTAM\b[^%\d\[]{{0,40}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?"],
             docs=[("02_situation.md", False), ("07_quality_review.md", False)],
             hint="доля TAM от PAM, % — «TAM 60% [C001]»; коридор → середина"),
        dict(key="sam_share", pct=True,
             re=[rf"\bSAM\b[^%\d\[]{{0,40}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?"],
             docs=[("02_situation.md", False), ("07_quality_review.md", False)],
             hint="доля SAM от TAM, % — «SAM 40% [C001]»; коридор → середина"),
        dict(key="som_share", pct=True,
             re=[rf"\bSOM\b[^%\d\[]{{0,40}}(?P<n>{NUMTOK}(?:[^%\d\[]{{0,4}}{NUMTOK})?)\s*(?P<u>%)?"],
             docs=[("02_situation.md", False), ("07_quality_review.md", False)],
             hint="доля SOM от SAM, % — «SOM 5% [C001]»; коридор → середина"),
    ],
}


def _num(text: str) -> float:
    """«1 200», «1,5», «2 603» → float. Для новых проверок используйте parse_number:
    он различает тысячные и десятичные запятые (BUG B-06/B-08)."""
    return parse_number(text)


_THOUSANDS_COMMA = re.compile(r"^[1-9]\d{0,2}(,\d{3})+$")


def parse_number(text: str) -> float:
    """Число из токена с разделителями (BUG B-06/B-08, внешний аудит):
    «22 500» → 22500; «13,195» (запятая + ровно 3 цифры — тысячный разряд) → 13195;
    «8,9» (запятая + 1–2 цифры — RU десятичная) → 8.9; «1,234.5» (EN) → 1234.5."""
    t = (text.replace("\u00a0", "").replace("\u202f", "").replace(" ", ""))
    if _THOUSANDS_COMMA.match(t):
        return float(t.replace(",", ""))
    if "." in t:  # «1,234.5», «1,234,567.8» — запятая отделяет тысячи
        return float(t.replace(",", ""))
    return float(t.replace(",", "."))


def _grab(line: str, pattern: str, pct: bool = False, skip: str = "") -> tuple[float, str, int] | None:
    """Первое число по шаблону: (значение, единица, позиция числа в строке).
    Позиция (старт группы n) нужна, чтобы приписать числу ближайший C/S-тег:
    у числа в этой строке свой тег стоит сразу после него. Коридор «2–5» → середина."""
    for m in re.finditer(pattern, line, re.IGNORECASE):
        if skip and re.search(skip, line[max(0, m.start() - 12):m.end() + 12], re.IGNORECASE):
            continue  # годовой отток или выручка — не месячный параметр
        nums = [_num(t) for t in re.findall(NUMTOK, m.group("n"))]
        if not nums:
            continue
        raw = round(nums[0] if len(nums) == 1 else (nums[0] + nums[-1]) / 2, 6)
        unit = (m.groupdict().get("u") or "").lower()
        if pct and "%" not in unit and raw >= 1:
            continue  # «отток 3 000 абонентов», «TAM 12 млрд» — не доля
        return raw, unit, m.start("n")
    return None


def _normalize(raw: float, unit: str, pct: bool) -> float:
    """% → доля; «млрд/млн/тыс» → множитель; доля без % (60 → 0,6)."""
    if "%" in unit:
        raw /= 100
    elif pct and raw > 1:
        raw /= 100
    else:
        for word, mult in MULT.items():
            if unit.startswith(word):
                raw *= mult
                break
    return round(raw, 6)


def _ctag(line: str, pos: int = 0) -> str | None:
    """Тег (C при наличии, иначе S), ближайший к числу — pos это позиция числа
    из _grab. На multi-tag строке («…ARPU 350 ₽ [C001]; конверсия 4% [C002]»)
    последний тег или соседний приписали бы числу чужой источник.
    При равных дистанциях — тег раньше в строке."""
    tags = [(abs(m.start() - pos), m.start(), m.group(1) + m.group(2))
            for m in TAG_RE.finditer(line)]
    if not tags:
        return None
    cs = [t for t in tags if t[2].startswith("C")]
    return min(cs or tags)[2]


def _econ_lines(lines: list[str]) -> list[str]:
    """Строки раздела «Экономика» в 04 — приоритетная зона поиска."""
    out, inside = [], False
    for ln in lines:
        if ln.startswith("#"):
            inside = bool(ECON_HEADING.match(ln))
            continue
        if inside:
            out.append(ln)
    return out


COMPARE_HEADING = re.compile(r"^#{1,6}\s+.*(?:сравнива|compar)", re.IGNORECASE)


def _plan_lines(lines: list[str]) -> list[str]:
    """Строки вне разделов «С чем сравниваем» (06): базлайн — не план-значение,
    коридор freemium-конверсий из базлайна не должен стать conv_order."""
    out, inside = [], False
    for ln in lines:
        if ln.startswith("#"):
            inside = bool(COMPARE_HEADING.match(ln))
        if not inside:
            out.append(ln)
    return out


def _retention(docs: dict[str, list[str]]) -> tuple[list, str] | None:
    """Цели удержания из 06: «удержание M1 с 32% до 40%» → слот M1 = 0,4.
    Спан процентов ограничен ближайшей границей — следующий якорь, следующая
    ссылка на месяц (M<н>) или C/S-тег: иначе «удержание M1 …, M3 45%»
    записало бы 45% в слот M1."""
    slots: dict[int, float] = {}
    notes: list[str] = []
    for name in ("06_validation_plan.md", "04_product_strategy.md"):
        for line in docs.get(name) or []:
            anchors = list(RET_ANCHOR.finditer(line))
            for i, m in enumerate(anchors):
                mi = int(m.group("m"))
                if not 0 <= mi < MONTHS:
                    continue
                rest = line[m.end():]
                cuts = [len(rest)]
                if i + 1 < len(anchors):  # следующий якорь удержани*/retention*
                    cuts.append(max(0, anchors[i + 1].start() - m.end()))
                mref = re.search(r"M\s*\d", rest)  # ссылка на другой месяц в этой же строке
                if mref:
                    cuts.append(mref.start())
                br = rest.find("[")  # C/S-тег и прочее в скобках — за границей спана
                if br >= 0:
                    cuts.append(br)
                pcts = RET_PCT.findall(rest[:min(cuts)])
                if not pcts:
                    continue
                val = _num(pcts[-1])  # «с 32% до 40%» — берём целевое
                if val > 1:
                    val /= 100
                slots[mi] = val
                tag = _ctag(line, m.start())  # ближайший к якорю тег
                if tag:
                    notes.append(f"{name} [{tag}]: M{mi}={val:g}")
    if not slots:
        return None
    vals: list = [1.0] + [None] * (MONTHS - 1)  # M0 — вход когорты = 100%
    for mi, v in slots.items():
        vals[mi] = v
    return vals, ("; ".join(notes[:3]) if notes else "цели удержания из 06/04")


def _merge(base: dict, cfg: dict | None) -> dict:
    """Слияние примера и секции calcs.json: null и _-ключи не ломают книги.
    В списках null заполняется примером на своей позиции; null в хвосте за
    пределами примера заполнить нечем — список обрезается на нём, позиции
    никогда не сдвигаются (размер когорты 8 не становится размером когорты 7)."""
    out = dict(base)
    for k, v in (cfg or {}).items():
        if k.startswith("_") or v is None:
            continue
        if isinstance(v, list):
            base_list = list(base.get(k) or [])
            if k == "retention" and base_list:
                out[k] = [(v[i] if i < len(v) and v[i] is not None else base_list[i])
                          for i in range(len(base_list))]
            else:
                merged = [(base_list[i] if i < len(base_list) and x is None else x)
                          for i, x in enumerate(v)]
                for i, x in enumerate(merged):
                    if x is None:  # null за пределами примера — обрезаем здесь, не сдвигая хвост
                        merged = merged[:i]
                        break
                out[k] = merged if merged else base_list
        else:
            out[k] = v
    return out


def scaffold_stats(cfg: dict) -> tuple[int, int]:
    """Сколько параметров заполнено (не null) из скольких всего."""
    total = sum(len(specs) for specs in PARAM_SPECS.values())
    found = sum(1 for section, specs in PARAM_SPECS.items()
                for spec in specs if (cfg.get(section) or {}).get(spec["key"]) is not None)
    return found, total


def scaffold(pdir: Path) -> tuple[dict, int, int]:
    """Каркас calcs.json из 02/04/06/07: найденные числа — с C/S-тегом в _notes,
    ненайденные — null + подсказка в _hints. Числу приписывается ближайший к нему
    тег, разделы «С чем сравниваем» (06) пропускаются — базлайн не план-значение.
    Заданные вручную значения не трогает, их _notes/_hints сохраняет."""
    docs: dict[str, list[str]] = {}
    for name in DOCS:
        p = pdir / "outputs" / name
        docs[name] = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    econ = {name: _econ_lines(docs[name]) for name in DOCS}
    docs = {name: _plan_lines(lines) for name, lines in docs.items()}  # базлайны «С чем сравниваем» — не план
    existing = core.read_json(pdir / "calcs.json", {}) or {}

    cfg: dict[str, dict] = {}
    for section in ("unit_econ", "growth", "cohort", "market"):
        old_sec = existing.get(section) or {}
        old = {k: v for k, v in old_sec.items() if not k.startswith("_")}
        sec: dict = {k: v for k, v in old.items() if v is not None}
        old_notes: dict = old_sec.get("_notes") or {}
        old_hints: dict = old_sec.get("_hints") or {}
        notes: dict[str, str] = {}
        hints: dict[str, str] = {}
        for spec in PARAM_SPECS[section]:
            key = spec["key"]
            if key in sec:
                continue  # задано вручную — не перетираем
            if key == "retention":
                got = _retention(docs)
                if got is not None:
                    sec[key], notes[key] = got
                else:
                    sec[key], hints[key] = None, spec["hint"]
                continue
            hit = False
            for doc, econ_first in spec["docs"]:
                lines = docs.get(doc) or []
                pools = ([econ[doc]] if econ_first and econ[doc] else []) + [lines]
                for pool in pools:
                    for line in pool:
                        for pat in spec["re"]:
                            grabbed = _grab(line, pat, spec["pct"], spec.get("skip", ""))
                            if grabbed is None:
                                continue
                            raw, unit, pos = grabbed
                            tag = _ctag(line, pos)  # ближайший к числу тег, не последний в строке
                            if not tag:
                                continue  # число без источника не переносим
                            sec[key] = _normalize(raw, unit, spec["pct"])
                            snippet = line.strip()
                            notes[key] = (f"{doc} [{tag}]: {snippet[:77]}…" if len(snippet) > 80
                                          else f"{doc} [{tag}]: {snippet}")
                            hit = True
                            break
                        if hit:
                            break
                    if hit:
                        break
                if hit:
                    break
            if not hit:
                sec[key], hints[key] = None, spec["hint"]
        if section == "unit_econ" and "note" not in sec:
            sec["note"] = ("числа взяты из документов проекта, источник указан в комментарии; «нет данных» — "
                           "впишите значение, показатели пересчитаются")
        if notes or old_notes:  # provenance ручных и прошлых значений переживает повторный запуск
            kept = {k: v for k, v in old_notes.items()
                    if k in sec and k not in notes and sec.get(k) is not None}
            sec["_notes"] = {**kept, **notes}
        pct_keys = {sp["key"] for sp in PARAM_SPECS[section] if sp["pct"]}
        hints = {k: h + (" · в calcs.json пишите долю: 25% → 0.25" if k in pct_keys and "0.25" not in h else "")
                 for k, h in hints.items()}
        if hints or old_hints:  # пользовательскую подсказку всё ещё-null ключа не перетираем
            sec["_hints"] = {**hints,
                             **{k: v for k, v in old_hints.items() if k in sec and sec.get(k) is None}}
        cfg[section] = sec
    for k, v in existing.items():  # пользовательские секции не теряем
        if k not in cfg and not k.startswith("_"):
            cfg[k] = v
    core.write_json(pdir / "calcs.json", cfg)
    found, total = scaffold_stats(cfg)
    core.log(pdir, "action", f"Каркас calcs.json: {found}/{total} чисел найдено в 02/04/06/07",
             tool="pfs calc scaffold")
    return cfg, found, total


# ---------- реестр и запуск ----------

BUILDERS = {
    "unit-econ": (unit_econ, "unit_economics.xlsx"),
    "growth": (growth, "growth_model.xlsx"),
    "cohort": (cohort, "cohort_retention.xlsx"),
    "market": (market, "market_sizing.xlsx"),
}
KEYS_BY_SECTION = {"unit-econ": "unit_econ", "growth": "growth", "cohort": "cohort", "market": "market"}


def has_data(cfg: dict) -> bool:
    """Есть ли в calcs.json хоть одно число проекта (каркас с null — ещё не данные)."""
    return any(v is not None for sec in KEYS_BY_SECTION.values() for n, v in ((cfg or {}).get(sec) or {}).items()
               if n != "note" and not n.startswith("_"))


def run(pdir: Path, which: str = "all", examples: bool = True) -> list[Path]:
    """Собрать Excel-приложения в outputs/attachments/ и записать в журнал.
    examples=False (пакет комитета) — книги-примеры не собираются: числа из примера руководитель
    примет за расчёт, хотя отчёт говорит, что данных нет.
    options — отдельный расчёт: взвешенный скоринг вариантов (03) + таблица .md."""
    allowed = ("all", "options", *BUILDERS)
    if which not in allowed:
        raise core.PfsError(f"какой расчёт: {', '.join(allowed)}")
    cfg = core.read_json(pdir / "calcs.json", {})
    validate(cfg)
    lang = i18n.lang_of(pdir)
    sign = xlsx_en.currency(pdir, cfg, lang)
    out = pdir / "outputs" / "attachments"
    out.mkdir(parents=True, exist_ok=True)
    if which == "options":  # PRO-51: вне «all» — осмыслен, когда сравнение вариантов уже есть
        opts = _merge(DEFAULTS["options"], cfg.get("options"))
        paths = [xlsx_en.localize(options(opts), lang, sign).save(out / "options_scoring.xlsx")]
        md = out / "options_scoring.md"
        md.write_text(options_table(opts, lang) + "\n", encoding="utf-8")
        paths.append(md)
        core.log(pdir, "action", "Скоринг вариантов: outputs/attachments/options_scoring.xlsx, "
                 "options_scoring.md", tool="pfs calc options")
        return paths
    keys = list(BUILDERS) if which == "all" else [which]
    def filled(k: str) -> bool:  # каркас с одними null и подсказками — ещё не данные
        return any(v is not None for n, v in (cfg.get(KEYS_BY_SECTION[k]) or {}).items()
                   if n != "note" and not n.startswith("_"))
    if which == "all" and (not examples or any(filled(k) for k in keys)):
        # в «all» книга без своей секции в calcs.json — чистый пример «ПРИМЕР», к задаче не относится:
        # в пакет комитета не кладём (находка сквозного прогона); явный pfs calc <книга> строит её всегда
        keep = [k for k in keys if filled(k) or (k == "growth" and cfg.get("funnel"))]
        for k in set(keys) - set(keep):  # книга-пример от прошлой сборки — тоже не в пакете
            (out / BUILDERS[k][1]).unlink(missing_ok=True)
        keys = keep
    paths = []
    for key in keys:
        fn, fname = BUILDERS[key]
        p = params(KEYS_BY_SECTION[key], cfg.get(KEYS_BY_SECTION[key]))
        if key == "growth":  # PRO-51: воронка с явными единицами шагов — секция funnel
            p["funnel"] = cfg.get("funnel") or {}
        path = xlsx_en.localize(fn(p), lang, sign).save(out / fname)
        core.log(pdir, "action", f"Excel-приложение: outputs/attachments/{fname}", tool="pfs calc")
        paths.append(path)
    return paths
