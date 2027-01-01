# Support Assistant

Backend for the customer support of an online shop (Python + FastAPI). A rule-based chat answers common questions and creates tickets when it cannot; support agents move tickets through their statuses, and closing a complaint sends a webhook.

> Work in progress (Phase 1 of an AI Engineer roadmap). Run, test and endpoint sections are added as they are built.

## Requirements
- [uv](https://docs.astral.sh/uv/) (installs the right Python version, 3.14, by itself)

## Setup
```bash
uv sync
```
Creates `.venv` and installs the exact package versions from `uv.lock`.

## Configuration
Settings are read from environment variables or a local `.env` file (never committed).
```bash
cp .env.example .env   # then fill in your own values
```

| Setting | Example | Meaning |
|---|---|---|
| `WEBHOOK_URL` | `https://example.com/webhook` | Where a closed complaint is sent |
| `WEBHOOK_TIMEOUT_SECONDS` | `5` | How long to wait for the webhook call |
| `LOG_LEVEL` | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

The app stops at startup with a clear error if a setting is missing or invalid.

## Run
From the project root:
```bash
uv run uvicorn app.main:app --reload
```
- API docs (Swagger UI): http://127.0.0.1:8000/docs
- `--reload` restarts the server when a file changes (development only). Stop with `Ctrl + C`.

## Endpoints
| Method | Path | What it does | Success | Errors |
|---|---|---|---|---|
| `POST` | `/tickets` | create a ticket (`message`, `type`: `question` or `complaint`); starts `open` | 201 | 422 bad body |
| `GET` | `/tickets` | list all tickets | 200 | |
| `GET` | `/tickets/{id}` | get one ticket | 200 | 404 not found |
| `PATCH` | `/tickets/{id}/status` | change the status (`{"status": "..."}`) | 200 | 404 not found, 409 transition not allowed, 422 bad body |

Allowed status changes: `open` -> `in_progress` or `cancelled`; `in_progress` -> `closed` or `cancelled`. `closed` and `cancelled` are final.
Tickets are kept in memory, so they are lost when the app restarts.

## Test
From the project root:
```bash
uv run pytest        # run all tests
uv run pytest -v     # list every test by name
```
Tests live in `tests/`; pytest finds files and functions that start with `test_`.
