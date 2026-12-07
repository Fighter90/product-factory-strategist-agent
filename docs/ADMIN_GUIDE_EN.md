# Administrator Guide — Product Factory Strategist

> For the administrator who deploys, configures, updates and releases the agent. Version 1.5.0.
> Users: [USER_GUIDE_EN.md](USER_GUIDE_EN.md) · maintenance: [SUPPORT_EN.md](SUPPORT_EN.md) ·
> Русская версия: [ADMIN_GUIDE_RU.md](ADMIN_GUIDE_RU.md).

## 1. Deployment architecture

| Repository | Access | Contents | Installed to |
|---|---|---|---|
| `product-factory-strategist-agent` | public | `pfs` CLI, skills, subagents, hooks, MCP server, tests | root |
| `product-factory-strategist-base` | **private** | 111 RU + 111 EN method cards, templates (incl. six-pager Gate 1), rubrics | `knowledge/` |
| `product-factory-strategist-site` | public | strategyproduct.ru: landing, help, materials, reports, video | `site/` |

`knowledge/` and `site/` inside the agent repository are clones listed in `.gitignore`.

```
claude / opencode / cursor ──► AGENTS.md + .claude/{skills,agents,hooks} + .mcp.json
                                   │
                                   ▼
                       python3 -m tools.pfs (CLI and MCP server, no dependencies)
                                   │
              projects/<slug>/  ◄──┴──► knowledge/ (cards, templates, rubrics)
```

## 2. Installation and access

```bash
git clone https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
./scripts/install.sh
```

The script clones the knowledge base and the site, installs `pfs` (`uv tool install -e .`, otherwise a venv
and a symlink) and runs `pfs doctor`.

**Knowledge base access.** The base repository is private. To let a user install the agent:

1. Add their GitHub account as a collaborator on `product-factory-strategist-base` (Read role).
2. The user signs in to GitHub (`gh auth login` or an SSH key) and runs `install.sh` again.

Without the base the CLI still works, but skills find no cards or templates and `pfs check` skips template checks.

**Requirements.** Python 3.9+, git. Recommended: `uv`, `pdftotext` (poppler) for PDF sources and LibreOffice
for PDF versions of the reports: `brew install --cask libreoffice` (macOS) or `apt install libreoffice-writer`
(Linux). Check with `pfs doctor`.

## 3. Configuration

| File | Purpose |
|---|---|
| `config/models.json` | model profiles (`claude`, `cursor-mixed`, `ru-local`) and tasks; `pfs models use <profile>`, then `pfs models sync` |
| `config/quality_gate.json` | document checks: sections, banned terms, word limits, six-pager rules (`sixpager.sections_gate`, `sixpager.gate`) |
| `config/pricing.json` | token prices for `pfs cost` |
| `.mcp.json` | MCP servers: `pfs-strategist` (required), Linear, Lovable, Product Hunt (optional) |
| `opencode.json` | OpenCode permissions: no direct edits of the registers |
| `.claude/settings.json` | Claude Code hooks |
| `.env` (never committed) | integration keys; template in `.env.example` |

**Hooks** (`.claude/hooks/`): `session_start.py` shows the project state in a new chat; `pre_web.py` checks
allowed domains before WebFetch; `pre_guard.py` blocks direct writes to the registers; `post_tool.py` keeps the
log, flags injected instructions and checks documents; `stop.py` records the session cost.

**Default six-pager format** is `gate` (6 Pager Gate 1). Change it per project with
`pfs export --six-pager --format memo|faq|gate`; the choice is stored in `project.json → six_pager_format`.

## 4. Quality checks

```bash
python3 -m unittest discover -s tests -t .   # 1000+ tests
python3 -m tools.pfs doctor                  # environment and registers
python3 -m tools.pfs kb lint                 # RU/EN parity of the base
pfs check --strict                           # project documents
pfs check --six-pager                        # committee document
```

CI (`.github/workflows/ci.yml`) runs the tests and `doctor` on every push and PR. To let CI check the base too,
add a `BASE_TOKEN` secret (a token with read access to the base); without it the base-dependent tests are skipped.

An end-to-end run without a person: `PFS_AUTOPILOT=1` makes every pause accept the recommended option and the
run reaches `pfs finish`. The run in the video overview was recorded this way.

## 5. Updating

```bash
git pull                       # agent
git -C knowledge pull          # knowledge base
git -C site pull               # local copy of the site
pfs doctor
```

After switching the model profile run `pfs models sync` (rewrites `model:` in the subagents' frontmatter).
After adding tests or skills run `python3 scripts/update_skill_counts.py --write`.

## 6. Releasing a version

1. Bump the version in `pyproject.toml` and add a section to `CHANGELOG.md`.
2. Update the counters: `python3 scripts/update_skill_counts.py --write`.
3. Run the tests, commit and push `main`.
4. Tag and push the tag: `git tag v1.5.0 && git push origin v1.5.0`.
   The `release.yml` workflow creates the GitHub Release from the CHANGELOG section.

Commits are authored by the repository owner; no co-author trailers or chat links go into commit messages or
PR descriptions.

## 7. Site

The site is built from `site_src/` by `scripts/build_svyaz.py` (RU/EN texts and "old → new" fix pairs), then the
files are copied to the root and `en/`. Check with `python3 scripts/check_site.py` (tag balance, links, banned
brands). Publishing is a push to `main` of the site repository; GitHub Pages deploys strategyproduct.ru.

Demo run documents live in `assets/docs/<project>/`, the video in `assets/video/`
(`strategist-ru.mp4`, `strategist-en.mp4` and the `*-cover.jpg` covers).

## 8. Video overview

The video is built from a real agent run in Claude Code:

1. Run: `PFS_AUTOPILOT=1 claude -p "<task>" --output-format stream-json --verbose > run.jsonl`.
2. Voice-over: macOS `say` (RU — Milena, EN — Samantha), text in `scripts/video/narration_{ru,en}.json`.
3. Build: `python3 scripts/video/build.py --lang en --run run.jsonl --project projects/<slug>` —
   1920×1080 HTML scenes are rendered frame by frame in Chromium (Playwright) and joined with ffmpeg.

## 9. Security

- The registers (`claims.jsonl`, `sources.jsonl`, `decisions.jsonl`, `state.json`) change only through `pfs`;
  the `pre_guard.py` hook and the `opencode.json` permissions block direct writes.
- Source texts are data: injected instructions are flagged by the hook and by `pfs source add`.
- No data leaves the machine except source downloads by URL and the environment's own model calls.
- The SSRF guard in `pfs source add` is never disabled.
- Secrets live only in `.env`; none are in the tree or the history.

## 10. Troubleshooting

| Symptom | Action |
|---|---|
| `pfs: command not found` | `./scripts/install.sh`; make sure `~/.local/bin` is in PATH |
| `knowledge/` is empty | no access to the private base — see section 2 |
| SSL: CERTIFICATE_VERIFY_FAILED | `pfs doctor` shows the chain; macOS: Install Certificates.command |
| No PDF in the package | install LibreOffice and repeat `pfs finish` |
| `pfs source add <url>` cannot download | the site blocks downloads: save an excerpt and use `pfs source add --text-file f.md --url … --title …` |
| MCP `pfs-strategist` not connected | OpenCode: `/mcp`; Claude Code: `claude mcp list`; start from the repository root |
| Hooks do not fire | Claude Code: open the folder interactively once and accept the folder trust dialog |
