# JOURNAL.md: what we built, step by step

A reference log of every step and part, written right after Amr confirms it.
Format per part: **What** (done), **Why**, **Commands/files**, **C# comparison** (when it helps), **Notes** (gotchas, decisions).

---

## Step 0: Project docs and setup of the way of working (2026-12-18/19)
- **What:** read the project docs; moved `PROJECT.md`, `ARCHITECTURE.md`, `ROADMAP_CONTEXT.md` into `docs/`; slimmed `ROADMAP_CONTEXT.md` to what the roadmap PDF does not say; added "Working agreements" to `CLAUDE.md`; created this journal.
- **Why:** one source per fact. The roadmap PDF is the source for phases and progress; copies drift apart.
- **Notes:** the roadmap PDF lives outside the repo: `~/Amr/CareerRoadMap/AI-Engineer/AI Engineer Roadmap Zero to Hero*.pdf`.

## Step 1: Setup

### 1a. Install uv (done)
- **What:** installed uv 0.14.0 with Homebrew.
- **Commands:** `brew install uv`, `uv --version`
- **Why uv instead of pip + venv:** one tool for Python version, virtual env, packages, lock file and running.
  - pip + venv: create and activate the env by hand, `pip install`, then `pip freeze > requirements.txt` by hand (easy to forget, mixes your packages with their dependencies, no dev/prod split, Python version not recorded, slower).
  - uv: `uv add <pkg>` installs and records it in `pyproject.toml` and locks exact versions in `uv.lock`; `uv add --dev` for dev-only; `.python-version` pins Python; `uv run` uses `.venv` without activating; `uv sync` rebuilds the env on a fresh clone.
- **C# comparison:** `pyproject.toml` = `.csproj`, `uv.lock` = `packages.lock.json`, `uv sync` = `dotnet restore`, `uv run` = `dotnet run`.
- **Notes:** packages still live per project in `.venv`; uv is the one command to install into it and run from it.

### 1b. Create the project with `uv init --no-package` (done)
- **What:** created the uv project in the existing folder; it also ran `git init`.
- **Command:** `uv init --no-package` (inside `support-assistant/`)
- **Why `--no-package`:** our backend is an app we run, not a library others install, so it needs no build setup.
- **Files created:** `pyproject.toml` (like `.csproj`; Python `>=3.14`, no dependencies yet), `.python-version` (`3.14`, like `global.json`), `.gitignore` (`.venv`, caches), `main.py` (hello sample), empty `README.md`, `.git/`.
- **Notes:** `.venv` is not created yet; uv makes it on the first `uv add`. The sample `main.py` is in the root but ours goes in `app/main.py`.

### 1c. Clean up after `uv init` (done)
- **What:** moved the sample `main.py` to `app/main.py` (the hello code is replaced in step 2); added `.env` and `.DS_Store` to `.gitignore`.
- **Why `.env` in `.gitignore`:** it will hold real settings (webhook URL, later secrets); secrets never go into git. Like keeping real `appsettings.Development.json` secrets out of the repo.
- **Why `.DS_Store`:** a hidden macOS Finder file (icon positions, view settings) that macOS recreates in every folder you open; noise in git. Like Visual Studio's `.vs/`: tool files, always ignored.
- **Notes:** Amr's global git ignore (`~/.config/git/ignore`) already ignores `.DS_Store`, but only on his machine; the project `.gitignore` covers everyone who clones. Checked with `git check-ignore -v`.

### 1d. Add the packages (done)
- **What:** added the runtime packages; uv created `.venv` (Python 3.14.8) and `uv.lock` (20 packages incl. indirect ones).
- **Command:** `uv add fastapi uvicorn httpx pydantic-settings`
- **Why each package:**
  - `fastapi`: the web framework (like ASP.NET Core). Brings `pydantic` with it.
  - `uvicorn`: the web server that listens on the port and hands requests to FastAPI (like Kestrel). In .NET both come in one box; in Python they are two packages.
  - `httpx`: async HTTP client for the webhook (like `HttpClient`).
  - `pydantic-settings`: `BaseSettings` reads env vars / `.env` into a typed class (like `IOptions<T>` bound from appsettings).
- **pydantic vs pydantic-settings:** `pydantic` = data models with validation (our schemas/DTOs); `pydantic-settings` = small add-on for config only. We need both; only the second is added by hand.
- **What is shared:** `pyproject.toml` (packages we chose, like `.csproj`/`package.json`) and `uv.lock` (exact versions) go into git. `.venv` stays local and ignored (like `bin/`/`obj/`); a teammate runs `uv sync` to rebuild it. No `requirements.txt` needed (only `uv export` it if a tool asks).

### 1e. Add the dev-only package (done)
- **What:** added `ipykernel` to the `dev` group (`[dependency-groups] dev` in `pyproject.toml`); `uv.lock` now has 52 packages.
- **Command:** `uv add --dev ipykernel`
- **Why:** it is only for trying code in the VS Code Interactive Window; the app never uses it, so it stays out of a production install (`uv sync --no-dev`). Like a NuGet package with `PrivateAssets="all"` (analyzers): needed while developing, never shipped.
- **Notes:** `pytest` and `pytest-asyncio` will go in the same `dev` group in step 9.

### 1f. Create the folders (done)
- **What:** `app/` with `routers/`, `schemas/`, `services/`, `repositories/`, each with an empty `__init__.py` (plus `app/__init__.py`); `tests/` with an empty `__init__.py`.
- **Why:** one folder per layer from `docs/ARCHITECTURE.md` (routers = Controllers, schemas = DTOs, services = business logic, repositories = storage), so code is split by responsibility from day one.
- **Why `__init__.py`:** marks a folder as a package so it can be imported (`from app.services.ticket_service import ...`, `uvicorn app.main:app`). Roughly what makes a folder an importable namespace in C#.
- **Notes (mistakes fixed on the way):** `__init__.py` belongs in `app/`, not the project root (the root is not a package). Git does not track empty folders, so `tests/` needs a file (`__init__.py`) to reach GitHub; it also helps pytest import tests cleanly.

### 1g. `.env` and `.env.example` (done)
- **What:** `.env` (real local values, ignored by git) and `.env.example` (same keys, safe example values, committed), both in the project root. Keys: `WEBHOOK_URL`, `WEBHOOK_TIMEOUT_SECONDS`, `LOG_LEVEL`.
- **Why two files:** `.env` never reaches git, so a fresh clone has no settings at all. `.env.example` is the committed list of settings: `cp .env.example .env`, fill in, run. It also tells whoever deploys which env vars to create. In .NET the committed `appsettings.json` plays this role; Python has no committed settings file, so `.env.example` fills that gap.
- **Why these keys:** the URL differs per environment (never hard-code it); the timeout has its unit in the name (no seconds/ms guessing); the log level changes without code changes.
- **Notes (mistakes fixed on the way):**
  - Location: the root, not `app/`; pydantic-settings looks for `.env` in the folder the app is started from.
  - No `.env.dev` / `.env.prd`: only `.env` is ignored, so those would be committed with real values. In Python, test/prod values come from the server's environment variables (deployment, Docker, cloud), not from files in the repo; `.env` is local only.
  - Format: exactly `KEY=value`, no spaces around `=` (breaks `source .env` in the shell), no empty placeholders (a timeout of `0` would fail every call if copied), newline at the end of the file.
  - VS Code nesting (`.env.example` shown under `.env`): `explorer.fileNesting.enabled` plus patterns in User Settings (JSON); display only, the files stay separate.
