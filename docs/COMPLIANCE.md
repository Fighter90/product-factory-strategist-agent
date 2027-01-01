# Матрица соответствия заданию «Стратег Фабрики продуктов»

> **Актуальные демо-прогоны (версия 1.5.1, 7 декабря 2026; доработаны 31 декабря):** `projects/удержание-подписки-домашних-тренировок` (RU) и `projects/trial-to-paid-decline-in-invoicing-saas` (EN) — разбор на [strategyproduct.ru/demo.html](https://strategyproduct.ru/demo.html), six-pager и отчёты — в [материалах](https://strategyproduct.ru/materials.html). Ниже «Связь для близких» описан как ответ на бриф заказчика, прогнанный версией 1.2.

> Дата проверки: 06.11.2026. **Правило:** каждая строка — проверяемое доказательство (файл или команда),
> а не декларация. Счётчики репозитория сверены командами из раздела «Как проверить».

## Точные счётчики репозитория (сверено 06.11.2026)

| Счётчик | Значение | Проверка |
|---|---|---|
| Тесты | 1069 (`OK`) | `python3 -m unittest discover -s tests` |
| Карты знаний | 119 RU (`knowledge/methods/`) + 119 EN-зеркал — полная двуязычная база (`knowledge/methods_en/`) + `knowledge/INDEX_EN.md` | `ls knowledge/methods \| wc -l` → 119; `ls knowledge/methods_en \| wc -l` → 119 |
| Навыки | 98 | `ls .claude/skills \| wc -l` → 98 |
| Субагенты | 10 | `ls .claude/agents \| wc -l` → 10 (PRO-46: +six-pager-writer) |
| Хуки | 6 (`session_start`, `pre_web`, `pre_guard`, `post_tool`, `stop`, `_common`) | `ls .claude/hooks \| wc -l` → 6 |
| MCP-инструменты | 18 | `tools/pfs/mcp_server.py` |
| Внешние зависимости | 0 (Python stdlib) | `pyproject.toml`, `pip` не нужен |

---

## 1. Обязательный минимум задания

| Требование | Статус | Доказательство (файл/команда) |
|---|---|---|
| Поставить задачу, ≤3 вопроса | ✓ | `.claude/skills/intake/`, `pfs ask`/`pfs answer`; демо: `projects/связь-для-близких-и-собственных-устройств/outputs/00_brief.md` |
| Собрать материалы, источник у каждого сведения | ✓ | `tools/pfs/sources.py` + `tools/pfs/extract.py`: URL/PDF/DOCX/XLSX/CSV/медиа, дедуп по URL/SHA-256, SSRF-защита; демо: 10 источников S001–S011 (`pfs source list`) |
| Провести исследование (план от вопросов, меняющих решение) | ✓ | `projects/связь-для-близких-и-собственных-устройств/outputs/01_research_plan.md`; реестр `projects/связь-для-близких-и-собственных-устройств/claims.jsonl` — 26 активных утверждений (10 факт · 8 допущение · 4 гипотеза · 4 вывода) с типами и силой A–D (`tools/pfs/claims.py`) |
| ≥3 содержательно разных варианта, вкл. «оставить как есть» и «закрыть» | ✓ | `projects/связь-для-близких-и-собственных-устройств/outputs/03_options.md` — варианты A–E; `config/quality_gate.json` → `min_options: 3`, `status_quo_keywords`, `exit_keywords` |
| Возражения по каждому варианту | ✓ | субагент `.claude/agents/red-team.md`; демо: 20 ударов (15 возражений + 5 скрытых допущений), встроены порогами в `06_validation_plan.md` |
| Факты ≠ гипотезы (и ≠ синтетика) | ✓ | `tools/pfs/claims.py` — факт без источника не записывается, синтетика фактами не считается; тест: `python3 -m unittest tests.test_pfs` |
| Продуктовая стратегия | ✓ | `projects/связь-для-близких-и-собственных-устройств/outputs/04_product_strategy.md`; обязательные разделы в `config/quality_gate.json` |
| Коммуникационная стратегия | ✓ | `projects/связь-для-близких-и-собственных-устройств/outputs/05_comms_strategy.md`; таблица «обещание → подтверждение» (`promise_table_section` в quality_gate.json) |
| План проверки | ✓ | `projects/связь-для-близких-и-собственных-устройств/outputs/06_validation_plan.md` — 5 обязательных разделов, проверяются `pfs check` |
| Workflow с паузами человека | ✓ | 12 шагов в `tools/pfs/core.py` + `AGENTS.md` (таблица шагов с воротами); паузы на шагах 0/6/10 |
| Порядок в знаниях (инструкции ≠ знания ≠ материалы ≠ состояние) | ✓ | `AGENTS.md`, `knowledge/`, `projects/<slug>/`, `state.json` — раздельно; `docs/ARCHITECTURE.md` §3 |
| Продолжение после перерыва | ✓ | `.claude/hooks/session_start.py` подаёт `pfs status` при новом чате; состояние в `projects/связь-для-близких-и-собственных-устройств/state.json` |
| Прозрачность | ✓ | `projects/связь-для-близких-и-собственных-устройств/log.jsonl` (что сделано), `claims.jsonl` (на чём основано), `decisions.jsonl`, `pfs impact C###`, `pfs cost` |

## 2. Дополнительный уровень

| Возможность | Реализация | Доказательство |
|---|---|---|
| Интервью и модельные респонденты | `tools/pfs/participate.py` (`guide`, `save`), skill `interviews`, субагент `synthetic-respondent`; `--origin synthetic` → только hypothesis | демо: 2 ИИ-персоны — `projects/связь-для-близких-и-собственных-устройств/interviews/synthetic/` (Sarah, Markus) → S009–S010 |
| Медиа-источники (изображения/аудио/видео) | `pfs media add` — описание «только видимое/слышимое» становится источником | `tools/pfs/participate.py` (`media`); тест: `python3 -m unittest tests.test_participate` |
| UX-анализ | skill `ux-review`, `pfs ux scaffold` — каркас 10 эвристик | демо: скриншоты RU/EN — `projects/связь-для-близких-и-собственных-устройств/outputs/img/` |
| Анализ данных | `pfs data profile/cohort/funnel/stats`, `--save` для воспроизводимости | демо: `projects/связь-для-близких-и-собственных-устройств/analysis/gen_synthetic.py` → `synthetic_funnel.csv` (источник S008) |
| Поддержка решений | `pfs decision add/due/done/status/rebase`: основания C###, ответственный, метрика «X→Y @дата», обязательства | демо: D001 — `projects/связь-для-близких-и-собственных-устройств/decisions.jsonl` (1 запись), `pfs decision due` |
| Пересмотр при новых данных | `pfs claim supersede/retract/rebase` + `pfs impact` (источник → утверждение → вывод → строка → решение); `check` ловит ссылки на отозванное | `python3 -m tools.pfs --project демо impact C016` |
| Маршрутизация сценариев и моделей | `pfs route` (сценарий → карты → план моделей), `config/models.json` (fast/balanced/deep, эскалация, `--economy`) | `python3 -m tools.pfs route "запрос"` |
| Навыки / хуки / субагенты | `.claude/skills/` (98), `.claude/hooks/` (5), `.claude/agents/` (10) | `ls`-команды из шапки файла |
| MCP + CLI | CLI `python3 -m tools.pfs` (25+ подкоманд); MCP `tools/pfs/mcp_server.py` — 18 инструментов (stdio JSON-RPC) | `python3 -m tools.pfs --help`; `.mcp.json` → pfs-strategist |
| База знаний с поиском | 119 карт RU + 119 EN-зеркал — полная двуязычная база + `INDEX_EN.md`; BM25 с русским стеммингом (`pfs kb search`), связи `related` проверяет `pfs kb index` | `python3 -m tools.pfs doctor` — число карт |
| Excel-приложения на формулах | `pfs calc all` → 4 книги (лист «Ввод» + формулы, пересчёт при открытии) | `projects/связь-для-близких-и-собственных-устройств/outputs/attachments/` — 4 файла xlsx |
| Six-pager для комитета | `pfs export --six-pager` (FAQ-1…6) | демо: SIX_PAGER (RU) и SIX_PAGER_EN, каждый в трёх форматах (MD/PDF/DOCX) |
| Отчёты и конвертация | `pfs export` (REPORT.md), `pfs export --deck`, `pfs docx` (Markdown → Word, без зависимостей) | `projects/связь-для-близких-и-собственных-устройств/outputs/REPORT.md`, `docs/docx/` |
| Устойчивость к сбоям | атомарная запись (`tools/pfs/core.py`), идемпотентные команды, `--text-file` для JS-сайтов | `python3 -m unittest discover -s tests` → OK |
| Переносимость | состояние — файлы (JSON/JSONL/MD); AGENTS.md + CLAUDE.md + `.cursor/rules/` + `.mcp.json` | `git ls-files .cursor .claude .mcp.json` |

## 3. Демо: «Связь для близких и собственных устройств»

Проект `projects/связь-для-близких-и-собственных-устройств` — полный 12-шаговый прогон по опубликованному
брифу заказчика (учебный рынок мобильного оператора): семейные группы с общим пакетом и владельцы
нескольких номеров. Единственный необходимый источник — сам бриф [S001]; ответы ИИ-респондентов
[S002–S003] и вайрфрейм [S004] — источники гипотез, не доказательства.

- **Задание:** «Кому помочь в первую очередь, что изменить и почему оператору стоит вложить деньги.
  План на год, ориентир на конец третьего года. Решения: конец Q1 — пилот? конец Q2 — расширять/менять/наблюдать?»;
  ось сравнения — вклад в валовую прибыль планового года (цель ≥285 млн ₽) и активные группы (8 000).
- **Картина ситуации:** отставание базового года (активных 4 000 при плане 5 000; прибыль 275 при плане 282
  [C001]); данные об остатках/платежах уже у оператора — разрыв «данные есть, предупреждений нет» [C005,C006].
- **Варианты A–E** (`03_options.md`), выбран **B — «Предупреждение до перебоя»** (напоминания организатору:
  остаток ~20% на 3 дня и предстоящий платёж; гранулярные согласия; напоминание плательщику — платёж
  подтверждает только он). Red team: 20 ударов — 15 возражений + 5 скрытых допущений, встроены порогами
  [C021–C026]: окно инкрементальности 90 дней, consent rate ≥70%, precision ≥80%.
- **Экономика** [C003]: 500 ₽ валовой прибыли за доп. оплаченный месяц; цель +6 млн = 12 000 мес;
  целевой сценар 5 500 номеров × 3 мес − 1,5 млн = **+6,75 млн → 285,8 млн** (`analysis/economics.py` —
  воспроизводимо); порог клиента **−3 п.п.** ограничений (12% → 9%) [C013].
- **План проверки** (`06_validation_plan.md`): pre-registration — первичная метрика «доп. оплаченные месяцы
  на группу» (ITT), A/B 600 групп по семьям, стоп-метрики до данных; **D001** — пилот 600 групп,
  пересмотр 2027-04-30, обязательства и триггеры в реестре.
- **Ответ на бриф** — `outputs/BRIEF_RESPONSE.md`: один документ из пяти частей (как требует бриф),
  расчёты рядом с решениями; независимый аудит и гейты — `07_quality_review.md`.
## 4. Как проверить

```bash
# 1. Тесты инструментов (1069, без установки пакетов)
python3 -m unittest discover -s tests

# 2. Quality gate актуального примера (98/100, ошибок 0)
python3 -m tools.pfs --project удержание-подписки-домашних-тренировок check --strict

# 3. Состояние демо (12-й шаг — monitoring) и счётчики
python3 -m tools.pfs --project демо status

# 4. Счётчики репозитория
ls .claude/skills | wc -l          # 98
ls .claude/agents | wc -l          # 8
ls .claude/hooks | wc -l           # 6
ls knowledge/methods | wc -l       # 89
ls knowledge/methods_en | wc -l    # 89

# 5. Сайт документации (RU/EN) — открыть локально
open site/index.html
```
