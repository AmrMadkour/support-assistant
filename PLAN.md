# PLAN.md

About 5 hours total. One step at a time. Tick a step only after Amr approves the review.

Status: **Step 1 done (2026-12-21). Step 2 done (2026-12-26). Step 3 done (2026-12-28). Step 4 done (2026-12-30). Step 5 done (2026-12-30). Step 6 done (2027-01-01). Step 7 is next.** Details per part in `docs/JOURNAL.md`.

- [x] **1. Setup (20 min)**: `uv init --no-package`, `git`, dependencies, folders from the tree in `docs/ARCHITECTURE.md`, `.gitignore` (must include `.env` and `.venv/`), `.env.example`, push to GitHub. Also: `uv add --dev ipykernel` for the VS Code Interactive Window.
- [x] **2. Config, logging, main (30 min)**: `config.py` with Pydantic Settings (reads `.env`), logging setup, `main.py` that creates the app.
- [x] **3. Schemas (30 min)**: Pydantic models for tickets and chat (requests and responses). The client must not send `id` or `status`.
- [x] **4. Ticket repository (20 min)**: in-memory dict, create / get / list / update.
- [x] **5. Ticket service (40 min)**: status transition rules, "complaint closed -> webhook" logic.
- [x] **6. Tickets router + error handling (40 min)**: 5 endpoints, proper HTTP errors (e.g. not found, invalid transition).
- [ ] **7. Chat (40 min)**: rules, `ChatService` (uses the ticket service when no rule matches), router.
- [ ] **8. Webhook with httpx (30 min)**: `webhook_service.py`, async, handle failures and timeouts, log them.
- [ ] **9. Tests (45 min)**: fill the gaps (each layer already has its own tests): pytest-asyncio, mock httpx. Cover valid and invalid transitions, chat fallback creating a ticket, webhook only for closed complaints.
- [ ] **10. README (15 min)**: final check (the README is kept up to date during every step): what it is, how to run, how to test, endpoints, `.env` settings.

## Decisions made
- 2026-12-28: Ticket fields: `message`, `type` (client sends) + `id`, `status`, `created_at` (server sets). No customer email for now (no behaviour uses it; personal data; easy to add later).
- 2026-12-28: Chat response returns `reply` plus `ticket_id` (the new ticket's id when the chat created one, otherwise `None`).
- 2026-12-30: Tests are written per layer while building it (starting with the repository in step 4), not all in step 9. Step 9 fills the gaps (webhook mock, full flows).
- 2026-12-30: Ticket service errors: custom exceptions `TicketNotFoundError` (router returns **404**) and `InvalidStatusTransitionError` (router returns **409 Conflict**: the request is valid but conflicts with the ticket's state; 422 stays for a malformed body). Transition rules stored as `dict[TicketStatus, set[TicketStatus]]`; same-to-same is not allowed.
- 2026-12-30: Webhook only when a `complaint` becomes `closed` (kept as in `docs/PROJECT.md`).

## Open decisions (decide with Amr when we reach them)
- If the webhook call fails, should closing the ticket still succeed? (Decide in step 8, when the httpx call exists.)
- The list of complaint words and the chat rules/answers (Amr chooses).
