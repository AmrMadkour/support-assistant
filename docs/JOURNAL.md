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

### 1h. First commit (done)
- **What:** first local commit on `main` (19 files). Checked: `.env`, `.venv/`, `.DS_Store` not tracked.
- **Commands:** `git add .`, `git status` (check what is staged before committing), `git commit -m "Set up project with uv, folders and settings template"`
- **Why commit before GitHub:** git works locally first (`.git/` was created by `uv init`); GitHub is only a remote copy we push to.
- **What `uv.lock` is:** exact versions (plus hashes) of all 52 installed packages, incl. indirect ones. `pyproject.toml` holds ranges (`>=`); the lock makes every machine and CI install the same. Never edited by hand; goes into git. Like `packages.lock.json` / `package-lock.json`.
- **Notes:** the commit first used the global (work) email. Fixed for this repo only: `git config user.email "<personal email>"` (no `--global`), then `git commit --amend --reset-author --no-edit` (safe because nothing was pushed). The email in commits becomes public on GitHub; GitHub's noreply address avoids that.

### 1i. Create the GitHub repo and push (done)
- **What:** public repo https://github.com/AmrMadkour/support-assistant on the personal account; `main` pushed and tracking `origin/main`.
- **Command:** `gh repo create AmrMadkour/support-assistant --public --source=. --remote=origin --push`, then `git remote -v` to check.
- **Why:** remote backup, and the repo is part of the portfolio (roadmap: every project on GitHub with a README).
- **Notes:** the `gh` account is also a member of the SkillsTown GitHub org, so the owner is written explicitly (`AmrMadkour/...`) to make sure it is created on the personal account. Work repos are on Azure DevOps and are not touched by `gh`. New personal repos start with the global (work) email again; set `user.email` per repo (or a per-folder `includeIf` in the global git config).

## Step 2: Config, logging, main

### 2a. `app/config.py` with Pydantic Settings (done)
- **What:** one `Settings(BaseSettings)` class with a typed field per `.env` key, plus one module-level instance `settings = Settings()` that other files import (`from app.config import settings`).
- **Why:** settings are read, converted and validated **once at startup**; a missing or bad value stops the app right away with a clear error instead of failing later in a webhook call. One place to add or rename a setting. Like `IOptions<T>` bound from appsettings, registered once.
- **How it works:** field `webhook_url` is filled from `WEBHOOK_URL` (case ignored). Real environment variables win over `.env` (that is how test/prod give their values).
- **`model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")`:** `BaseSettings` reads only real env vars by default; this line makes it also read `.env` (like `AddJsonFile(...)`). `model_config` is a reserved Pydantic name for class configuration, not a setting. Proven: without it, a clean terminal gives 3x `Field required`.
- **Types chosen:**
  - `HttpUrl` (from `pydantic`): rejects `hello` at startup ("Input should be a valid URL"). Like `Uri` / `[Url]` instead of `string`.
  - `int` for the timeout: `"5"` becomes `5`.
  - `Literal["DEBUG", "INFO", "WARNING", "ERROR"]` (from `typing`): only those exact values; `DEBUGE` is rejected. Like an `enum` instead of a `string`.
- **Python syntax learned (mistakes fixed on the way):**
  - Names are case-sensitive (`BaseSettings`, not `basesetting`); classes are PascalCase.
  - No `{ }`, no commas between fields: a block starts with `:` and its lines are indented 4 spaces; the first line without indent ends the block. So `settings = Settings()` must have no indent (inside the class, `Settings` does not exist yet -> `NameError`).
  - Fields are only declared (`name: type`), never read by hand; each field once (`log_level: log_level` points the field at itself -> "not fully defined").
  - PEP 8: 2 blank lines around top-level classes, spaces around `=`, no whitespace-only lines, newline at end of file. VS Code "Toggle Render Whitespace" shows stray spaces.
- **Reading a traceback:** bottom line first (error type + message), then the frame in **your** file (`app/config.py, line N`); skip frames inside `.venv/.../site-packages/` (library internals). For a `SyntaxError`, also check the line before.
- **Tools:**
  - Run: `uv run python -m app.config` (module form; use it once files import from `app`) or `uv run app/config.py`. No output = loaded fine.
  - Try values: `uv run python -c "from app.config import settings; print(settings)"`.
  - Comment a line: `#` or `Cmd + /`.
  - Autocomplete and red underlines: Pylance, after **Python: Select Interpreter** -> `./.venv`; new VS Code terminals then activate `.venv` (`which python` to check). `uv run` never needs activation.
- **Gotcha:** VS Code loads `.env` into terminals (`python.terminal.useEnvFile` in `.vscode/settings.json`) and into the Interactive Window kernel (`python.envFile`, default). Inside VS Code the values always exist, so "does it read `.env`" can only be tested in a clean terminal (`env -u WEBHOOK_URL -u WEBHOOK_TIMEOUT_SECONDS -u LOG_LEVEL uv run ...`). The setting only affects newly opened terminals. `.vscode/` is now in `.gitignore`.
- **Do not leave `print(settings)` in `config.py`:** it runs on every import and prints the settings (URLs, later secrets) on every start.
- **`pydantic` added directly** (`uv add pydantic`): it was already installed through `fastapi` and `pydantic-settings` (see `uv tree`), but our code imports it (`HttpUrl`), so it is listed directly. Rule: if your code imports a package, list it in `pyproject.toml`. Like adding a direct `PackageReference` instead of relying on a transitive one.

### 2b. Logging setup (done, in `app/main.py` for now)
- **What:** `logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")`, then `logger = logging.getLogger(__name__)` and `logger.info(...)`. Output: `2026-12-26 07:00:37,446 INFO __main__: hello python`.
- **Why:** see what happens (ticket events, webhook success/failure) without a debugger. Roadmap item 1.7 (logging).
- **How it maps to .NET:** `basicConfig` once at startup = `builder.Logging.AddConsole().SetMinimumLevel(...)`; `getLogger(__name__)` per file = `ILogger<T>` (the name shows which module logged); `logger.info("Ticket %s closed", id)` = `LogInformation("Ticket {Id} closed", id)`.
- **Notes:**
  - `logging` is standard library: `import logging`, nothing to install.
  - Logs go to the console (stderr), not a file. Backends log to the console and let the environment (Docker, Azure, App Insights) collect them.
  - The level is a minimum: `DEBUG < INFO < WARNING < ERROR`. `DEBUG` shows info lines too; `WARNING` hides them.
  - `basicConfig` takes settings (`level=`, `format=`), not a message.
  - Use `logger.info`, not `logging.info`: the latter uses the global root logger (`INFO:root:...`) and loses the module name.
  - The logger name is `__main__` when a file is started directly (`-m`); under uvicorn it will be `app.main`.
  - **Imports are always the full path from the project root** (`from app.config import settings`), and the app is always run from the root (`uv run python -m app.main`, later `uv run uvicorn app.main:app`). `from config import ...` only works when started from inside `app/` (Run button / Interactive Window), and then `.env` is not found either.
  - Import order (PEP 8): standard library, blank line, packages, blank line, our own code.

### 2c. `app/main.py` becomes the FastAPI app (done)
- **What:** logging setup and the startup log line moved to the top level of `main.py`; `app = FastAPI(title="Support Assistant")`; `main()` and `if __name__ == "__main__":` removed.
- **Command:** `uv run uvicorn app.main:app --reload`, then http://127.0.0.1:8000/docs. `Ctrl + C` stops it.
- **Why no `main()`:** uvicorn does not call a function; it **imports** `app/main.py` and serves the object named `app` (`app.main:app` = file `app/main.py`, object `app`). So startup code must run at import time, at the top level. `main.py` = `Program.cs`; uvicorn = `app.Run()` + Kestrel.
- **Swagger:** FastAPI generates the OpenAPI spec from routes and Pydantic schemas (`/openapi.json`) and serves Swagger UI at `/docs` and ReDoc at `/redoc`. No extra package (unlike Swashbuckle). Empty (`"paths": {}`) until endpoints exist.
- **FastAPI vs httpx:** FastAPI is the **server** side (receives our endpoints' calls, like ASP.NET Core controllers); httpx is the **client** side (we call the webhook, like `HttpClient`).
- **Notes:** `--reload` restarts on every save (like `dotnet watch`). Moving code out of a function means removing its indentation too (`IndentationError: unexpected indent`). Under uvicorn the logger name is `app.main`.

### Step 2 closed (2026-12-26)
- Committed and pushed: `Add settings, logging and FastAPI app`.
- New working agreements: Claude may commit/push after Amr's OK each time, with **no Claude attribution** in commit messages (the first pushed Step 2 commit has a `Co-Authored-By: Claude` line, which is why GitHub lists Claude as a contributor; left as is). Pure syntax mistakes: Claude writes the corrected lines in chat, Amr pastes them.

## Step 3: Schemas

### 3a. Ticket enums (done)
- **What:** `TicketType` (`question`, `complaint`) and `TicketStatus` (`open`, `in_progress`, `closed`, `cancelled`) in `app/schemas/ticket.py`, both `StrEnum`.
- **Why:** only valid values get in (no `"Closed"` / `"done"` breaking the transition rules later); Swagger shows them as a dropdown.
- **C# comparison:** like `enum TicketStatus`, but the JSON carries the string (`"in_progress"`), not a number. A `StrEnum` member **is** its string: `TicketStatus.IN_PROGRESS == "in_progress"` is `True`.
- **Notes:** member names UPPER_CASE, values lowercase; 2 truly empty lines between top-level classes.

### 3b. Ticket request/response schemas (done)
- **What:** `TicketCreate` (`message`, `type`), `TicketStatusUpdate` (`status`), `TicketResponse` (`id`, `message`, `type`, `status`, `created_at`), all `BaseModel`.
- **Why separate schemas:** the client must not send `id` or `status` (server sets the id; every new ticket starts `open`; otherwise a client could create an already-`closed` ticket and skip the rules). Like `CreateTicketRequest` vs `TicketDto` in C#.
- **Decision:** 5 fields only; no customer email for now (nothing uses it, personal data, easy to add later). Recorded in `PLAN.md` "Decisions made".
- **Validation on `message`:** `model_config = ConfigDict(str_strip_whitespace=True)` trims strings before validation, and `Field(min_length=1)` rejects empty text. Result: `""` and `"   "` rejected (422 later), `"  broken  "` stored as `"broken"`. Like `[Required]` + `[MinLength(1)]` with a trim first. `TicketResponse` does not need it (built from already-validated data).
- **Tested:** bad type `"bug"` rejected; extra fields sent by the client (`status`, `id`) are **ignored** by Pydantic by default, so they cannot be set.
- **Notes (syntax):** `from datetime import datetime` imports the class (`import datetime` would need `datetime.datetime`); a field always needs a type (`created_at:` alone is a `SyntaxError`); 4-space indent, space after `:`.

### 3c. Chat schemas (done)
- **What:** `app/schemas/chat.py`: `ChatRequest` (`message`, same strip + `min_length=1` rule as `TicketCreate`) and `ChatResponse` (`reply: str`, `ticket_id: int | None = None`).
- **Decision:** the chat response returns the new ticket's id when the chat created one (`None` when a rule answered), so the caller (and tests) can refer to it. Recorded in `PLAN.md`.
- **Why `int | None = None`:** `int | None` = "a number or nothing" (like `int?` in C#); `= None` makes the field optional. Without a default Pydantic still **requires** the field even if `None` is allowed (`ticket_id: int` gave `Field required` for a rule answer).
