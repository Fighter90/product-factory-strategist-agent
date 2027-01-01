# Installation & Testing — Strategist CLI (pfs)

Requirements: macOS/Linux, [uv](https://docs.astral.sh/uv/) **or** Python 3.9+. The CLI has no external
dependencies, only the standard library. Windows is not a target platform (source locking becomes a no-op there).

## Option 1 — uv (recommended)

```bash
git clone --depth 1 https://github.com/Fighter90/product-factory-strategist-agent.git
cd product-factory-strategist-agent
uv tool install -e .
```

The install is editable: `git pull` on `main` is enough to update it. To reinstall: `uv tool install -e . --force`.

## The three project repositories

`scripts/install.sh` automatically pulls all three project repositories and verifies the
result — pfs, the knowledge base and the site:

| Repository | Access | Pulled | Into |
|---|---|---|---|
| `product-factory-strategist-agent` | public | this code | current dir |
| `product-factory-strategist-base` | public | RU/EN knowledge maps, templates, rubrics | `knowledge/` |
| `product-factory-strategist-site` | public | strategyproduct.ru | `site/` |

- The base is a public repository: no GitHub access or login is needed, install.sh clones it itself.
- The agent does not need the site (about 70 MB): `./scripts/install.sh --no-site` skips it.
- Update materials after install: `cd knowledge && git pull`.
- `pfs doctor` checks for `knowledge/INDEX.md`; install.sh stops with a clear error when the base was not fetched.
- The agent repository CI clones the base from its public URL and runs `pfs kb lint`.

## Option 2 — install.sh (picks the way itself)

```bash
./scripts/install.sh --lang en   # English messages; Russian without the flag
```

With uv: `uv tool install -e .`. Without uv: a venv in `~/.pfs-venv` and a symlink
`~/.local/bin/pfs` (`~/.local/bin` must be in PATH).

## Option 3 — manual (PEP 668)

System Python (Homebrew, uv) refuses `pip install` into the global environment (PEP 668). Use a venv (option 2) or
`pip3 install --break-system-packages -e .` (at your own risk, not recommended).

## First commands

```bash
pfs new --lang en "<title>" "<request, word for word>"   # new project in English
pfs status                                 # where we stopped and what is next
pfs list                                   # list projects
pfs next                                   # "what to decide now": step, commitments, questions
pfs --project <slug> check --strict        # document quality gate
pfs finish                                 # the final package in one chain
pfs                                        # no arguments: cheat sheet (rc=0)
```

Projects live in `<repo>/projects` by default; `PFS_PROJECTS_DIR` overrides it.
Paths (knowledge, config) are resolved from the package location, so the current directory does not matter.

## Update

Editable installs (uv tool -e, pip -e): `git pull origin main` is enough.
Other installs: run `pip install .` or `uv tool install . --force` again.

## Uninstall

```bash
uv tool uninstall product-factory-strategist   # or: rm -r ~/.pfs-venv ~/.local/bin/pfs
```

## Testing

```bash
python3 -m unittest discover -s tests          # the whole suite, standard library only
python3 -m unittest tests.test_finish -v       # one file
pfs doctor                                     # install and environment: python, pypdf, knowledge base, registries
pfs --project <slug> check --strict            # document quality gate (errors → rc≠0)
./scripts/install.sh && pfs doctor             # check the installation
```

The tests install nothing and need no network: each file creates its own `PFS_PROJECTS_DIR` in a temporary directory.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `pfs: command not found` | not installed: run `./scripts/install.sh`; `~/.local/bin` is not in PATH: add `export PATH="$HOME/.local/bin:$PATH"` |
| `ModuleNotFoundError: No module named 'tools'` | `python3 -m tools.pfs` was run outside the repository without an install: install it (above) or run from the repository root |
| `error: externally-managed-environment` | PEP 668: use uv or a venv (options 1–2), not `pip` in the system environment |
| "Project 'X' not found" | wrong `PFS_PROJECTS_DIR` or another directory: `pfs list` shows what the CLI sees |
| ".task-board/lock exists" | another swarm instance is running; after a kill, delete the file |
| check: 9X/100 | warnings do not block; `--strict` blocks on errors only |
