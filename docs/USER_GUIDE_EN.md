# User Guide — Product Factory Strategist

> For the product lead who makes decisions with the agent. Version 1.5.0.
> Administrators: [ADMIN_GUIDE_EN.md](ADMIN_GUIDE_EN.md) · maintenance: [SUPPORT_EN.md](SUPPORT_EN.md) ·
> Русская версия: [USER_GUIDE_RU.md](USER_GUIDE_RU.md).

[![Video: an agent run in Claude Code](../assets/video-en-poster.jpg)](https://youtu.be/hSKOalYlPNY)

**Video overview (4 minutes):** a real run in Claude Code, from the request to the six-pager —
[watch in English](https://youtu.be/hSKOalYlPNY) ·
[смотреть на русском](https://youtu.be/zHs_QFyU0k4).

## 1. What the agent does

You bring a vague question: "why is retention falling", "who should buy the new service", "what do we tell
our audience". The agent runs the research and returns a package you can check: the situation, three or more
genuinely different options, product and communication strategies, a validation plan and a six-pager for the
committee in the 6 Pager Gate 1 form.

How it differs from a plain chat:

- **Every number has a source.** Sources get an `S###` number, claims get a `C###` number with a kind
  (fact, hypothesis, forecast, assumption, inference) and an evidence grade A–D. A number without a tag is a
  defect, and `pfs check` catches it.
- **An inference is never stored as a fact.** The tool refuses a fact based on synthetic interviews or on the
  agent's own conclusion.
- **Strong objections to every option.** The red-team subagent attacks the recommendation before you choose.
- **You make the decisions.** The agent stops at four points only: the brief, the choice of option,
  the decision and the final package.
- **State lives in files.** After a break, open a new chat in the same folder and the agent resumes the same step.

## Version 1.5.1 demo runs

To see what the agent produces before your own run, open two real runs (7 December 2026, Claude Code, autopilot mode; the documents were rechecked and revised on 31 December, numbers below are from the new version):

- **Trial-to-paid decline in invoicing SaaS** (EN): `pfs use trial-to-paid-decline-in-invoicing-saas` —
  [six-pager PDF](https://strategyproduct.ru/assets/docs/invoicing/SIX_PAGER.pdf) · [report](https://strategyproduct.ru/assets/docs/invoicing/REPORT.docx); 17 sources, 49 active claims, automatic check 98/100.
- **Home-workout subscription retention** (RU, with an English six-pager): `pfs use удержание-подписки-домашних-тренировок` —
  [six-pager PDF (EN)](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER_EN.pdf) · [RU](https://strategyproduct.ru/assets/docs/fitness/SIX_PAGER.pdf) · [report](https://strategyproduct.ru/assets/docs/fitness/REPORT.docx);
  16 sources, 60 active claims, automatic check 98/100.

The step-by-step walkthrough of all 12 steps is at [strategyproduct.ru/en/demo.html](https://strategyproduct.ru/en/demo.html);
every file and register is in the [materials](https://strategyproduct.ru/en/materials.html).

## 2. Installation (5 minutes)

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
./scripts/install.sh --lang en   # pulls the knowledge base and the site, installs pfs, runs pfs doctor
```

The knowledge base is a public repository and is downloaded during install
(see [ADMIN_GUIDE_EN.md](ADMIN_GUIDE_EN.md), section 2). PDF versions of the reports need LibreOffice
(`brew install --cask libreoffice` on macOS); without it you still get Markdown, DOCX and Excel.

## 3. Running in Claude Code or OpenCode

```bash
cd product-factory-strategist-agent
claude          # Claude Code (recommended)
opencode        # or OpenCode
```

The environment loads the instructions (`CLAUDE.md`/`AGENTS.md`), 98 skills, 10 subagents, the hooks and the
`pfs-strategist` MCP server. Cursor, Codex, Windsurf and Copilot open the folder as a project and read `AGENTS.md`.

Describe the task in plain words. For an English project say so, or create it with `pfs new --lang en`:

> An online tutor booking service. Over six months the share of students who book again fell from 46% to 31%.
> Why, and what should we do in 2027?

You can also call the skill directly: `/strategist <task>`.

## 4. Talking to the agent

Every reply starts with a line `Step N/12 · step · what was done · what is next`.

| You write | What happens |
|---|---|
| "Continue" | the agent works until the next stop point |
| "Stop" | pause; the state is saved |
| "Refine the task: …" | the brief is rebuilt and the affected documents are redone |
| "Rewrite section X" | only that section changes; your manual edits are kept |
| "Build the six-pager" | the committee document: Executive Summary, Press Release, FAQ 1–6 |
| "Make a presentation" | a 16:9 deck from the six-pager |
| "Check the commitments" | monitoring mode: deadlines and decision reviews |

At a pause the agent asks at most three questions, each with options and a recommendation (listed first).
Answer in words or with `pfs answer "<option>"`.

## 5. The twelve steps

| # | Step | Output | Who decides |
|---|---|---|---|
| 1 | intake — brief | `00_brief.md` | **you confirm the brief** |
| 2 | sources | `sources/S###.md` | agent |
| 3 | research | `01_research_plan.md`, calculations, claims | agent |
| 4 | discovery — segments, JTBD | "Segments" section | agent |
| 5 | situation — what we know and what we don't | `02_situation.md` | agent |
| 6 | options and red team | `03_options.md` | agent |
| 7 | choice | answer in `state.json` | **you choose** |
| 8 | strategy — product and communication | `04_product_strategy.md`, `05_comms_strategy.md` | agent |
| 9 | validation plan | `06_validation_plan.md` | agent |
| 10 | review — quality check | `07_quality_review.md` | agent and an independent assessor |
| 11 | decision | `decisions.jsonl` | **you approve** |
| 12 | monitoring — after the decision | updates | only on your command |

After step 11 the agent runs `pfs finish` itself and sends one message with links to every artefact.

## 6. What you get at the end

`pfs finish` builds the package in `projects/<slug>/outputs/`:

| File | What it is |
|---|---|
| `SIX_PAGER.md/.docx/.pdf` | committee document in the 6 Pager Gate 1 form (RU) |
| `SIX_PAGER_EN.md/.docx/.pdf` | the same in English once written; an empty skeleton is not part of the pack |
| `REPORT.md/.docx` | full report with appendices: claims register, sources, decisions, cost |
| `attachments/*.xlsx` | Excel: unit economics, growth model, cohorts, market |
| `deck.html` | 16:9 presentation from the six-pager |
| `00…07_*.md` | working documents per step |

**Six-pager Gate 1.** Header (project, front person, gate, review date), readiness traffic light,
Executive Summary, Press Release, FAQ 1–6, the template tables, an Output/Input forecast by year,
Blocking Risk marks and a GATE2 date 60–120 days out. The `pfs check --six-pager` linter checks structure,
tables, arithmetic and language. Earlier forms: `pfs export --six-pager --format memo` (GOST 7.32 memo)
and `--format faq`.

Finished packages are in the [Reports](https://strategyproduct.ru/en/#reports) section of the site.

## 7. Reading the evidence

- `[C012]` in the text → `pfs claim list` shows the claim, its kind, grade and source.
- `pfs impact C012` — what changes if the claim turns out wrong.
- `pfs gap list` — an honest list of what the agent does not know.
- A conclusion is never stronger than its weakest critical input.

## 8. FAQ

| Symptom | What to do |
|---|---|
| The agent asks too much | answer "accept the recommendation" and it moves on |
| A different market or segment is needed | "refine the task: …" at any step |
| No PDF in the package | install LibreOffice and run `pfs finish` again |
| A number without a tag | `pfs check` shows the line; ask the agent to find a source or mark it as an assumption |
| Stakeholder meetings were not held | the agent writes exactly that in FAQ 3 with a date; it never invents names |
| New data after the decision | "check the commitments" or `pfs decision due` |
