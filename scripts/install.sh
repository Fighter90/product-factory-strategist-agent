#!/usr/bin/env bash
# Установка Strategist CLI (pfs): подтягивает все три репозитория проекта
# и ставит pfs как глобальную команду. Всё автоматически, с проверкой.
#
#   1. база знаний (приватная) → knowledge/   карты знаний, шаблоны, рубрики
#   2. site (публичный)      → site/        стратегproduct.ru — локальная копия
#   3. этот репозиторий (код) → pfs (uv tool install -e . или venv + symlink)
#   4. проверка: pfs doctor + наличие INDEX.md/index.html
set -euo pipefail
# корень репозитория — каталогом выше scripts/ (работает и для ./scripts/install.sh,
# и для bash scripts/install.sh, и для запуска из другого каталога)
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

BASE_REPO="https://github.com/Fighter90/product-factory-strategist-base.git"
SITE_REPO="https://github.com/Fighter90/product-factory-strategist-site.git"

# язык сообщений: ./scripts/install.sh --lang en или PFS_LANG=en (по умолчанию — русский)
[ "${1:-}" = "--lang" ] && [ -n "${2:-}" ] && PFS_LANG="$2"
PFS_LANG="${PFS_LANG:-ru}"; export PFS_LANG
L() { if [ "$PFS_LANG" = "en" ]; then printf "%s" "$2"; else printf "%s" "$1"; fi; }  # L "рус" "eng"

step() { printf "\n→ %s\n" "$*"; }
ok()   { printf "✓ %s\n" "$*"; }
fail() { printf "✗ %s: %s\n" "$(L ОШИБКА ERROR)" "$*" >&2; exit 1; }

# ---------- 1. База знаний (публичный репозиторий) ----------
step "$(L "1/4 База знаний: product-factory-strategist-base (приватная — нужен доступ на GitHub)" "1/4 Knowledge base: product-factory-strategist-base (private — GitHub access required)")"
if [ -d knowledge/methods ] && [ -n "$(ls knowledge/methods/*.md 2>/dev/null | head -1)" ]; then
  ok "$(L "knowledge/ уже на месте (обновить: cd knowledge && git pull)" "knowledge/ already in place (update: cd knowledge && git pull)")"
else
  if [ -f knowledge/INDEX.md ]; then
    echo "→ $(L "найдены пустые INDEX-оболочки без карт — докачиваю базу целиком" "empty INDEX shells without cards found — fetching the whole base")"
    rm -rf knowledge
  fi
  # репозиторий базы приватный: git спросит учётные данные GitHub (или возьмёт их из gh/SSH);
  # при наличии gh — клонируем через него, он использует сохранённый токен
  if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    gh repo clone Fighter90/product-factory-strategist-base knowledge -- --depth 1 2>&1 | grep -v "^Cloning" || true
  else
    git clone --depth 1 "$BASE_REPO" knowledge 2>&1 | grep -v "^Cloning" || true
  fi
  [ -f knowledge/INDEX.md ] || fail "$(L "база не подтянулась. Репозиторий product-factory-strategist-base
приватный: нужен доступ к нему на GitHub. Войдите (gh auth login) или настройте SSH-ключ,
попросите владельца добавить вас в репозиторий и запустите install.sh ещё раз." "the knowledge base was not fetched. The product-factory-strategist-base repository
is private: you need access to it on GitHub. Sign in (gh auth login) or set up an SSH key,
ask the owner to add you to the repository and run install.sh again.")"
  ok "$(L "knowledge/ подтянута (111 карт RU + 111 EN, шаблоны, рубрики)" "knowledge/ fetched (111 RU + 111 EN cards, templates, rubrics)")"
fi

# ---------- 2. Сайт (публичный репозиторий) ----------
step "$(L "2/4 Сайт: product-factory-strategist-site (публичный)" "2/4 Site: product-factory-strategist-site (public)")"
if [ -f site/index.html ]; then
  ok "$(L "site/ уже на месте (обновить: cd site && git pull)" "site/ already in place (update: cd site && git pull)")"
else
  git clone --depth 1 "$SITE_REPO" site
  [ -f site/index.html ] || fail "$(L "сайт не подтянулся" "the site was not fetched")"
  ok "$(L "site/ подтянут (strategyproduct.ru — локальная копия)" "site/ fetched (strategyproduct.ru — local copy)")"
fi

# ---------- 3. Установка pfs как глобальной команды ----------
step "$(L "3/4 Установка pfs" "3/4 Installing pfs")"
if command -v uv >/dev/null 2>&1; then
  echo "→ uv tool install -e . ($(L "editable: обновления main подхватываются сами" "editable: updates to main are picked up automatically"))"
  uv tool install -e . --force
  case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "⚠ $(L "добавьте в PATH" "add to PATH"): export PATH=\"\$HOME/.local/bin:\$PATH\"";; esac
elif command -v python3 >/dev/null 2>&1; then
  echo "→ $(L "uv не найден: venv ~/.pfs-venv + symlink в ~/.local/bin" "uv not found: venv ~/.pfs-venv + symlink in ~/.local/bin")"
  python3 -m venv ~/.pfs-venv
  ~/.pfs-venv/bin/pip install --upgrade pip >/dev/null
  ~/.pfs-venv/bin/pip install -e .
  mkdir -p ~/.local/bin
  ln -sf ~/.pfs-venv/bin/pfs ~/.local/bin/pfs
  case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "⚠ $(L "добавьте в PATH" "add to PATH"): export PATH=\"\$HOME/.local/bin:\$PATH\"";; esac
else
  fail "$(L "нужен uv (https://docs.astral.sh/uv/) или python3." "uv (https://docs.astral.sh/uv/) or python3 is required.")"
fi

# ---------- 4. Проверка установки ----------
# bin-каталог (~/.local/bin) свежей установки — в PATH текущего сеанса
export PATH="$HOME/.local/bin:$PATH"
step "$(L "4/4 Проверка" "4/4 Check")"
FAILS=0
command -v pfs >/dev/null 2>&1 && ok "$(L "pfs — глобальная команда" "pfs is a global command")" || { echo "✗ $(L "pfs не в PATH" "pfs is not in PATH")"; FAILS=1; }
[ -f knowledge/INDEX.md ] && ok "$(L "база знаний: knowledge/INDEX.md на месте" "knowledge base: knowledge/INDEX.md in place")" || { echo "✗ $(L "нет" "missing") knowledge/INDEX.md"; FAILS=1; }
[ -f site/index.html ] && ok "$(L "сайт: site/index.html на месте" "site: site/index.html in place")" || { echo "✗ $(L "нет" "missing") site/index.html"; FAILS=1; }
python3 -c "import tools.pfs" >/dev/null 2>&1 && ok "$(L "tools.pfs импортируется" "tools.pfs imports")" || { echo "✗ $(L "tools.pfs не импортируется" "tools.pfs does not import")"; FAILS=1; }
pfs doctor | tail -6 || true
[ "$FAILS" -eq 0 ] && echo "" && echo "✓ $(L "Установка завершена: все три репозитория на месте, pfs готов." "Installation complete: all three repositories are in place, pfs is ready.")" \
  && echo "  $(L "Запуск: pfs new \"<название>\" \"<запрос>\"  ·  Сайт локально: open site/index.html" "Start: pfs new --lang en \"<title>\" \"<request>\"  ·  Local site: open site/index.html")" \
  || exit 1
echo ""
pfs --help | head -3
echo "$(L "Готово: pfs — глобальная команда. Проекты: <репо>/projects (или env PFS_PROJECTS_DIR)." "Done: pfs is a global command. Projects: <repo>/projects (or env PFS_PROJECTS_DIR).")"
