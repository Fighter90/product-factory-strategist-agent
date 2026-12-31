"""Английские подписи и валюта для Excel-приложений проектов с lang=en.

Построители книг (calc, roadmap) пишут подписи по-русски; здесь готовая книга
переводится целиком: имена листов, ссылки на листы в формулах, заголовки и
комментарии. Данные пользователя (имена, описания, примечания) не трогаются.
Валюта: calcs.json → "currency", иначе первый знак $ € £ ₽ в разделе «Экономика» 04,
иначе ₽ для русских проектов и $ для английских.
"""
from __future__ import annotations

import re
from pathlib import Path

from .xlsx import Workbook

SHEETS = {
    "Ввод": "Input", "Юнит-экономика": "Unit economics",
    "Чувствительность LTV/CAC": "LTV CAC sensitivity", "Чувствительность LTV CAC": "LTV CAC sensitivity",
    "Сценарии": "Scenarios", "Модель 12 мес": "12-month model", "Воронка": "Funnel",
    "Когорты": "Cohorts", "Метрики удержания": "Retention metrics", "Сравнение": "Comparison",
    "Проекты": "Projects", "Фичи по проектам": "Features by project", "Легенда": "Legend",
}

CELLS = {
    "Параметр": "Parameter", "Значение": "Value", "Комментарий": "Comment", "Примечание": "Note",
    "Показатель": "Metric", "Как считается": "How it is calculated", "Как считаем": "How it is calculated",
    "цена тарифа из стратегии монетизации [C###]": "plan price from the monetisation strategy [C###]",
    "доля в базе платящих": "share of the paying base",
    "ARPU средневзвешенный, ₽/мес": "Weighted average ARPU, ₽/month",
    "Σ(цена × доля) — не цена топ-тарифа (M-unit-economics)":
        "Σ(price × share), not the price of the top plan (M-unit-economics)",
    "ARPU — выручка с юнита, ₽/мес": "ARPU — revenue per unit, ₽/month",
    "выручка на одного активного платящего": "revenue per active paying customer",
    "Доля переменных затрат (VC)": "Variable cost share (VC)",
    "себестоимость обслуживания, платежные комиссии": "cost to serve, payment fees",
    "CAC — привлечение юнита, ₽": "CAC — cost to acquire a unit, ₽",
    "маркетинг и промо на одного нового юнита": "marketing and promotion per new unit",
    "Конверсия free → paid": "Free-to-paid conversion",
    "доля платящих среди привлечённых (freemium)": "share of acquired users who pay (freemium)",
    "CAC платящего (freemium), ₽": "CAC per paying customer (freemium), ₽",
    "CAC / конверсия free→paid — деление LTV на «маркетинговый» CAC завышает LTV/CAC":
        "CAC / free-to-paid conversion; dividing LTV by the marketing CAC overstates LTV/CAC",
    "Отток в месяц (churn)": "Monthly churn", "доля ушедших за месяц": "share lost per month",
    "Валовая маржа юнита (CM), ₽/мес": "Contribution margin per unit (CM), ₽/month",
    "ARPU × (1 − доля VC)": "ARPU × (1 − VC share)",
    "Средний срок жизни юнита, мес": "Average customer lifetime, months", "1 / отток": "1 / churn",
    "LTV, ₽": "LTV, ₽", "CM × срок жизни": "CM × lifetime",
    "LTV / CAC платящего": "LTV / CAC per paying customer",
    "ориентир: ≥ 3; freemium — от CAC платящего": "benchmark: ≥ 3; freemium: on CAC per paying customer",
    "ориентир: ≥ 3": "benchmark: ≥ 3", "Пейбек CAC, мес": "CAC payback, months",
    "CAC / CM; ориентир ≤ 12 мес": "CAC / CM; benchmark ≤ 12 months", "Доля CAC в LTV": "CAC as a share of LTV",
    "расход на привлечение в lifetime-выручке юнита": "acquisition cost within lifetime value",
    "Отток ↓ / VC →": "Churn ↓ / VC →",
    "Пессимистичный": "Pessimistic", "База": "Base", "Оптимистичный": "Optimistic",
    "ARPU, ₽/мес": "ARPU, ₽/month", "Валовая маржа (CM), ₽/мес": "Contribution margin (CM), ₽/month",
    "CAC платящего, ₽": "CAC per paying customer, ₽",
    "у каждого сценария свой набор допущений: не смешивайте CAC органики "
    "и платного канала в одной колонке — разделяйте их по сценариям":
        "each scenario has its own assumptions: do not mix organic and paid CAC in one column",
    "MAU на старте": "MAU at start", "Рост MAU, %/мес": "MAU growth, %/month",
    "Конверсия активного в заказ, %/мес": "Active-to-order conversion, %/month",
    "Заказов на активного, шт/мес": "Orders per active user per month",
    "Средний чек (AOV), ₽": "Average order value (AOV), ₽",
    "Take rate — доля платформы в GMV": "Take rate — platform share of GMV",
    "Валовая маржа, % от выручки": "Gross margin, % of revenue", "Σ 12 мес": "Σ 12 months",
    "MAU, чел": "MAU, users", "Заказы, шт": "Orders", "GMV, ₽": "GMV, ₽",
    "Выручка платформы, ₽": "Platform revenue, ₽", "Валовая маржа, ₽": "Gross margin, ₽",
    "Шаг воронки (единица у каждого шага своя)": "Funnel step (each step has its own unit)",
    "Значение/мес": "Value/month", "Конверсия к предыдущему шагу": "Conversion from the previous step",
    "визиты, установки, регистрации и экспорты — разные шаги: не применяйте "
    "одну конверсию через несколько шагов и не смешивайте единицы":
        "visits, installs, signups and exports are different steps: do not apply one conversion "
        "across several steps and do not mix units",
    "Месяц жизни": "Month of life", "Удержание, % от когорты": "Retention, % of cohort",
    "Когорта": "Cohort", "Размер": "Size", "Активные, все когорты": "Active, all cohorts",
    "Интерпретация": "Interpretation",
    "ранний провал M1–M3 — проблема ценности; плато — привычка сформирована":
        "an early drop in M1–M3 points to a value problem; a plateau means the habit has formed",
    "PAM — рынок-родитель, ₽/год": "PAM — parent market, ₽/year",
    "внешние обзоры: численность × частота × цена": "external data: number of customers × frequency × price",
    "Доля TAM от PAM": "TAM share of PAM", "доля рынка, которую закрывает класс решений":
        "share of the market this class of product can serve",
    "Доля SAM от TAM": "SAM share of TAM", "целевые сегменты, каналы и гео": "target segments, channels and geography",
    "Доля SOM от SAM": "SOM share of SAM", "реалистичная доля за 3 года при текущих ресурсах":
        "realistic share in 3 years with current resources",
    "SOM сверьте с bottom-up: модель роста не должна противоречить":
        "check SOM bottom-up: it must not contradict the growth model",
    "Уровень": "Level", "₽/год": "₽/year", "PAM — все, кого касается проблема": "PAM — everyone with the problem",
    "рынок-родитель": "parent market", "TAM — доступно с нашим классом продукта": "TAM — reachable with this class of product",
    "PAM × доля": "PAM × share", "SAM — целевой сегмент и гео запуска": "SAM — target segment and launch geography",
    "TAM × доля": "TAM × share", "SOM — реалистичный захват, 3 года": "SOM — realistic capture, 3 years",
    "SAM × доля": "SAM × share", "Фактор": "Factor", "Что происходит": "What is happening",
    "Тренд ↑/↓/→": "Trend ↑/↓/→", "Влияние −3…+3": "Impact −3…+3", "Вероятность": "Probability",
    "Возможность / угроза": "Opportunity / threat", "Действие": "Action",
    "Политико-правовые": "Political and legal", "Экономические": "Economic", "Социальные": "Social",
    "Технологические": "Technological", "Экологические": "Environmental",
    "Рыночные и конкуренция": "Market and competition",
    "Критерий (из цели брифа)": "Criterion (from the goal in the brief)", "Вес": "Weight",
    "Сумма (взвешенная: Σ вес × балл)": "Total (weighted: Σ weight × score)", "Статус": "Status", "лидер": "leader",
    "вариант с баллом ниже порога фильтра исключается до сравнения сумм":
        "an option scoring below a filter threshold is excluded before totals are compared",
    "нет данных": "no data", "ПРИМЕР: данных проекта нет, замените": "EXAMPLE: no project data, replace it",
    "Размеры когорт": "Cohort sizes", "Удержание": "Retention", "Расчётные точки удержания": "Estimated retention points",
    "числа взяты из документов проекта, источник указан в комментарии; «нет данных» — "
    "впишите значение, показатели пересчитаются":
        "figures come from the project documents, the source is in the comment; where it says \"no data\", "
        "enter a value and the metrics recalculate",
    # примеры-заглушки
    "реализуемость": "feasibility", "эффект на метрику цели": "effect on the goal metric",
    "риски и затраты": "risks and costs", "A — оставить как есть": "A — keep as is",
    "B — ставка на сегмент": "B — bet on one segment", "C — закрыть направление": "C — shut the product down",
    "ПРИМЕР — замените веса и баллы на критерии цели брифа; pfs calc options строит таблицу и лист Excel":
        "EXAMPLE: replace the weights and scores with criteria from the brief",
    "ПРИМЕР — замените на данные проекта в calcs.json; каждое значение подкрепите C###":
        "EXAMPLE — replace with project data in calcs.json; back every value with a C### tag",
    # роудмап
    "Проект": "Project", "Инициатива": "Initiative", "Команда": "Team", "Старт": "Start", "Завершение": "End",
    "Периоды": "Periods", "Описание": "Description", "Приоритет": "Priority", "Фаза": "Phase",
    "Фича": "Feature", "Длительность (нед)": "Duration (weeks)", "Риск": "Risk",
    "план": "planned", "в работе": "in progress", "сделано": "done", "риск": "at risk",
    "Роудмап — как читать и править": "Roadmap — how to read and edit", "Формат": "Format",
    "гибкий роудмап из Google Sheets: лист «Проекты» — по проектам, "
    "«Фичи по проектам» — фичи, сгруппированные по проектам; отрезки задач "
    "отмечены заливкой в колонках периодов справа":
        "the Projects sheet lists projects, Features by project lists features grouped by project; "
        "task spans are the filled cells in the period columns on the right",
    "Данные": "Data",
    "источник: projects/<slug>/roadmap.json или этапы outcome-роадмапа из "
    "04_product_strategy.md; сроки — из названий этапов, без срока — подряд по кварталам":
        "source: projects/<slug>/roadmap.json or the outcome roadmap stages in 04_product_strategy.md; "
        "dates come from the stage names, stages without dates are laid out quarter by quarter",
    "синий — запланировано (not started / planned)": "blue — planned or not started",
    "жёлтый — в работе (in progress)": "yellow — in progress",
    "зелёный — сделано (done / completed)": "green — done",
    "красный — риск (at risk / potential risk); серый — неизвестный статус": "red — at risk; grey — unknown status",
    "Правка": "Editing",
    "проекты/фичи/даты/статусы — projects/<slug>/roadmap.json "
    '({"projects": [{"name", "start", "end", "status", "features": [...]}]}), затем pfs roadmap; '
    "пересобирается поверх — ручные правки xlsx не сохраняйте":
        "projects, features, dates and statuses live in projects/<slug>/roadmap.json; run pfs roadmap after "
        "editing. The file is rebuilt from scratch, so manual edits in the xlsx are lost",
}

PATTERNS = [
    (re.compile(r"^((?:M\d+(?:, )?)+): в документах их нет, кривая достроена между известными точками$"),
     r"\1: not in the documents, the curve is estimated between the known points"),
    (re.compile(r"^Тариф (.+) — цена, ₽/мес$"), r"Plan \1 — price, ₽/month"),
    (re.compile(r"^доля тарифа (.+)$"), r"share of plan \1"),
    (re.compile(r"^Шаг (\d+)$"), r"Step \1"),
    (re.compile(r"^Размер когорты (\d+) \(вход в (M\d+)\)$"), r"Size of cohort \1 (enters in \2)"),
    (re.compile(r"^Когорта (\d+)$"), r"Cohort \1"),
    (re.compile(r"^Вариант (\d+)$"), r"Option \1"),
    (re.compile(r"^Критерий (\d+)$"), r"Criterion \1"),
    (re.compile(r"^отсеян фильтром: (.+)$"), r"removed by the filter: \1"),
    (re.compile(r"^шаг колонок: (\w+); меняется флагом (pfs roadmap --granularity .+)$"),
     r"column step: \1; change it with \2"),
    (re.compile(r"^Удержание (M\d+)$"), r"Retention \1"),
]

SIGNS = "$€£₽"


def currency(pdir: Path, cfg: dict, lang: str) -> str:
    """Знак валюты книги: явный в calcs.json → из экономики 04 → по языку проекта."""
    if isinstance(cfg.get("currency"), str) and cfg["currency"].strip():
        return cfg["currency"].strip()
    doc = pdir / "outputs" / "04_product_strategy.md"
    text = re.sub(r"<!--.*?-->", "", doc.read_text(encoding="utf-8"), flags=re.S) if doc.is_file() else ""
    m = re.search(r"^#{1,6}\s+.*(?:econom|эконом).*$", text, re.IGNORECASE | re.MULTILINE)
    found = re.search(f"[{re.escape(SIGNS)}]", text[m.start():] if m else text)
    return found.group(0) if found else ("$" if lang == "en" else "₽")


def _text(s: str) -> str:
    if s in CELLS:
        return CELLS[s]
    for rx, repl in PATTERNS:
        if rx.match(s):
            return rx.sub(repl, s)
    return s


def _formula(f: str) -> str:
    for ru, en in SHEETS.items():
        f = f.replace(f"'{ru}'!", f"'{en}'!")
    return f.replace('"нет данных"', '"no data"')


def localize(wb: Workbook, lang: str, sign: str = "₽") -> Workbook:
    """Перевести подписи книги (lang=en) и подставить валюту; данные не меняются."""
    if lang != "en" and sign == "₽":
        return wb

    def text(s: str) -> str:
        known = s in CELLS or any(rx.match(s) for rx, _ in PATTERNS)
        out = _text(s) if lang == "en" else s
        return out.replace("₽", sign) if known else out

    for sh in wb.sheets:
        if lang == "en":
            sh.name = SHEETS.get(sh.name, sh.name)
        for row in sh.rows:
            for i, cell in enumerate(row):
                if isinstance(cell, str):
                    row[i] = text(cell)
                elif isinstance(cell, dict):
                    new = dict(cell)
                    if isinstance(new.get("v"), str):
                        new["v"] = text(new["v"])
                    if lang == "en" and isinstance(new.get("f"), str):
                        new["f"] = _formula(new["f"])
                        if isinstance(new.get("cached"), str):
                            new["cached"] = text(new["cached"])
                    row[i] = new
    return wb
