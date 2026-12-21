# ARCHITECTURE.md

## Flow
```
router -> service -> repository
(HTTP)    (rules)    (storage)
```
`schemas` are the data passed between layers. Routers never touch storage directly.

## Folder tree
```
support-assistant/
├── app/
│   ├── main.py                    # like Program.cs
│   ├── config.py                  # like appsettings (Pydantic Settings, reads .env)
│   ├── routers/                   # like Controllers
│   │   ├── chat.py
│   │   └── tickets.py
│   ├── schemas/                   # like DTOs (Pydantic)
│   │   ├── chat.py
│   │   └── ticket.py
│   ├── services/                  # business logic
│   │   ├── chat_service.py        # keyword rules, creates ticket on no match
│   │   ├── ticket_service.py      # status transition rules
│   │   └── webhook_service.py     # httpx call, kept separate so it is easy to mock
│   └── repositories/
│       └── ticket_repository.py   # in-memory dict
├── tests/
├── .env                           # real settings, NOT in git
├── .env.example                   # setting names, no real values, in git
├── .gitignore                     # must include .env and .venv/
├── pyproject.toml                 # like .csproj
└── README.md
```
Each folder in `app/` has an empty `__init__.py`. `main.py` is inside `app/` (FastAPI convention); root holds project files.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | `/chat` | message in, reply out (rule answer, or "ticket created") |
| POST | `/tickets` | create a ticket |
| GET | `/tickets` | list all |
| GET | `/tickets/{id}` | get one |
| PATCH | `/tickets/{id}/status` | change status (validated by transition rules) |

## How each requirement is covered
- **Type hints + Pydantic:** all functions typed; schemas for every request/response.
- **FastAPI + structure:** routers / schemas / services / repositories / config.
- **async/await:** route handlers and the webhook call are `async`.
- **httpx:** `WebhookService` posts to the webhook URL from settings.
- **Error handling + logging:** `HTTPException` for not found and invalid transition; log ticket events and webhook success/failure.
- **Pydantic Settings:** webhook URL, timeout, log level, etc. from `.env`.
- **pytest + mock httpx:** test transitions, chat fallback, and "webhook only for closed complaints" with httpx mocked.
- **uv + git + README:** see `PLAN.md` steps 1 and 10.

## Design note (why the layers matter)
This project is the base for later phases. Keep `ChatService` replaceable (rules today, maybe something smarter later) and the repository replaceable (dict today, maybe a database later) without changing routers.
