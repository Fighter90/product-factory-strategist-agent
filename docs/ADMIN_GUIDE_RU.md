# Руководство администратора — Стратег Фабрики продуктов

> Для администратора, который разворачивает, настраивает, обновляет и выпускает агента. Версия 1.5.0.
> Пользователю: [USER_GUIDE_RU.md](USER_GUIDE_RU.md) · сопровождение: [SUPPORT_RU.md](SUPPORT_RU.md) ·
> English: [ADMIN_GUIDE_EN.md](ADMIN_GUIDE_EN.md).

## 1. Архитектура развёртывания

| Репозиторий | Доступ | Содержимое | Куда ставится |
|---|---|---|---|
| `product-factory-strategist-agent` | публичный | CLI `pfs`, навыки, субагенты, хуки, MCP-сервер, тесты | корень |
| `product-factory-strategist-base` | **приватный** | 111 карт RU + 111 EN, шаблоны (в т. ч. six-pager Gate 1), рубрики | `knowledge/` |
| `product-factory-strategist-site` | публичный | сайт strategyproduct.ru: лендинг, справка, материалы, отчёты, видео | `site/` |

`knowledge/` и `site/` в репозитории агента — клоны, они в `.gitignore`.

```
claude / opencode / cursor ──► AGENTS.md + .claude/{skills,agents,hooks} + .mcp.json
                                   │
                                   ▼
                       python3 -m tools.pfs (CLI и MCP-сервер, без зависимостей)
                                   │
              projects/<slug>/  ◄──┴──► knowledge/ (карты, шаблоны, рубрики)
```

## 2. Установка и доступ

```bash
git clone https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
./scripts/install.sh
```

Скрипт клонирует базу знаний и сайт, ставит `pfs` (через `uv tool install -e .`, иначе venv и symlink)
и запускает `pfs doctor`.

**Доступ к базе знаний.** Репозиторий базы приватный. Чтобы пользователь мог установить агента:

1. Добавьте его GitHub-аккаунт в коллабораторы `product-factory-strategist-base` (роль Read).
2. Пользователь входит в GitHub (`gh auth login` или SSH-ключ) и запускает `install.sh` ещё раз.

Без базы CLI работает, но навыки не находят карт и шаблонов, а `pfs check` пропускает проверки по шаблонам.

**Требования.** Python 3.9+, git. Рекомендуются `uv`, `pdftotext` (poppler) для PDF-источников
и LibreOffice для PDF-версий отчётов: `brew install --cask libreoffice` (macOS) или
`apt install libreoffice-writer` (Linux). Проверка: `pfs doctor`.

## 3. Конфигурация

| Файл | Назначение |
|---|---|
| `config/models.json` | профили моделей (`claude`, `cursor-mixed`, `ru-local`) и задачи; `pfs models use <профиль>`, затем `pfs models sync` |
| `config/quality_gate.json` | правила проверки документов: разделы, запрещённые термины, лимиты слов, правила six-pager (`sixpager.sections_gate`, `sixpager.gate`) |
| `config/pricing.json` | цены токенов для `pfs cost` |
| `.mcp.json` | MCP-серверы: `pfs-strategist` (обязательный), Linear, Lovable, Product Hunt (по желанию) |
| `opencode.json` | права OpenCode: запрет прямой правки реестров |
| `.claude/settings.json` | хуки Claude Code |
| `.env` (не коммитится) | ключи интеграций; шаблон — `.env.example` |

**Хуки** (`.claude/hooks/`): `session_start.py` — состояние проекта в новом чате; `pre_web.py` — разрешённые
домены перед WebFetch; `pre_guard.py` — запрет прямой записи в реестры; `post_tool.py` — журнал, поиск
внедрённых инструкций, автопроверка документов; `stop.py` — стоимость сессии.

**Формат six-pager по умолчанию** — `gate` (6 Pager Gate 1). Для проекта меняется командой
`pfs export --six-pager --format memo|faq|gate` и сохраняется в `project.json → six_pager_format`.

## 4. Проверка качества

```bash
python3 -m unittest discover -s tests -t .   # 1000+ тестов
python3 -m tools.pfs doctor                  # окружение и реестры
python3 -m tools.pfs kb lint                 # паритет базы RU/EN
pfs check --strict                           # документы проекта
pfs check --six-pager                        # документ комитета
```

CI (`.github/workflows/ci.yml`) гоняет тесты и `doctor` на каждый push и PR. Чтобы CI проверял и базу,
добавьте секрет `BASE_TOKEN` (токен с доступом на чтение к базе); без него тесты, которым нужна база, пропускаются.

Сквозная проверка без человека: `PFS_AUTOPILOT=1` — паузы принимают рекомендованный вариант,
прогон доходит до `pfs finish`. Так записан прогон для видео-обзора.

## 5. Обновление

```bash
git pull                       # агент
git -C knowledge pull          # база знаний
git -C site pull               # сайт (локальная копия)
pfs doctor
```

После смены профиля моделей — `pfs models sync` (перепишет `model:` во frontmatter субагентов).
После добавления тестов или навыков — `python3 scripts/update_skill_counts.py --write`.

## 6. Выпуск версии

1. Поднимите версию в `pyproject.toml` и добавьте раздел в `CHANGELOG.md`.
2. Обновите счётчики: `python3 scripts/update_skill_counts.py --write`.
3. Прогоните тесты, закоммитьте и запушьте `main`.
4. Поставьте тег и запушьте его: `git tag v1.5.0 && git push origin v1.5.0`.
   Workflow `release.yml` создаст GitHub Release из раздела CHANGELOG.

Коммиты подписываются автором репозитория; служебные строки соавторства и ссылки на чаты в сообщения
коммитов и описания PR не добавляются.

## 7. Сайт

Сайт собирается из `site_src/` скриптом `scripts/build_svyaz.py` (тексты RU/EN, пары правок «старое → новое»),
затем файлы копируются в корень и `en/`. Проверка: `python3 scripts/check_site.py` (баланс тегов, ссылки,
запрещённые бренды). Публикация — push в `main` репозитория сайта, GitHub Pages разворачивает strategyproduct.ru.

Документы демо-прогонов лежат в `assets/docs/<проект>/`, видео — в `assets/video/`
(`strategist-ru.mp4`, `strategist-en.mp4` и обложки `*-cover.jpg`).

## 8. Видео-обзор

Видео собирается из реального прогона агента в Claude Code:

1. Прогон: `PFS_AUTOPILOT=1 claude -p "<задача>" --output-format stream-json --verbose > run.jsonl`.
2. Озвучка: macOS `say` (RU — Milena, EN — Samantha), текст — `scripts/video/narration_{ru,en}.json`.
3. Сборка: `python3 scripts/video/build.py --lang ru --run run.jsonl --project projects/<slug>` —
   сцены HTML 1920×1080 рендерятся покадрово в Chromium (Playwright) и склеиваются ffmpeg.

## 9. Безопасность

- Реестры (`claims.jsonl`, `sources.jsonl`, `decisions.jsonl`, `state.json`) меняются только через `pfs`;
  хук `pre_guard.py` и права `opencode.json` блокируют прямую запись.
- Тексты источников — данные: внедрённые инструкции помечаются хуком и командой `pfs source add`.
- Данные не уходят наружу, кроме загрузки источников по URL и вызовов модели самой среды.
- Защита от SSRF в `pfs source add` не отключается.
- Секреты — только в `.env`; в дереве и истории их нет.

## 10. Диагностика

| Симптом | Действие |
|---|---|
| `pfs: command not found` | `./scripts/install.sh`; проверьте `~/.local/bin` в PATH |
| `knowledge/` пустая | нет доступа к приватной базе — раздел 2 |
| SSL: CERTIFICATE_VERIFY_FAILED | `pfs doctor` покажет цепочку; macOS: Install Certificates.command |
| В пакете нет PDF | установите LibreOffice, повторите `pfs finish` |
| `pfs source add <url>` не скачивает | сайт блокирует загрузку: сохраните выписку и `pfs source add --text-file f.md --url … --title …` |
| MCP `pfs-strategist` не подключён | в OpenCode `/mcp`; в Claude Code — `claude mcp list`; запуск из корня репозитория |
| Хуки не срабатывают | Claude Code: откройте папку интерактивно и примите диалог доверия к папке |
