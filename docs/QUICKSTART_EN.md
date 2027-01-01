# Quick Start: full end-to-end agent testing

A step-by-step guide: how to verify the agent completely — from a clean install to the
final package (six-pager RU/EN, Excel, deck) in both languages. Every step has a command
and a pass criterion.

> Short install version — [INSTALL_EN.md](INSTALL_EN.md). RU version of this guide: [QUICKSTART_RU.md](QUICKSTART_RU.md). All commands — in the cheat sheet in the [README](../README_EN.md).

## Step 0. Clean install (5 minutes)

```bash
rm -rf ~/agent-test && mkdir ~/agent-test && cd ~/agent-test
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git agent
cd agent && bash scripts/install.sh --lang en    # 3 repos + global pfs + doctor
pfs doctor                             # PATH, Python, TLS, 119 maps, projects
```

✅ criterion: "Installation complete", doctor with no errors, `pfs --help` lists all commands.

## Version 1.5.1 demo runs

To see what the agent produces before your own run, open two real runs (7 December 2026, Claude Code, autopilot mode; the documents were rechecked and revised on 31 December, numbers below are from the new version):

- **Trial-to-paid decline in invoicing SaaS** (EN): `pfs use trial-to-paid-decline-in-invoicing-saas` —
  [six-pager PDF](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.pdf) · [report](https://strategyproduct.ru/assets/docs/invoicing/REPORT.docx); 17 sources, 49 active claims, automatic check 98/100.
- **Home-workout subscription retention** (RU, with an English six-pager): `pfs use удержание-подписки-домашних-тренировок` —
  [six-pager PDF (EN)](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER_EN.pdf) · [RU](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER.pdf) · [report](https://strategyproduct.ru/assets/docs/fitness/REPORT.docx);
  16 sources, 60 active claims, automatic check 98/100.

The step-by-step walkthrough of all 12 steps is at [strategyproduct.ru/en/demo.html](https://strategyproduct.ru/en/demo.html);
every file and register is in the [materials](https://strategyproduct.ru/en/materials.html).

## Step 1. RU run: full 12-step cycle with data

```bash
mkdir -p ~/agent-test/projects && export PFS_PROJECTS_DIR=~/agent-test/projects
pfs new "ATS: junior resume passes filters" "Junior resumes fail ATS filters (75% are cut before a recruiter). Build a keyword-match checker and hints to raise the pass rate from 40% to 80%?"
pfs route growth
printf '# Data: ATS and resumes\n\n- ATS is used by 98%% of Fortune 500.\n- The filter cuts 75%% of resumes before a recruiter.\n- Keyword match improves the pass rate 2-3x.\n' > /tmp/src.md
pfs source add /tmp/src.md --origin public
pfs claim add "ATS cuts 75% of resumes before a recruiter" --kind fact --source S001 --grade B --quote "The filter cuts 75% of resumes"
pfs claim add "98% of Fortune 500 use ATS" --kind fact --source S001 --grade B --quote "ATS is used by 98% of Fortune 500"
pfs claim add "Keyword match improves pass rate 2-3x" --kind fact --source S001 --grade B --quote "Keyword match improves the pass rate 2-3x"
pfs claim add "Junior resumes cover 40% of keywords" --kind hypothesis --source S001 --grade B
pfs step intake done --next sources && pfs step sources done --next research
```

✅ criterion: each step prints "Step maps", no errors.

## Step 2. Documents 00–07 + the quality gate

Fill 01–07 per the templates in `knowledge/templates/`:
03 — options + "Objections" for each, 04 — "Alternatives", "Chosen direction", "Conscious refusals",
05 — "Proof" table with [C###] tags + "Promise-to-product match",
06 — a two-plane KPI table with the "Plane" column.

```bash
pfs check --strict    # target: 0 errors
# the documents are ready — close the steps (a step without its document stays open; to skip: pfs step <step> skipped)
pfs step research done && pfs step discovery done && pfs step situation done && pfs step options done
pfs ask "Which option?" --options "A: keep as is,B: ATS scan" && pfs answer "B: ATS scan"
pfs step choice done && pfs step strategy done && pfs step validation done && pfs step review done
pfs decision add --title "ATS scan" --decision "Keyword-match checker module" --owner PM --grounds C001,C003 --review 2027-03-01
pfs step decision done --next finish
```

## Step 3. Two-step six-pager (PRO-46)

```bash
pfs export --six-pager          # step 1: the data pack + 6 Pager Gate 1 skeleton with slots
pfs check --six-pager           # step 2: the committee-document linter; loop "fix → 0 errors"
```

✅ criterion: 0 errors; footnotes [^N] match the sources; word budget ≤ 3500.

## Step 4. The final package

```bash
pfs finish    # REPORT, six-pager RU/EN (md/docx), Excel from calcs.json, deck
ls projects/*/outputs/   # REPORT, six-pager, deck, registries; Excel if calcs.json is filled in
```

✅ criterion: REPORT.md, SIX_PAGER.md/.docx, Excel, deck.html — all present (for a Russian project also SIX_PAGER_EN.md/.docx once the English text is written); the last line says the pack is ready.
If you skip calculations on purpose, say why: `pfs log "why" --kind calc-skip`; otherwise the pack stays "not ready".

## Step 5. EN run (alternating with RU)

```bash
pfs new --lang en "ATS resume scanner" "Junior resumes fail ATS filters. Build a keyword-match checker to raise pass rate from 40% to 80%?"
# repeat the steps in English; then verify:
grep -c "[а-яА-Я]" projects/*/outputs/SIX_PAGER_EN.md   # target: 0 Cyrillic characters
```

## Step 6. Smoke every CLI command

Run each command from the cheat sheet (README, HELP) — one line at a time:

```bash
pfs models && pfs kb search "test"
pfs data profile events.csv 2>/dev/null || true   # CSV/XLSX; a non-tabular file gives a clear error, not a Traceback
pfs interview guide --persona "Student"
pfs media add shot.png --desc "test" 2>/dev/null || true
pfs ab --hypothesis "Hypothesis [C001]" --metric "conversion"
pfs roadmap 2>/dev/null || true
pfs cost && pfs doctor
```

✅ criterion: no argparse usage errors, no Tracebacks.

## Step 7. The full test suite

```bash
python3 -m unittest discover -s tests   # target: OK, 1000+ tests
python3 scripts/update_skill_counts.py --check  # counters are fresh
```

## Step 8. MCP servers

In OpenCode: `/mcp` — every server shows "connected"
(`pfs-strategist` — the agent's tools; `linear`, `producthunt`, `lovable` —
external servers from `.mcp.json`: they require OAuth/keys in `.env` and are configured
separately; context7 and other environment plugins sit on top, outside `.mcp.json`).

## If something doesn't match

- A mismatch with a "✅ criterion" is a bug: open an issue in the
  [agent repository](https://github.com/Fighter90/product-factory-strategist-agent/issues).
- Common failures and remediation — [ADMIN_GUIDE_EN.md](ADMIN_GUIDE_EN.md), "Diagnostics".
