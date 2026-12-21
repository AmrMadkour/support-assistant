# PROJECT.md: Support Assistant backend

## What it is
A small backend for the customer support of an online shop. Python + FastAPI. **Backend only**: no frontend, no database (in-memory storage). Target: about 5 hours, a working prototype.

## What it is NOT
It is **not** an AI agent and has **no LLM**. The chat is a simple **rule-based chatbot**: keyword -> static answer. This is on purpose: this phase is about Python fundamentals.

## The story
1. A customer writes in the **chat**: "What are your opening hours?" -> a rule matches -> static answer.
2. The customer writes: "My order arrived broken" -> no rule matches -> chat **creates a ticket** by itself (type `complaint`, because of the word "broken").
3. A support agent picks the ticket (`in_progress`) and then closes it.
4. Closing a **complaint** sends a **webhook** (httpx) to another system (e.g. CRM or Slack).

## Decisions already made
- **No match in chat -> chat creates the ticket itself.** So `ChatService` depends on `TicketService` (like constructor DI in C#).
- **Ticket type:** `question` or `complaint`. Chat sets it from complaint words ("broken", "late", "refund", ...). `POST /tickets` receives it in the request body.
- **Status:** `open`, `in_progress`, `closed`, `cancelled`. (`on_hold` was dropped to keep it simple.)
- **Transitions:**
  ```
  open        -> in_progress, cancelled
  in_progress -> closed, cancelled
  closed      -> (final)
  cancelled   -> (final)
  ```
  A ticket cannot go from `open` straight to `closed`.
- **Webhook:** only when a `complaint` becomes `closed`. Never for `question`, never for `cancelled`. Final statuses mean it cannot fire twice.
- **Storage:** in-memory dict, in a repository class.
- **Schemas are the DTOs.** No separate domain model and no mapping layer at this size.

## Requirements this project must practise
Type hints, Pydantic (request/response schemas), FastAPI with routers/schemas/services/config, async/await, httpx, error handling and logging, Pydantic Settings (`.env`), pytest with httpx mocked, uv + git + README.

## Tooling notes
- `uv` manages `.venv` and `pyproject.toml` (like `.csproj` + NuGet). Run: `uv run uvicorn app.main:app --reload`.
- If a `requirements.txt` is wanted, generate it: `uv export --no-hashes -o requirements.txt`. Do not edit it by hand.
- Amr uses VS Code with the Interactive Window (`ipykernel`) to try code quickly.
