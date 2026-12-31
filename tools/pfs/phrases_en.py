"""Английские версии коротких служебных строк CLI: ошибки, таблицы анализа, журнал, doctor.

Сообщения пишутся по-русски там, где возникают; в английском проекте строка проходит через tr().
Строка без перевода остаётся как есть: точный текст ошибки важнее полного перевода.
"""
from __future__ import annotations

import re

_P = [  # порядок важен: длинные фразы — раньше коротких
    # --- таблицы анализа данных
    (r"^Файл: (.+?) \| строк: (\d+) \| столбцов: (\d+)", r"File: \1 | rows: \2 | columns: \3"),
    (r"\| Столбец \| Тип \| Пропуски \| Уникальных \| Диапазон / топ \|", "| Column | Type | Missing | Unique | Range / top |"),
    (r"\(медиана ([^,]+), среднее ([^)]+)\)", r"(median \1, mean \2)"),
    (r"\((\d+) мес\.\)", r"(\1 months)"),
    (r"^Предупреждения:", "Warnings:"),
    (r"Полных дублей строк: ", "Fully duplicated rows: "),
    (r"«(.+?)»: в названии процент, но значения > 100 — проверьте единицы", r'"\1": the name says percent but values exceed 100, check the units'),
    (r"«(.+?)»: смешаны значения со знаком % и без — разные единицы\?", r'"\1": values with and without % are mixed, different units?'),
    (r"«(.+?)»: пропущенные месяцы ", r'"\1": missing months '),
    (r"«(.+?)»: пропусков ", r'"\1": missing '),
    (r"Месячные когорты по первому событию; активность = хотя бы одно событие в месяце; столбцы ",
     "Monthly cohorts by first event; active = at least one event in the month; columns "),
    (r"Пользователей: (\d+); пропущено строк без даты/ID: (\d+)", r"Users: \1; rows skipped (no date or ID): \2"),
    (r"\| Когорта \| Размер \|", "| Cohort | Size |"),
    (r"^Воронка \(режим: (.+?), пользователей в файле: (.+?)\)", r"Funnel (mode: \1, users in the file: \2)"),
    (r"\| Шаг \| Пользователей \| Конверсия \|", "| Step | Users | Conversion |"),
    (r"Дубликаты user\+event: (\d+) лишних строк — пользователь на шаге учтён один раз",
     r"Duplicate user+event rows: \1; each user is counted once per step"),
    (r"Нарушений порядка шагов по дате: (\d+) \(.*?\)", r"Steps out of date order: \1"),
    (r"Шаг «(.+?)»: нет данных \(0 пользователей\)", r'Step "\1": no data (0 users)'),
    (r"Шаг «(.+?)»: пользователей (\d+) больше, чем на предыдущем шаге \((\d+)\) — воронка не возрастает",
     r'Step "\1": \2 users, more than on the previous step (\3); a funnel cannot grow'),
    (r"^Столбец: ", "Column: "),
    (r"\| Выборка \| n \| среднее \| медиана \|", "| Sample | n | mean | median |"),
    (r"^\| все \|", "| all |"),
    (r"«(.+?)»: пропущено или нечисловое: (\d+) из (\d+) — исключены из расчёта",
     r'"\1": \2 of \3 values are missing or not numeric and were excluded'),
    (r"Группа «(.+?)» \((\d+) строк\): нет числовых значений в «(.+?)» — пропущена",
     r'Group "\1" (\2 rows): no numeric values in "\3", skipped'),
    (r"^Сохранено: ", "Saved: "), (r"^Файл: ", "File: "), (r"^Гайд: ", "Guide: "),
    (r"\[синтетика\] зарегистрирован — только гипотезы \(facts на синтетике инструмент не примет\)",
     "[synthetic] registered: hypotheses only, facts on synthetic material are rejected"),
    (r"зарегистрирован: raw-файл и описание добавлены", "registered: raw file and description added"),
    (r"^Тариф подписки: (.+?)/мес", r"Subscription plan: \1/month"), (r"^Окно учёта: ", "Accounting window: "),
    (r"^Транскрипт: ", "Transcript: "), (r"^Сессия учтена", "Session recorded"), (r"эквивалент по API-ценам", "API-price equivalent"),
    (r"^Активный профиль: (.+?)\. Синхронизация субагентов: ", r"Active profile: \1. Subagents synced: "), (r"без изменений", "no changes"),
    (r"^Модели субагентов уже соответствуют", "Subagent models already match"),
    # --- ошибки данных
    (r"Файл не найден: (\S+) — укажите CSV/XLSX с данными.*", r"File not found: \1. Pass a CSV/XLSX file with data."),
    (r"Файл не найден: ", "File not found: "),
    (r"В таблице нет строк", "The table has no rows"), (r"Пустой лист", "The sheet is empty"),
    (r"Нужны столбцы (\S+) и (\S+)\. Есть: ", r"Columns \1 and \2 are required. Available: "),
    (r"В столбце (\S+) не найдено дат \(пропущено строк: (\d+)\).*", r"No dates found in column \1 (rows skipped: \2)."),
    (r"Не заданы шаги воронки", "Funnel steps are not set"),
    (r"Нет столбца пользователя (\S+)\. Есть: ", r"No user column \1. Available: "),
    (r"Нет столбца даты (\S+)\. Есть: ", r"No date column \1. Available: "),
    (r"Нет столбца группы (\S+)\. Есть: ", r"No group column \1. Available: "),
    (r"Нет столбца (\S+)\. Есть: ", r"No column \1. Available: "),
    (r"Нет ни столбца event/stage, ни колонок шагов\. Отсутствуют: (.+?)\. Есть: ",
     r"No event/stage column and no step columns. Missing: \1. Available: "),
    (r"В столбце «(.+?)» нет числовых значений", r'Column "\1" has no numeric values'),
    (r"cohort: укажите --user.*", "cohort: pass --user <user column> and --date <date column>, for example: pfs data cohort df.csv --user user_id --date dt"),
    (r"funnel: укажите шаги --steps шаг1,шаг2,шаг3", "funnel: pass the steps with --steps step1,step2,step3"),
    (r"stats: укажите столбец --col имя_столбца", "stats: pass the column with --col name"),
    # --- реестр
    (r"\. Гипотеза должна существовать в реестре: посмотрите pfs claim list и передайте --hypothesis C###, "
     r"либо сначала добавьте: pfs claim add \"текст\" --kind hypothesis",
     '. The hypothesis must be in the registry: see pfs claim list and pass --hypothesis C###, or add it first: pfs claim add "text" --kind hypothesis'),
    (r"Утверждение (\S+) не найдено", r"Claim \1 not found"),
    (r"Источник (\S+) не зарегистрирован", r"Source \1 is not registered"), (r"Источник (\S+) не найден", r"Source \1 not found"),
    (r"(\S+) отозвано/замещено — на него нельзя опираться", r"\1 is retracted or superseded and cannot be used as a ground"),
    (r"(\S+) отозвано/замещено — выберите активную гипотезу \(pfs claim list\)", r"\1 is retracted or superseded; pick an active hypothesis (pfs claim list)"),
    (r"Факт без источника недопустим\. Укажите --source S### или запишите как hypothesis/assumption",
     "A fact needs a source. Pass --source S### or record it as a hypothesis or an assumption"),
    (r"Синтетические материалы и выводы агента не могут подтверждать факт — только гипотезу",
     "Synthetic material and the agent's own conclusions cannot support a fact, only a hypothesis"),
    (r"Вывод \(inference\) должен ссылаться на утверждения: --from C001,C002", "An inference must cite claims: --from C001,C002"),
    (r"(\S+) уже не активно \((.+?)\)", r"\1 is no longer active (\2)"),
    (r"(\S+) не активно — решение нельзя основывать на отозванном утверждении", r"\1 is not active; a decision cannot rest on a retracted claim"),
    (r"(\S+): такой цитаты нет в тексте источников ", r"\1: this quote is not in the text of the sources "),
    (r"Нечего дописать: укажите --note и/или --quote", "Nothing to add: pass --note and/or --quote"),
    (r"Основание (\S+) отозвано — решение (\S+) нужно пересмотреть по существу", r"Ground \1 is retracted; decision \2 needs a review on its merits"),
    (r"Решение (\S+) не найдено / decision \S+ not found", r"Decision \1 not found"), (r"Решение (\S+) не найдено", r"Decision \1 not found"),
    (r"^Не найдено ", "Not found: "),
    (r"gap close: укажите номер пробела и --claim C### \(список: pfs gap list\)", "gap close: pass the gap number and --claim C### (see: pfs gap list)"),
    # --- источники и сеть
    (r"Скрытые файлы и \.env не добавляются как источники: ", "Hidden files and .env cannot be added as sources: "),
    (r"Файлы ключей/сертификатов не добавляются как источники: ", "Key and certificate files cannot be added as sources: "),
    (r"Путь (\S+) в служебной папке \((.+?)\) — добавление запрещено", r"\1 is inside a system folder (\2) and cannot be added"),
    (r"Поддерживаются только http\(s\)-ссылки", "Only http(s) links are supported"),
    (r"Адрес (\S+) не публичный — загрузка запрещена", r"\1 is not a public address; the download is blocked"),
    (r"(\S+) указывает на непубличный адрес (\S+) — загрузка запрещена", r"\1 resolves to the non-public address \2; the download is blocked"),
    (r"Не удалось разрешить имя ", "Could not resolve "), (r"Не удалось загрузить ", "Could not download "),
    (r"Источник не разрешён: (.+?)\. Измените allowed_sources в project\.json или используйте --force с обоснованием в --note",
     r"The source is not allowed: \1. Change allowed_sources in project.json or use --force with a reason in --note"),
    (r"Из (\S+) извлечено (\d+) знаков — страница, вероятно, отрисовывается JavaScript или это скан\. Сохраните текст вручную и добавьте: "
     r"pfs source add --text-file <файл> --url <ссылка>",
     r"Only \2 characters were extracted from \1; the page is probably rendered by JavaScript or scanned. Save the text by hand and add it: pfs source add --text-file <file> --url <link>"),
    (r"Укажите файл, ссылку или --text-file", "Pass a file, a link or --text-file"),
    # --- роудмап
    (r"нет входных данных роудмапа: нет (\S+) и нет roadmap\.json — создайте roadmap\.json \(pfs roadmap --spec\) или заполните outcome-роадмап в 04",
     r"no roadmap input: neither \1 nor roadmap.json exists. Create roadmap.json (pfs roadmap --spec) or fill in the outcome roadmap in 04"),
    (r"(?s)в 04_product_strategy\.md нет этапов outcome-роадмапа\. Два формата:.*",
     "04_product_strategy.md has no outcome roadmap stages. Two formats work:\n"
     "1) a list: \"- **Stage 1 (Q1 2027):** tactics… **Result by Q1:** …\"\n2) a table: | Initiative | Outcome | When |\n"
     "Or a spec file: pfs roadmap --spec roadmap.json (a template is created if the file is missing)"),
    # --- проект
    (r"Нет активного проекта\. Создайте: pfs new \"<название>\" или выберите: pfs use <slug>",
     'No active project. Create one: pfs new --lang en "<title>" "<request>", or pick one: pfs use <slug>'),
    (r"Проект '(.+?)' не найден в ", r"Project '\1' not found in "),
    # --- журнал (status)
    (r"Создан проект «(.+?)»", r'Project "\1" created'), (r"Собраны? (outputs/\S+)", r"Built \1"),
    (r" и пакет данных six_pager_pack.*", " and the six_pager_pack data"),
    (r"Excel-приложение: ", "Excel workbook: "), (r"Оценка по критериям: ", "Audit: "),
    (r"Роудмап: (\S+) \(проектов: (\d+), фич: (\d+); источник: (.+?)\)", r"Roadmap: \1 (projects: \2, features: \3; source: \4)"),
    (r"Окно учёта стоимости: ", "Cost window: "), (r"Тариф подписки: (.+?)/мес", r"Subscription plan: \1/month"),
    (r", человек (\d+) мин", r", human \1 min"),
    (r"add-batch: создано (\d+), дубликаты пропущены ", r"add-batch: created \1, duplicates skipped "),
    (r" — файлов (\d+), вхождений (\d+)", r": files \1, occurrences \2"),
    (r"\b(C\d+) отозвано: ", r"\1 retracted: "), (r"\b(C\d+) замещено (C\d+): ", r"\1 superseded by \2: "),
    (r"\b(C\d+): дописано ", r"\1: added "), (r"\b(C\d+): основания перенаправлены ", r"\1: basis redirected "),
    (r"\b(C\d+): источник перенаправлен (.+?) → (.+?); цитата перепроверена", r"\1: source changed \2 → \3; quote re-checked"),
    (r"\b(D\d+) принято: (.+) \(отв\. (.+?)\)", r"\1 recorded: \2 (owner \3)"), (r"\b(D\d+): основания обновлены ", r"\1: basis updated "),
    (r"Каркас calcs\.json: (\S+) чисел найдено в ", r"calcs.json scaffold: \1 numbers found in "),
    (r"Скоринг вариантов: ", "Option scoring: "), (r"Пробел №(\d+) «(.+?)» закрыт \((.+?)\) в ", r'Gap #\1 "\2" closed (\3) in '),
    (r"Собран финальный пакет: ", "Final package built: "), (r" \(меморандум \(narrative memo\), ГОСТ 7\.32\)", " (narrative memo)"),
    (r" и пакет данных", " and the data pack"),
    (r"\b(S\d+) добавлен: медиа ", r"\1 added: media "), (r"\b(S\d+) добавлен: ", r"\1 added: "),
    (r"; битая ссылка — тело 404/403", "; broken link (404/403 page)"), (r"\b(S\d+) обновлён \(изменился sha256", r"\1 updated (sha256 changed"),
    (r"\b(S\d+) обновлён из файла", r"\1 updated from file"), (r"\b(S\d+) обновлены поля: ", r"\1 fields updated: "),
    (r"Сценарий исправлен вручную: ", "Scenario set by hand: "), (r"Сценарий: (.+?); доп\.: ", r"Scenario: \1; also: "),
    (r"Пауза \(PFS_AUTOPILOT\): ", "Pause (PFS_AUTOPILOT): "), (r"Вопрос руководителю: ", "Question to the lead: "),
    (r"Бриф заполнен по ответу руководителя: поле «(.+?)»", r'Brief filled from the answer: field "\1"'),
    (r"Ответ принят автоматически \(QA autopilot\): ", "Answer accepted automatically (QA autopilot): "), (r"Ответ руководителя: ", "Answer from the lead: "),
    (r"Вердикт review зафиксирован: снимок реестра в ", "Review verdict locked: registry snapshot in "), (r"Эскалация ", "Escalation "),
    (r"Создан каркас гайда интервью: (.+?) \(персона: ", r"Interview guide drafted: \1 (persona: "),
    (r"\b(S\d+): синтетическое интервью, персона: ", r"\1: synthetic interview, persona: "),
    (r"Создан каркас UX-анализа: (.+?) \(источник ", r"UX analysis drafted: \1 (source "),
    (r"\b(C\d+) \[факт\]", r"\1 [fact]"), (r"\b(C\d+) \[гипотеза\]", r"\1 [hypothesis]"), (r"\b(C\d+) \[прогноз\]", r"\1 [forecast]"), (r"\b(C\d+) \[допущение\]", r"\1 [assumption]"),
    (r"\b(C\d+) \[вывод\]", r"\1 [inference]"),
    (r"^Контекст AI-ревьюера \(", "AI reviewer context ("), (r"^Дизайн A/B-теста \(", "A/B test design ("), (r"^Чек-лист запуска \(", "Launch checklist ("),
    (r"Анализ сохранён: ", "Analysis saved: "),
    # --- doctor
    (r"^Установка: (.+?); версия: ", r"Install: \1; version: "), (r"нет \(пакет не установлен\)", "none (package not installed)"),
    (r"pfs: нет в PATH", "pfs: not in PATH"), (r"PATH: ok \(каталог с pfs есть в PATH\)", "PATH: ok (the pfs folder is in PATH)"),
    (r"PATH: pfs не найден — проверьте, что bin-каталог окружения есть в PATH", "PATH: pfs not found; check that the environment's bin folder is in PATH"),
    (r"PATH: pfs есть в (.+?), но каталог не в PATH — добавьте его в PATH", r"PATH: pfs is in \1, but the folder is not in PATH; add it"),
    (r"⚠ Активный проект '(.+?)' не найден в (.+?) — указатель projects/\.active битый", r"⚠ Active project '\1' not found in \2: projects/.active is stale"),
    (r"исправлено: указатель сброшен — .*", "fixed: pointer cleared; create a project (pfs new) or pick one (pfs use <slug>)"),
    (r"исправление: pfs doctor --fix", "fix: pfs doctor --fix"),
    (r"⚠ Реестр источников \[(.+?)\]:", r"⚠ Source registry [\1]:"),
    (r"Реестры источников: проблем (\d+) — .*", r"Source registries: \1 problems; re-add records without a file (pfs source add), sort out orphan files and duplicate IDs/URLs by hand (see above)"),
]
_RX = [(re.compile(p, re.M), r) for p, r in _P]
_CYR = re.compile(r"[А-Яа-яЁё]")


def tr(text: str, lang: str = "en") -> str:
    if lang != "en" or not _CYR.search(text):
        return text
    for rx, rep in _RX:
        text = rx.sub(rep, text)
    return text
