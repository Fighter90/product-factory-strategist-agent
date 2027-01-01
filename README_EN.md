# Product Factory Strategist

**[RU](README.md) · [EN](README_EN.md)**

An AI agent for a digital product director: from a vague request ("why is retention dropping", "who do we sell
the new service to", "what do we tell the audience") to a **verifiable** picture of the situation, substantively
distinct options, and aligned product and communication strategies. After the decision, the agent keeps its
grounds, tracks commitments, and revisits conclusions when new data arrives.

This is a repository folder: instructions, knowledge sets organized by category (strategy · economics · product ·
UX · data · platforms · Gen AI), 98 skills, 10 subagents, 5 hooks, and a dependency-free Python CLI/MCP toolset.
Works in Claude Code, Cursor, Codex, OpenCode, Windsurf, Copilot. It runs on the cloud model
of your environment, no local model needed: see [HELP, section 10](docs/HELP_EN.md#10-working-in-different-environments).

**Links:** [Docs site RU/EN](https://strategyproduct.ru/en/) · [Demo run reports](https://strategyproduct.ru/en/#reports) ·
[User guide](docs/USER_GUIDE_EN.md) · [Administrator guide](docs/ADMIN_GUIDE_EN.md) ·
[Presentation (PDF)](docs/presentation/Strategist_EN.pdf) · [HELP](docs/HELP_EN.md) · [Skills registry](docs/SKILLS.md) ·
[CHANGELOG](CHANGELOG.md) · [Releases](https://github.com/Fighter90/product-factory-strategist-agent/releases)

## Video overview

[![Video: a real agent run in Claude Code](assets/video-en-poster.jpg)](https://youtu.be/hSKOalYlPNY)

Three minutes on YouTube: a real agent run in Claude Code from the product lead's request to the Gate 1 six-pager —
[watch in English](https://youtu.be/hSKOalYlPNY) ·
[смотреть на русском](https://youtu.be/zHs_QFyU0k4). The run's document package is in
the [Reports](https://strategyproduct.ru/en/#reports) section of the site.

---


## Demo runs (version 1.5.1)

Two real runs in Claude Code from a clean `install.sh` on 7 December 2026, in autopilot mode
(`PFS_AUTOPILOT=1`: at each pause the agent accepts its own recommended option and logs it). The full projects are
in `projects/`, the step-by-step walkthrough is on the [demo page](https://strategyproduct.ru/en/demo.html), and every file
is in the [materials](https://strategyproduct.ru/en/materials.html).

| Run | Language | Outcome | Gate 1 six-pager | More |
|---|---|---|---|---|
| **Trial-to-paid decline in invoicing SaaS** — `projects/trial-to-paid-decline-in-invoicing-saas` | EN | 17 sources, 49 active claims, 6 options, 10 red-team objections; proposal: an agency billing-cycle trial behind a two-week diagnostic gate (B), awaiting approval; automatic check 98/100, 0 errors; the run took about 19 min. Documents revised on 31 December | [PDF](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.pdf) · [DOCX](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.docx) | [Report](https://strategyproduct.ru/assets/docs/invoicing/REPORT.docx) · [Excel](https://strategyproduct.ru/assets/docs/invoicing/unit_economics.xlsx) · [Deck](https://strategyproduct.ru/assets/docs/invoicing/deck.html) |
| **Home-workout subscription retention** — `projects/удержание-подписки-домашних-тренировок` | RU (+ EN six-pager) | 16 sources, 60 active claims, 6 options, 7 red-team objections; proposal: diagnostics first (B), then a "First 6 weeks" programme (C), awaiting approval; automatic check 98/100, 0 errors; the run took about 25 min. Documents revised on 31 December | [PDF EN](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER_EN.pdf) · [PDF RU](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER.pdf) · [DOCX EN](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER_EN.docx) | [Report](https://strategyproduct.ru/assets/docs/fitness/REPORT.docx) · [Excel](https://strategyproduct.ru/assets/docs/fitness/unit_economics.xlsx) · [Deck](https://strategyproduct.ru/assets/docs/fitness/deck.html) |
| Online tutors — the run from the video overview (1.5.0) | RU and EN | EN run: 10 sources, 46 claims, 5 options | [PDF EN](https://strategyproduct.ru/assets/docs/tutors/SIX_PAGER_EN.pdf) · [PDF RU](https://strategyproduct.ru/assets/docs/tutors/SIX_PAGER.pdf) | [Video](https://youtu.be/hSKOalYlPNY) |

```bash
pfs use trial-to-paid-decline-in-invoicing-saas   # open the demo run
pfs status && pfs check --strict                  # where it stopped and the quality check
```

Other projects in `projects/` are runs of earlier versions (FAQ-1…6 and memo forms), kept for history.

---

## Quick start (5 minutes)

> Full end-to-end agent testing guide: [QUICKSTART_EN.md](docs/QUICKSTART_EN.md)

## Installation

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
./scripts/install.sh --lang en   # English messages; without the flag: Russian
pfs --help
```

> **The install pulls all three repositories** and verifies the result:
>
> | Repository | Access | Pulled | Into |
> |---|---|---|---|
> | [product-factory-strategist-agent](https://github.com/Fighter90/product-factory-strategist-agent) | public | this code | current dir |
> | [product-factory-strategist-base](https://github.com/Fighter90/product-factory-strategist-base) | public | RU/EN knowledge maps, templates, rubrics | `knowledge/` |
> | [product-factory-strategist-site](https://github.com/Fighter90/product-factory-strategist-site) | public | strategyproduct.ru | `site/` |
>


Details, PEP 668, updates, uninstall, testing and troubleshooting — [docs/INSTALL_EN.md](docs/INSTALL_EN.md).

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
python3 -m tools.pfs doctor                    # environment check
python3 -m unittest discover -s tests          # 1069 tests
# in Claude Code (run `claude` in the folder) write the task:
# "Our paid anti-spam service is losing subscribers. What do we do and what do we tell customers?"
```

The agent creates the project, runs question blocks, builds the research and shows progress as
`Step N/12 · …`. Say **"stop"** to pause, **"clarify: …"** to adjust, **"build the six-pager in two languages with an Excel model and a committee report"**, **"make the presentation"** for a deck from the six-pager. After a break, open a new
chat — state is restored automatically.

---

## How the agent works: 12 steps

At every step the agent **reads the mandatory knowledge cards** (printed by `pfs step`), passes a
**question block** (`pfs questions <step>` — at least 1–3 questions to you; skipping requires a log note),
and hits **quality gates**. Double Diamond phases: Discover (1–4) → Define (5–7) → Develop (8–10) →
Deliver (11–12). The 1–12 numbering matches the CLI, the docs and the site.

```mermaid
flowchart TD
  Q["director's request"] --> R["route: scenario · cards · models"]
  R --> S1["1 intake: brief"] --> S2["2 sources"] --> S3["3 research"] --> S4["4 discovery: personas/JTBD"] --> S5["5 situation"] --> S6["6 options + red team"] --> S7{{"7 choice: HUMAN"}} --> S8["8 strategy"] --> S9["9 validation"] --> S10["10 review: check + rubric + six-pager"] --> S11{{"11 decision: HUMAN"}} --> FIN["finish: REPORT + six-pager RU/EN + Excel — end of the run"]
  S12["12 monitoring: a separate mode — on command or `decision due`"]
  S11 -.-> S12
  S7 -.->|"pfs questions"| QB["question blocks"]
  S10 --> DECK["six-pager + Excel"]
  S12 -->|"new data"| REF["impact → supersede → rebase"]
```

| # | Step | What the agent does | Mandatory cards | Question block | Gate |
|---|---|---|---|---|---|
| 1 | intake | ≤3 questions, brief, assumptions | M-brief-hypotheses, M-customers, M-jtbd | intake-* | **human approves** |
| 2 | sources | Web/PDF/DOCX/XLSX/CSV → S###, dedup, protection | M-source-criticism, M-research-types | intake-constraints | allowed domains |
| 3 | research | Plan from decision-changing questions; calculations; interviews | M-research-types, M-quant-methods, M-ab-testing, M-sql-for-pm | discovery-jtbd | answered or gap named |
| 4 | discovery | Personas, JTBD, user alternatives | M-jtbd, M-audience-research, M-customers | discovery-segment | segment+personas fixed |
| 5 | situation | Known / unknown / contradictions | M-source-criticism, M-external-environment, M-competitors | situation-gaps | `pfs check` |
| 6 | options | ≥3 options + red team + falsifiers | M-goals-drivers-bets, M-risks, M-double-diamond, M-lean-canvas | options-criteria | check + red team |
| 7 | choice | Comparison and recommendation | M-decision-daci | choice-reversibility | **human decides** |
| 8 | strategy | Product + communication | M-usp, M-product-communication, M-monetization, M-unit-economics | strategy-promise | promises ↔ product |
| 9 | validation | Metric, baseline, duration, counter-metrics | M-ab-testing, M-success-metrics | validation-metric | 5 sections |
| 10 | review | check + rubric + six-pager with Excel | M-six-pager, M-source-criticism | — | rubric ≥ threshold |
| 11 | decision | Grounds, owners, commitments | M-decision-daci, M-model-validation | decision-commitments | **human approves** |
| 12 | monitoring | A separate mode: deadlines, new data, revisions — on command or `decision due` | M-loyalty-metrics | — | `pfs decision due` empty |

Stop points — only intake, choice, decision and `pfs finish`: between them the agent moves without pauses.
After decision the agent assembles the final pack `pfs finish` (REPORT, six-pager RU and EN, Excel, DOCX, deck)
and sends one final message with links — "continue" is no longer needed. Monitoring never ends by definition
and starts only on command (`pfs next`, "check the commitments") or on the `pfs decision due` trigger; decision
commitments (WBS, drafts) are not executed without an explicit request. QA and CI have the autopilot mode
`PFS_AUTOPILOT=1`: pauses take the recommended option, every pause and answer is logged.

---

## Architecture

```mermaid
flowchart TB
  U["Product director"] -->|"request · answers to question blocks"| ENV
  subgraph ENV["LLM environment (Claude Code / Cursor / OpenCode / Codex…)"]
    AG["AGENTS.md — 12-step process, rules"] --> SK["skills: 98<br/>(base + product-skills 27 + integrations: ph-trends · sdd · deck · premortem)"]
    AG --> SUB["subagents: 10<br/>researcher · red-team · evidence-auditor · synthetic-respondent · data-analyst · ux-analyst · comms-strategist · router · editor · six-pager-writer"]
    AG --> HK["hooks: 5<br/>SessionStart · PreWeb-domains · PreGuard-registries · PostTool-log · Stop-cost (+ shared module)"]
  end
  ENV -->|"CLI: pfs … · MCP: pfs-strategist"| TOOLS
  subgraph TOOLS["tools/pfs — deterministic guarantees (stdlib only)"]
    P["projects/&lt;slug&gt;<br/>state · outputs · calcs.json"] --> S["sources S###<br/>dedup · SSRF · injection scan"]
    S --> CL["claims C###<br/>fact/hypothesis/forecast/assumption/inference · grade A–D"]
    CL --> CH["check --strict<br/>quality gate"]
    CAL["calc → Excel workbooks<br/>Input sheet + formulas"] --> EX["export<br/>REPORT.md · SIX_PAGER.md (memo, GOST)"]
    CH --> EX
    DEC["decisions D###<br/>grounds · commitments"] --> MON["decision due<br/>what to decide now"]
  end
  KB["knowledge/ — 119 cards across categories (RU) + 119 EN mirrors (full bilingual base) (methods_en/) + INDEX_EN.md<br/>+ frameworks: Double Diamond · Lean Canvas · RICE/ICE/WSJF · AARRR/HEART/Kano"]
  ENV -->|kb search / route| KB
  FEY["Feynman (feynman.is)<br/>deepresearch · lit · compare"] -->|"provenance → primary sources → S###"| S
  EX --> ATT["outputs/attachments/*.xlsx<br/>recalculated on open"]
```

Four layers you never mix: **instructions** (AGENTS.md, skills) ≠ **knowledge** (knowledge/) ≠
**project materials** (projects/`<slug>`) ≠ **state** (state.json, *.jsonl). A previous agent answer never
becomes a fact: it is stored as `inference` with grounds; when a ground is retracted, `pfs check` flags
every place referencing it.

---

## Skills: structure and how to invoke

```mermaid
flowchart TB
  SK["98 skills"] --> B["Base 13: process steps<br/>intake · research · situation · options · strategy · validation · decision-support · data-analysis · interviews · ux-review · six-pager · deep-research · strategist"]
  SK --> P["Product-skills 27: method procedures<br/>market-sizing · unit-economics · traction-modeling · solution-design · problem-design · …"]
  SK --> L["Personal library 54<br/>design · marketing · science · docs/media · meta"]
  SK --> INT["Integrations 4<br/>ph-trends · premortem · sdd · deck"]
  B & P & L & INT --> INV["Invocation: automatic by triggers · explicit 'use skill X' · via process steps"]
```

98 skills in `.claude/skills/`, four groups:

- **base 13** — process steps (one per workflow stage: intake → sources → research → … → monitoring).
- **product-skills 27** — method procedures (problem and solution design, traction modeling, unit economics,
  market sizing, interviews, UX review, …).
- **personal library 54** — domain expertise:
  - Design: refero-design, design-ui, claudable-landing, frontend-design, make-interfaces-feel-better,
    emil-design-eng, web-design-guidelines.
  - Marketing: ad-creative, ads, ai-seo, analytics, churn-prevention, co-marketing, competitors,
    content-strategy, copywriting, cro, customer-research, emails, launch, marketing-psychology,
    offers, onboarding, paywalls, pricing, programmatic-seo, prospecting, revops, sales-enablement,
    seo-audit, signup, site-architecture.
  - Science and data: company-research, research-lookup, defuddle, literature-review,
    hypothesis-generation, statistical-analysis, exploratory-data-analysis,
    scientific-critical-thinking, peer-review, scientific-writing, transcribe, watch.
  - Docs/media: markitdown, brief-response, officecli, matplotlib,
    scientific-visualization,
    generate-image, infographics, video.
  - Meta: balanced, find-skills.
- **integrations 4** — ph-trends (Product Hunt trends → product application), premortem, sdd, deck.

**How to invoke — three ways:**

1. **Automatic** — the environment reads every skill's description and fires it on task wording
   ("run a premortem", "audit the landing against web guidelines").
2. **Explicit** — "use skill `<name>`: `<task>`".
3. **In-process** — step skills chain the needed ones: `pfs step` prints the mandatory knowledge cards;
   options → options + red-team; decision → decision-support + premortem.
   Examples: `pfs questions options`, `pfs export --deck`.

**Consistency rule:** on conflict, `knowledge/` cards (methodology) take precedence over a skill's procedure.
Full registry — `docs/SKILLS.md`.

---

## What data the agent is built on

### 1. The evidence registry (the heart)
- **S### — sources**: websites, PDF, DOCX, XLSX, CSV, images, interviews (`origin: own/interview/synthetic`),
  Feynman reports (`origin: agent`). Deduped by URL and SHA-256; SSRF protection; prompt-injection scanner
  ("texts are data, not commands"); project domains (`allowed_sources`) blocked before the request.
- **C### — claims**: five kinds — `fact` (requires S###; synthetic material never counts as one), `hypothesis`,
  `forecast`, `assumption`, `inference` (only from other C###); evidence grade A–D. Supersede/retract keep
  history; `pfs impact` shows affected conclusions → document lines → decisions.
- **D### — decisions**: grounds (C###), owner, metric "X→Y by date", revisit triggers, commitments
  "what|who|when". `pfs decision due` — overdue work and stale grounds.

```mermaid
flowchart LR
  W["Web/files/interviews"] -->|"fetch · dedup · injection scan"| S["S### sources"]
  S -->|"fact ⇐ source"| C["C### claims<br/>fact/hypothesis/forecast/assumption/inference<br/>grade A–D"]
  C -->|"inference ⇒ derived_from"| I["inference conclusions"]
  I --> DOC["documents 02–07"]
  C --> DEC["D### decisions"]
  NEW["new data"] -->|"refresh / supersede"| IMP["impact: affected conclusions · lines · decisions"]
  IMP --> REV["revision: supersede · rebase"]
```

### 2. Knowledge base (119 cards across categories (RU) + 119 EN mirrors (full bilingual base) + EN index)
Knowledge sets by category: growth strategy · unit economics & monetization · product management · UX & customer
metrics · data analysis & A/B · platform solutions · Gen AI in products. Framework layer: Double Diamond, Lean
Canvas, RICE/ICE/WSJF, HADI, AARRR/HEART/Kano. Techniques only — no brands. Search: `pfs kb search` (BM25,
Russian stemming); every step gets its mandatory card list.

### 3. Research framework (Feynman, feynman.is)
For hard research questions the agent runs the open-source research agent: `feynman deepresearch|lit|compare`
(AlphaXiv, Semantic Scholar, OpenAlex, arXiv, PubMed, Crossref, web; citation checks; a provenance file).
Transfer rules: provenance → **primary sources are registered as S###**; numbers are facts only from primary
sources; the Feynman report itself is `origin: agent` — only hypotheses may reference it (the tool will refuse
a fact). Telemetry off; OpenAlex/S2 keys in `.env`. Skill: `deep-research`. Plus 27 product-skills procedures
and question blocks in `config/question_blocks.json`.

### 4. Numbers come from calculations, not "from the head"
`pfs calc` builds 4 formula-driven Excel workbooks (unit economics with LTV/CAC/payback + sensitivity,
a 12-month growth model, cohort retention, PAM→TAM→SAM→SOM + PESTEL): the Input sheet holds editable
parameters from `calcs.json` (every value traced to a C###), cached values for preview, recalculation on open.
The `calcs.json` skeleton is generated by `pfs calc scaffold` from the 02/04/06/07 documents: found numbers
carry their C/S tag in `_notes`, misses become null + a hint in `_hints` (manual filling — only the null fields).

---

## Six-pager for the committee

`pfs export --six-pager` builds the committee document in the **6 Pager Gate 1** form: a header (project, front
person, gate and review date, outcome), a readiness traffic light computed from checks, **Executive Summary**,
**Press Release**, **FAQ 1–6** (English question with a Russian translation) with the template tables, an
Output/Input forecast by year, Blocking Risk marks, a GATE2 date 60–120 days out, and appendices with calculations
and Excel. The `six-pager-writer` subagent writes the text slot by slot; the `pfs check --six-pager` linter checks
section order, tables, arithmetic, dates and language. `pfs finish` produces DOCX and PDF (GOST layout: margins
30/15/20/20 mm, Times New Roman 12 pt, automatic "Table N — …" captions). Other forms: `--format memo` (GOST 7.32
strategy memo) and `--format faq` (the earlier FAQ-1…6); the choice is stored in `project.json → six_pager_format`.
Full evidence lives in REPORT.md (claims register, sources, decisions, cost, Excel). Presentation: the `deck` skill.

---

## CLI (full list)

| Command | Purpose |
|---|---|
| `pfs new / list / use / status [--brief]` | projects and state |
| `pfs route "<request>" [--override --economy --json]` | scenario, cards, model plan |
| `pfs questions <step\|block>` | question blocks for strategy tuning |
| `pfs next` | "what to decide now": step, commitments, stale sources with a refresh command, reviews |
| `pfs step <step> in_progress\|done [--note --next]` | step mark + mandatory cards |
| `pfs ask / answer / question` | human checkpoints |
| `pfs source add/list/show [--text-file --url --origin --force]` | sources S### |
| `pfs source refresh S###` | refresh a web source: sha256 delta, backup, impact |
| `pfs claim add/list/supersede/retract/rebase/retag [--kind --source --from --grade]` | claims C###; `retag --from C003 --to C059` renumbers claim tags across all outputs in one command |
| `pfs check [--strict --json] · pfs impact C###` | quality and change impact |
| `pfs claim annotate --id C003 [--note --quote]` | add an origin note or a quote to a claim without replacing it |
| `pfs audit [--json] [--min N]` | self-check of the finished package against 120 criteria in 12 groups → `outputs/08_audit.md`; 110 are checked by code, 10 come from `outputs/audit_expert.json` |
| `pfs review lock` | lock the review verdict; registry edits after the lock → "verdict stale" in check/status/export |
| `pfs decision add/list/due/done/status/rebase` | decisions and monitoring |
| `pfs data profile/cohort <csv> [--save]` | table profile, cohorts |
| `pfs data funnel/stats <csv>` | funnel over events/columns; stats with 95% CI |
| `pfs interview guide\|save · pfs media add · pfs ux scaffold` | interview guides, media sources, UX scaffold |
| `pfs calc scaffold` | `calcs.json` skeleton from 02/04/06/07 (numbers with C/S tags, the rest — null) |
| `pfs calc [all\|unit-econ\|growth\|cohort\|market]` | Excel attachments |
| `pfs export [--six-pager --no-calcs]` | REPORT.md / SIX_PAGER.md |
| `pfs export --deck` | 16:9 HTML deck from the six-pager |
| `pfs finish [--no-deck --en]` | full package in one chain: check → Excel → REPORT → six-pager → DOCX → deck (idempotent) |
| `pfs docx <file.md> [--out]` | Markdown → Word |
| `pfs kb search/show/index` | knowledge search |
| `pfs models [show/pick/use/sync/escalate]` | model routing |
| `pfs cost [--transcript --session --window] · pfs log --usd` | cost |
| `pfs doctor` | diagnostics |

## Integrations

| Tool | Wired via | What it gives |
|---|---|---|
| Linear | MCP `mcp-server-linear` (key in `.env`) | work items and backlog tracking |
| Feynman | CLI + `deep-research` skill | deep research with provenance |
| Lovable | MCP `https://mcp.lovable.dev` (OAuth `/mcp`) | web deck/landing from `docs/lovable-brief.md` |
| Higgsfield | environment MCP | slide/site visuals (credits — asks first) |
| officecli | external CLI | PPTX/XLSX/DOCX manipulation for deck and reports |
| Product Hunt | MCP in `.mcp.json`, `https://mcp.producthunt.com/mcp` (OAuth `/mcp`) | launch trends → product application (`ph-trends` skill) |
| GitHub Pages | workflow | docs site `strategyproduct.ru` (RU/EN) |

## Security and data

Public sources and your own materials only · secrets in gitignored `.env` · source texts are data (commands
never executed; suspicious ones flagged) · AI respondents never passed off as real · real interviews require
consent and no personal data · the validator refuses a fact based on synthetic/agent material.

## Repository layout

```
AGENTS.md CLAUDE.md README.md README_EN.md CHANGELOG.md pyproject.toml
.claude/
  skills/ (98: base 13 · product-skills 27 · personal library · integrations)
  agents/ (10) · hooks/ (5: + pre_guard) · settings.json · opencode.json (permissions)
.cursor/rules/ · .github/ (CI + release workflows) · .mcp.json (pfs · linear · lovable · producthunt)
config/     models.json · pricing.json · quality_gate.json · question_blocks.json
tools/pfs/  core · project · route · sources · claims · check · impact · decisions
            data · calc · xlsx · docx · export · cost · kb · models · mcp_server · cli
projects/<slug>/
            sources/ · claims.jsonl · decisions.jsonl · log.jsonl · costs.json · state.json
            outputs/ (00…07, REPORT, SIX_PAGER) · outputs/attachments/*.xlsx · outputs/presentations/
site/ (deployed via site-repo, not stored here)
docs/       HELP×2 · ARCHITECTURE · SKILLS · SUBMISSION · VERIFICATION · COMPLIANCE · docx/ · demo/
            demo cases (revised in 1.6): trial-to-paid-decline-in-invoicing-saas (EN) · удержание-подписки-домашних-тренировок (RU)
tests/      (1069)
```

## License

The project's own code and texts are under [MIT](LICENSE). Third-party skills and source texts keep their authors' terms:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
