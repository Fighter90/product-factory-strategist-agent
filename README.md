# Стратег Фабрики продуктов

**[RU](README.md) · [EN](README_EN.md)**

![skills](https://img.shields.io/badge/skills-98-1B998B) ![subagents](https://img.shields.io/badge/subagents-10-6C5CE7) ![hooks](https://img.shields.io/badge/hooks-5-F4A259) ![knowledge cards](https://img.shields.io/badge/knowledge%20cards-119-2D6CDF) ![python](https://img.shields.io/badge/python-3.9%2B-14213D) ![dependencies](https://img.shields.io/badge/dependencies-0-2E9E5B)

> **Новичок?** Начните с полного руководства «Быстрый старт» (47 страниц со схемами):
> **[📘 Быстрый старт — русская версия (PDF)](docs/Strategist_Quickstart_RU.pdf)** ·
> **[📘 Quick Start — English version (PDF)](docs/Strategist_Quickstart_EN.pdf)**

ИИ-агент для руководителя цифрового продукта: от размытого запроса («почему падает удержание», «кому продавать
новый сервис», «что сказать аудитории») — к **проверяемой** картине ситуации, содержательно разным вариантам
и согласованным продуктовой и коммуникационной стратегиям. После решения агент хранит его основания, следит
за обязательствами и пересматривает выводы при новых данных.

Это папка-репозиторий: инструкции, наборы знаний по категориям (стратегия · экономика · продукт · UX ·
данные · платформы · Gen AI), 98 навыков, 10 субагентов, 5 хуков
и CLI/MCP-инструменты на чистом Python (ноль зависимостей). Работает в Claude Code, Cursor, Codex, OpenCode,
Windsurf, Copilot.

**Ссылки:** [Сайт документации RU/EN](https://strategyproduct.ru) · [Отчёты демо-прогонов](https://strategyproduct.ru/#reports) ·
[Руководство пользователя](docs/USER_GUIDE_RU.md) · [Руководство администратора](docs/ADMIN_GUIDE_RU.md) ·
[Презентация (PDF)](docs/presentation/Strategist_RU.pdf) · [HELP](docs/HELP.md) · [Реестр навыков](docs/SKILLS.md) ·
[CHANGELOG](CHANGELOG.md) · [Релизы](https://github.com/Fighter90/product-factory-strategist-agent/releases)

## Видео-обзор

[![Видео: реальный прогон агента в Claude Code](assets/video-ru-poster.jpg)](https://youtu.be/zHs_QFyU0k4)

Три минуты на YouTube: реальный прогон агента в Claude Code от запроса руководителя до six-pager Gate 1 —
[смотреть на русском](https://youtu.be/zHs_QFyU0k4) ·
[watch in English](https://youtu.be/hSKOalYlPNY). Пакет документов этого прогона —
в разделе [«Отчёты»](https://strategyproduct.ru/#reports) на сайте.

---


## Демо-прогоны (версия 1.5.1)

Два реальных прогона в Claude Code с нуля после `install.sh`, 7 декабря 2026 года, в режиме автопрогона
(`PFS_AUTOPILOT=1`: на паузах агент принимает свой рекомендованный вариант и пишет это в журнал). 31 декабря документы перепроверены и исправлены, числа ниже из новой версии. Полные проекты —
в `projects/`, пошаговый разбор — на [странице демо](https://strategyproduct.ru/demo.html), все файлы —
в [материалах](https://strategyproduct.ru/materials.html).

| Прогон | Язык | Итог | Six-pager Gate 1 | Ещё |
|---|---|---|---|---|
| **Удержание подписки домашних тренировок** — `projects/удержание-подписки-домашних-тренировок` | RU (+ EN six-pager) | 16 источников, 60 действующих утверждений, 6 вариантов, 7 возражений red team; предложение: сначала диагностика (B), затем «Первые 6 недель» (C), ждёт утверждения; автопроверка 98/100, ошибок 0; прогон ≈25 мин | [PDF RU](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER.pdf) · [PDF EN](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER_EN.pdf) · [DOCX](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER.docx) | [Отчёт](https://strategyproduct.ru/assets/docs/fitness/REPORT.docx) · [Excel](https://strategyproduct.ru/assets/docs/fitness/unit_economics.xlsx) · [Презентация](https://strategyproduct.ru/assets/docs/fitness/deck.html) |
| **Trial-to-paid decline in invoicing SaaS** — `projects/trial-to-paid-decline-in-invoicing-saas` | EN | 17 источников, 49 действующих утверждений, 6 вариантов, 10 возражений red team; предложение: триал под цикл счетов агентства за двухнедельной диагностикой (B), ждёт утверждения; автопроверка 98/100, ошибок 0; прогон ≈19 мин | [PDF](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.pdf) · [DOCX](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.docx) | [Report](https://strategyproduct.ru/assets/docs/invoicing/REPORT.docx) · [Excel](https://strategyproduct.ru/assets/docs/invoicing/unit_economics.xlsx) · [Deck](https://strategyproduct.ru/assets/docs/invoicing/deck.html) |
| Репетиторы онлайн — прогон из видео-обзора (1.5.0) | RU и EN | 11 источников, 54 утверждения, 6 вариантов (EN: 10 / 46 / 5) | [PDF RU](https://strategyproduct.ru/assets/docs/tutors/SIX_PAGER.pdf) · [PDF EN](https://strategyproduct.ru/assets/docs/tutors/SIX_PAGER_EN.pdf) | [Видео](https://youtu.be/zHs_QFyU0k4) |

```bash
pfs use удержание-подписки-домашних-тренировок   # открыть демо-прогон
pfs status && pfs check --strict                 # где он остановился и проверка качества
```

Остальные проекты в `projects/` — прогоны ранних версий (формы FAQ-1…6 и меморандума); они сохранены для истории.

---

## Быстрый старт (5 минут)

> Полное тестирование агента от и до — пошаговая инструкция: [QUICKSTART_RU.md](docs/QUICKSTART_RU.md)
>
> Иллюстрированное руководство со схемами архитектуры, установкой и запуском в OpenCode / Claude Code / Cursor:
> [Быстрый старт (PDF, RU)](docs/Strategist_Quickstart_RU.pdf) · [Quick Start (PDF, EN)](docs/Strategist_Quickstart_EN.pdf)

## Установка

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
./scripts/install.sh          # подтягивает все три репозитория (материалы + сайт) и ставит pfs с автопроверкой
pfs --help
```

> **Установка подтягивает все три репозитория проекта** и проверяет результат:
>
> | Репозиторий | Доступ | Что подтягивается | Куда |
> |---|---|---|---|
> | [product-factory-strategist-agent](https://github.com/Fighter90/product-factory-strategist-agent) | public | этот код | текущий каталог |
> | [product-factory-strategist-base](https://github.com/Fighter90/product-factory-strategist-base) | public | карты знаний RU/EN, шаблоны, рубрики | `knowledge/` |
> | [product-factory-strategist-site](https://github.com/Fighter90/product-factory-strategist-site) | public | сайт strategyproduct.ru | `site/` |
>
> Детали, PEP 668, обновление, удаление, тестирование и troubleshooting — [docs/INSTALL.md](docs/INSTALL.md).

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
python3 -m tools.pfs doctor                    # установка и окружение: Python, pdftotext, база знаний
python3 -m unittest discover -s tests          # 1069 тестов
# в Claude Code (команда claude в папке) напишите задачу:
# «Платная защита от спама теряет подписчиков. Что делать и что говорить абонентам?»
```

Агент сам создаст проект, пройдёт блоки вопросов, построит исследование и покажет прогресс строкой
`Шаг N/12 · …`. «Стоп» — пауза, «уточни: …» — корректировка, «собери six-pager» — отчёт для комитета,
«сделай презентацию» — дека из six-pager. После перерыва откройте новый чат: состояние подаётся автоматически.

---

## Запуск агента в OpenCode или Claude Code

Агент — это папка. Откройте её в агентной среде, и среда сама подхватит инструкции, навыки, субагентов и MCP-сервер:
никаких дополнительных настроек для базовой работы не нужно (секреты — только в `.env`, шаблон `.env.example`).

| Среда | Как запустить | Что подхватывается из папки |
|---|---|---|
| **OpenCode** | перейти в папку репозитория и выполнить `opencode` | `AGENTS.md`, `.claude/skills`, `.opencode/agent` (10 субагентов), `opencode.json` (запрет прямой правки реестров, MCP-сервер `pfs-strategist`) |
| **Claude Code** | перейти в папку репозитория и выполнить `claude` | `CLAUDE.md`, `AGENTS.md`, `.claude/skills`, `.claude/agents`, `.claude/hooks`, `.mcp.json` |
| Cursor, Codex, Windsurf, Copilot | открыть папку как проект | `AGENTS.md`, `.cursor/rules`, инструкции Copilot |

```bash
cd product-factory-strategist-agent    # после ./scripts/install.sh
opencode                               # или: claude
```

1. **Установите** агента (раздел «Установка» выше) и выполните проверку окружения.
2. **Запустите** среду в корне репозитория командой `opencode` или `claude`.
3. **Сформулируйте задачу** обычным текстом — например: «Почему падает удержание в нашем сервисе? Данные приложу».
   Агент сам создаст проект, задаст не больше 3 вопросов (intake) и поведёт по 12 шагам.
   Нужна только облачная модель вашей среды, локальная не требуется; как выбрать — в [HELP, раздел 10](docs/HELP.md#10-работа-в-разных-средах).
4. **Проверьте подключения.** В OpenCode команда `/mcp` показывает статус MCP-серверов: `pfs-strategist` должен быть connected.
   В Claude Code хук SessionStart сам показывает состояние проекта в новом чате.
5. **Продолжайте после перерыва.** Откройте среду в той же папке и напишите «Продолжи проект …»: агент вызовет `pfs status`
   и вернётся к тому же шагу — состояние хранится в файлах проекта, а не в памяти чата.

Если у вашей среды нет хуков, реестры и состояние защищают сами команды `pfs`, поэтому работайте через них и не правьте
`claims.jsonl`, `sources.jsonl`, `decisions.jsonl` и `state.json` вручную. Подробно с картинками — в разделах 19–20 PDF-руководства
[«Быстрый старт»](docs/Strategist_Quickstart_RU.pdf).

---

## Как агент работает: 12 шагов

На каждом шаге агент **читает обязательные карты базы знаний** (печатаются в `pfs step`), проходит
**вопросный блок** (`pfs questions <шаг>` — 1–3 вопроса руководителю, пропуск — только через журнал)
и упирается в **ворота качества**. Фазы двойного ромба: Discover (1–4) → Define (5–7) → Develop (8–10) →
Deliver (11–12). Нумерация 1–12 совпадает в CLI, документации и на сайте.

```mermaid
flowchart TD
  Q["запрос руководителя"] --> R["route: сценарий · карты · модели"]
  R --> S1["1 intake: бриф"] --> S2["2 sources: источники"] --> S3["3 research: исследование"] --> S4["4 discovery: персоны/JTBD"] --> S5["5 situation: ситуация"] --> S6["6 options: варианты + red team"] --> S7{{"7 choice: выбор — ЧЕЛОВЕК"}} --> S8["8 strategy: стратегии"] --> S9["9 validation: проверка"] --> S10["10 review: ревью + six-pager"] --> S11{{"11 decision: решение — ЧЕЛОВЕК"}} --> FIN["finish: REPORT + six-pager RU/EN + Excel — конец прогона"]
  S12["12 monitoring: отдельный режим — по команде или `decision due`"]
  S11 -.-> S12
  S7 -.->|"pfs questions"| QB["вопросные блоки"]
  S10 --> DECK["six-pager + Excel"]
  S12 -->|"новые данные"| REF["impact → supersede → rebase"]
```

| # | Шаг | Что делает агент | Карты (обязательные) | Вопросный блок | Ворота |
|---|---|---|---|---|---|
| 1 | intake | ≤3 вопроса, бриф, допущения | M-brief-hypotheses, M-customers, M-jtbd | intake-* | **человек подтверждает** |
| 2 | sources | Сайты/PDF/DOCX/XLSX/CSV → S###, дедуп, защита | M-source-criticism, M-research-types | intake-constraints | домены разрешены |
| 3 | research | План от вопросов, меняющих решение; расчёты; интервью | M-research-types, M-quant-methods, M-ab-testing, M-sql-for-pm | discovery-jtbd | вопросы закрыты или пробел назван |
| 4 | discovery | Персоны, JTBD, альтернативы пользователя | M-jtbd, M-audience-research, M-customers | discovery-segment | сегмент+персоны зафиксированы |
| 5 | situation | Известно/не знаем/противоречия | M-source-criticism, M-external-environment, M-competitors | situation-gaps | `pfs check` |
| 6 | options | ≥3 варианта + red team + фальсификаторы | M-goals-drivers-bets, M-risks, M-double-diamond, M-lean-canvas | options-criteria | check + red team |
| 7 | choice | Сравнение и рекомендация | M-decision-daci | choice-reversibility | **человек выбирает** |
| 8 | strategy | Продуктовая + коммуникационная | M-usp, M-product-communication, M-monetization, M-unit-economics | strategy-promise | обещания ↔ продукт |
| 9 | validation | Метрика, база, срок, контрметрики | M-ab-testing, M-success-metrics | validation-metric | 5 разделов |
| 10 | review | check + рубрика + six-pager с Excel | M-six-pager, M-source-criticism | — | рубрика ≥ порога |
| 11 | decision | Основания, ответственные, обязательства | M-decision-daci, M-model-validation | decision-commitments | **человек утверждает** |
| 12 | monitoring | Отдельный режим: сроки, новые данные, пересмотр — по команде или `decision due` | M-loyalty-metrics | — | `pfs decision due` пуст |

Точки остановки — только intake, choice, decision и `pfs finish`: между ними агент идёт без пауз.
После decision агент собирает финальный пакет `pfs finish` (REPORT, six-pager RU и EN, Excel, DOCX, дека)
и отправляет одно финальное сообщение со ссылками — «продолжи» больше не нужен. Monitoring по определению
не заканчивается и запускается только командой (`pfs next`, «проверь обязательства») или по триггеру
`pfs decision due`; обязательства решения (WBS, черновики) без явного запроса не выполняются.
Для QA и CI есть режим автопрогона `PFS_AUTOPILOT=1`: паузы принимают рекомендованный вариант,
каждая пауза и ответ логируются.

---

## Архитектура

```mermaid
flowchart TB
  U["Руководитель продукта"] -->|"запрос · ответы на блоки вопросов"| ENV
  subgraph ENV["LLM-среда (Claude Code / Cursor / OpenCode / Codex…)"]
    AG["AGENTS.md — процесс 12 шагов, правила"] --> SK["skills: 98<br/>(базовые 13 + product-skills 27 + личная 54 + интеграции 4: ph-trends · sdd · deck · premortem)"]
    AG --> SUB["subagents: 10<br/>researcher · red-team · evidence-auditor · synthetic-respondent · data-analyst · ux-analyst · comms-strategist · router · editor · six-pager-writer"]
    AG --> HK["hooks: 5<br/>SessionStart · PreWeb-домены · PreGuard-реестры · PostTool-журнал · Stop-стоимость (+ общий модуль)"]
  end
  ENV -->|"CLI: pfs … · MCP: pfs-strategist"| TOOLS
  subgraph TOOLS["tools/pfs — детерминированные гарантии (stdlib only)"]
    P["projects/&lt;slug&gt;<br/>state · outputs · calcs.json"] --> S["sources S###<br/>дедуп · SSRF · инъекции"]
    S --> CL["claims C###<br/>fact/hypothesis/forecast/assumption/inference · сила A–D"]
    CL --> CH["check --strict<br/>quality gate по рубрике"]
    CAL["calc → 4 книги Excel<br/>лист «Ввод» + формулы"] --> EX["export<br/>REPORT.md · SIX_PAGER.md (меморандум, ГОСТ)"]
    CH --> EX
    DEC["decisions D###<br/>основания · обязательства"] --> MON["decision due<br/>что решать сейчас"]
  end
  KB["knowledge/ — 119 карт по категориям (RU) + 119 EN-зеркал — полная двуязычная база (methods_en/) + INDEX_EN.md<br/>+ фреймворки: Double Diamond · Lean Canvas · RICE/ICE/WSJF · AARRR/HEART/Кано"]
  ENV -->|kb search / route| KB
  FEY["Feynman (feynman.is)<br/>deepresearch · lit · compare"] -->|"provenance → первоисточники → S###"| S
  SUB -->|"отчёты"| ENV
  EX --> ATT["outputs/attachments/*.xlsx<br/>пересчитываются при открытии"]
```

Четыре слоя, которые нельзя перепутать: **инструкции** (AGENTS.md, skills) ≠ **знания** (knowledge/) ≠
**материалы проекта** (projects/`<slug>`) ≠ **состояние** (state.json, *.jsonl). Прежний ответ агента не
становится фактом: он хранится как `inference` с основаниями; при отзыве основания `pfs check` помечает
все места, где на него ссылаются.

---

## Навыки: структура и как их вызывать

```mermaid
flowchart TB
  SK["98 навыков"] --> B["Базовые 13: по шагам процесса<br/>intake · research · situation · options · strategy · validation · decision-support · data-analysis · interviews · ux-review · six-pager · deep-research · strategist"]
  SK --> P["Product-skills 27: процедуры методов<br/>market-sizing · unit-economics · traction-modeling · solution-design · problem-design · …"]
  SK --> L["Личная библиотека 54<br/>дизайн · маркетинг · наука · документы/медиа · мета"]
  SK --> INT["Интеграции 4<br/>ph-trends · premortem · sdd · deck"]
  B & P & L & INT --> INV["Вызов: авто по триггерам · явно «используй skill X» · по шагам процесса"]
```

**Структура (98):** четыре группы.
- **Базовые 13** — шаги процесса: intake, research, situation, options, strategy, validation-plan,
  decision-support, data-analysis, interviews, ux-review, six-pager, deep-research, strategist.
- **Product-skills 27** — процедуры методов: market-sizing, unit-economics, traction-modeling,
  solution-design, mvp-pilot-launch, problem-design…
- **Личная библиотека 54** — дизайн: refero-design, design-ui, claudable-landing, frontend-design,
  make-interfaces-feel-better, emil-design-eng, web-design-guidelines; маркетинг: ad-creative, ads,
  ai-seo, analytics, churn-prevention, co-marketing, competitors, content-strategy, copywriting, cro,
  customer-research, emails, launch, marketing-psychology, offers, onboarding, paywalls, pricing,
  programmatic-seo, prospecting, revops, sales-enablement, seo-audit, signup, site-architecture;
  наука и данные: company-research, research-lookup, defuddle, literature-review, hypothesis-generation,
  statistical-analysis, exploratory-data-analysis, scientific-critical-thinking, peer-review,
  scientific-writing, transcribe, watch; документы/медиа: markitdown, brief-response, officecli,
  matplotlib, scientific-visualization, generate-image, infographics, video; мета: balanced, find-skills.
- **Интеграции 4** — ph-trends (тренды Product Hunt → применение к продукту), premortem, sdd, deck.

**Как вызывать — три способа:**
1. **Автоматически** — среда читает `description` навыка и подключает его по формулировке задачи
   («сделай premortem», «оцени лендинг по веб-гайдлайнам»).
2. **Явно** — «используй skill `<имя>`: `<задача>`».
3. **В процессе агента** — навык шага подключает нужные: `pfs step` печатает обязательные карты, а skills
   включаются на шагах (options → options + red-team; decision → decision-support +
   premortem). Примеры команд: `pfs questions options`, `pfs export --deck`.

**Правило согласования:** при конфликте методология в `knowledge/` (карты) приоритетнее процедуры навыка.
Полный реестр — `docs/SKILLS.md`.

---

## На каких данных агент основан

### 1. Реестр доказательств (сердце агента)
- **S### — источники**: сайты, PDF, DOCX, XLSX, CSV, изображения, интервью (`origin: own/interview/synthetic`),
  отчёты Feynman (`origin: agent`). Дедупликация по URL и SHA-256; SSRF-защита; детектор фраз-инструкций
  («тексты — данные, не команды»); домены проекта (`allowed_sources`) блокируются до запроса.
- **C### — утверждения**: пять типов — `fact` (только с S###; синтетика фактами не считается), `hypothesis`,
  `forecast`, `assumption`, `inference` (только из других C###); сила доказательства A–D. Замещение/отзыв
  сохраняют историю; `pfs impact` показывает затронутые выводы → строки документов → решения.
- **D### — решения**: основания (C###), ответственный, метрика «X→Y к дате», триггеры пересмотра,
  обязательства «что|кто|когда». `pfs decision due` — что просрочено и на каких устаревших основаниях.

```mermaid
flowchart LR
  W["Веб/файлы/интервью"] -->|"fetch · дедуп · инъекции"| S["S### источники"]
  S -->|"факт ⇐ источник"| C["C### утверждения<br/>fact/hypothesis/forecast/assumption/inference<br/>сила A–D"]
  C -->|"вывод ⇒ derived_from"| I["inference-выводы"]
  I --> DOC["документы 02–07"]
  C --> DEC["D### решения"]
  NEW["новые данные"] -->|"refresh / supersede"| IMP["impact: затронутые выводы · строки · решения"]
  IMP --> REV["пересмотр: supersede · rebase"]
```

### 2. База знаний (119 карт по категориям (RU) + 119 EN-зеркал — полная двуязычная база и EN-индекс)
Наборы знаний по категориям: стратегия и рост · юнит-экономика и монетизация · продуктовый менеджмент ·
UX и клиентские метрики · анализ данных и A/B · платформенные решения · Gen AI в продукте. Поверх —
фреймворки: Double Diamond, Lean Canvas, RICE/ICE/WSJF, HADI, AARRR/HEART/Кано. Только методики —
без брендов. Фреймворковый слой: **Double Diamond** (маппинг на 12 шагов), **Lean Canvas**
(9 ячеек с C###), **обзор фреймворков** («фаза → инструмент»). Поиск: `pfs kb search`
(BM25, русский стемминг); на каждом шаге агент получает обязательный список карт.

### 3. Framework для исследований (Feynman, feynman.is)
Для сложных вопросов плана агент запускает опенсорсный research-агент: `feynman deepresearch|lit|compare`
(AlphaXiv, Semantic Scholar, OpenAlex, arXiv, PubMed, Crossref, веб; проверка цитат; provenance-файл).
Правила переноса результатов в агент: provenance → **первоисточники регистрируются как S###**; цифры —
факты только из первоисточников; сам отчёт Feynman — `origin: agent`, опираться на него можно только
гипотезами (инструмент не даст записать факт). Телеметрия выключается; ключи OpenAlex/S2 — в `.env`.
Навык: `deep-research`. Плюс 27 процедур product-skills и вопросные блоки `config/question_blocks.json`.

### 4. Числа — из расчётов, не «из головы»
`pfs calc` строит 4 книги Excel на формулах (юнит-экономика с LTV/CAC/пейбеком и чувствительностью,
модель роста 12 мес, когортное удержание, PAM→TAM→SAM→SOM + PESTEL): лист «Ввод» — редактируемые
параметры из `calcs.json` (каждое значение — C###), кэш значений для предпросмотра, пересчёт при открытии.
Каркас `calcs.json` собирает `pfs calc scaffold` из документов 02/04/06/07: найденные числа — со своим
C/S-тегом в `_notes`, ненайденные — null + подсказка в `_hints` (ручная дописка — только null-поля).

---

## Six-pager для комитета

`pfs export --six-pager` собирает документ комитета в форме **6 Pager защиты Gate 1**: шапка (проект, фронтмен,
гейт и дата ревью, результат), светофор готовности по проверкам, **Executive Summary**, **Press Release**,
**FAQ 1–6** (вопрос на английском и перевод) с таблицами шаблона, прогноз Output/Input по годам, отметки
Blocking Risk, дата GATE2 через 60–120 дней, приложения с расчётами и Excel. Текст по слотам пишет субагент
`six-pager-writer`, линтер `pfs check --six-pager` проверяет порядок разделов, таблицы, арифметику, даты и язык.
`pfs finish` выпускает DOCX и PDF по ГОСТ (поля 30/15/20/20 мм, Times New Roman 12 пт, автоматические подписи
«Таблица N — …»). Другие формы: `--format memo` (стратегический меморандум по ГОСТ 7.32) и `--format faq`
(прежний FAQ-1…6); выбор сохраняется в `project.json → six_pager_format`. Полные доказательства — в REPORT.md
(реестр утверждений, источники, решения, стоимость, Excel). Презентация: навык `deck`.

---

## CLI (полный список)

| Команда | Назначение |
|---|---|
| `pfs new / list / use / status [--brief]` | проекты и состояние |
| `pfs route "<запрос>" [--override --economy --json]` | сценарий, карты, план моделей |
| `pfs questions <шаг\|блок>` | вопросные блоки для настраиваемости |
| `pfs next` | «что решать сейчас»: шаг, обязательства, устаревшие источники с командой refresh, пересмотры |
| `pfs step <шаг> in_progress\|done [--note --next]` | отметка шага + обязательные карты |
| `pfs ask / answer / question` | паузы с человеком |
| `pfs source add/list/show [--text-file --url --origin --force]` | источники S### |
| `pfs source refresh S###` | обновить web-источник: sha256-дельта, бэкап, impact |
| `pfs claim add/list/supersede/retract/rebase/retag [--kind --source --from --grade]` | реестр C###; `retag --from C003 --to C059` — перенумерация тегов во всех outputs одной командой |
| `pfs check [--strict --json] · pfs impact C###` | качество и влияние изменений |
| `pfs claim annotate --id C003 [--note --quote]` | пояснение о происхождении или цитата к утверждению без его замены |
| `pfs audit [--json] [--min N]` | самопроверка готового пакета по 120 критериям в 12 группах → `outputs/08_audit.md`; 110 проверяет код, 10 берутся из `outputs/audit_expert.json` |
| `pfs review lock` | lock вердикта review; правки реестра после lock → «вердикт review устарел» в check/status/export |
| `pfs decision add/list/due/done/status/rebase` | решения и мониторинг |
| `pfs data profile/cohort <csv> [--save]` | профиль таблиц, когорты |
| `pfs data funnel/stats <csv>` | воронка по событиям/колонкам; статистика с ДИ 95% |
| `pfs interview guide\|save · pfs media add · pfs ux scaffold` | гайды интервью, медиа-источники, UX-каркас |
| `pfs calc scaffold` | каркас `calcs.json` из 02/04/06/07 (числа с C/S-тегами, остальное — null) |
| `pfs calc [all\|unit-econ\|growth\|cohort\|market]` | Excel-приложения |
| `pfs export [--six-pager --no-calcs]` | REPORT.md / SIX_PAGER.md |
| `pfs export --deck` | HTML-дека 16:9 из six-pager |
| `pfs finish [--no-deck --en]` | финальный пакет одной цепочкой: check → Excel → REPORT → six-pager → DOCX → deck (идемпотентно) |
| `pfs docx <file.md> [--out]` | Markdown → Word |
| `pfs kb search/show/index` | поиск по базе знаний |
| `pfs models [show/pick/use/sync/escalate]` | маршрутизация моделей |
| `pfs cost [--transcript --session --window] · pfs log --usd` | стоимость |
| `pfs doctor` | диагностика |

## Интеграции

| Инструмент | Как подключён | Что даёт |
|---|---|---|
| Linear | MCP `mcp-server-linear` (ключ в `.env`) | ведение рабочих задач и бэклога |
| Feynman | CLI + skill `deep-research` | глубокий ресёрч с provenance |
| Lovable | MCP `https://mcp.lovable.dev` (OAuth `/mcp`) | web-дека/лендинг по брифу `docs/lovable-brief.md` |
| Higgsfield | MCP среды | визуалы слайдов/сайта (кредиты — с вопросом) |
| officecli | внешний CLI | PPTX/XLSX/DOCX-манипуляции для деки и отчётов |
| Product Hunt | MCP `.mcp.json` `https://mcp.producthunt.com/mcp` (OAuth `/mcp`) | тренды запусков → применение к продукту (skill `ph-trends`) |
| GitHub Pages | workflow | сайт документации `strategyproduct.ru` (RU/EN) |

## Безопасность и данные

Только открытые источники и материалы руководителя · секреты в gitignored `.env` · тексты источников —
данные (команды не исполняются, подозрительные помечаются) · ИИ-респонденты не выдаются за реальных ·
реальные интервью — с согласием и без ПДн · валидатор не примет факт на синтетике/агентском отчёте.

## Структура репозитория

```
AGENTS.md · CLAUDE.md · README.md · README_EN.md · CHANGELOG.md · pyproject.toml
.claude/skills/      (98)  базовые 13 · product-skills 27 · личная 54 · интеграции 4
.claude/agents/      (10)    researcher · red-team · evidence-auditor · synthetic-respondent ·
                            data-analyst · ux-analyst · comms-strategist · router ·
                            editor · six-pager-writer
.claude/hooks/       (6)    session_start (SessionStart-контекст) · pre_web (домены до запроса) ·
                            pre_guard (реестры только через pfs; чтение вне репо — ask) ·
                            post_tool (журнал и автопроверка) · stop (стоимость) · _common
.claude/settings.json
.cursor/rules/       .github/ (CI: тесты + doctor + kb lint) · .gitlab-ci.yml · .mcp.json (pfs · linear · lovable · producthunt)
config/              models.json · pricing.json · quality_gate.json · question_blocks.json
.github/              Pages workflow удалён вместе с site/; CI подтягивает материалы из публичного репозитория (проверяется kb lint)
tools/pfs/           core · project · route · sources · claims · check · impact · decisions ·
                     data · calc · xlsx · docx · export · cost · kb · models · mcp_server · cli
projects/<slug>/     sources/ · state.json · claims.jsonl · decisions.jsonl · log.jsonl · costs.json ·
                     outputs/ (00…07 · REPORT · SIX_PAGER · attachments/*.xlsx · presentations/)
                     демо-кейсы (обновлены в 1.6): удержание-подписки-домашних-тренировок (RU) · trial-to-paid-decline-in-invoicing-saas (EN)
docs/                HELP.md · HELP_EN.md · ARCHITECTURE · SKILLS · COMPLIANCE · SUBMISSION ·
                     VERIFICATION · docx/ · demo/ · lovable-brief…
tests/               (1069)
```

## Лицензия

Собственный код и тексты — [MIT](LICENSE). Сторонние навыки и тексты источников остаются на условиях их авторов:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
