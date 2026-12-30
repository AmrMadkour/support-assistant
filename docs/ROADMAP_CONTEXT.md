# ROADMAP_CONTEXT.md: the bigger picture

## The roadmap (source)
Phases, items, hours and current progress live only in the roadmap PDF; read it directly when needed:
`~/Amr/CareerRoadMap/AI-Engineer/AI Engineer Roadmap Zero to Hero*.pdf` (outside this repo; the file name may change slightly). Its "Current status" section at the top says what is done and what is next.
This file only holds what the PDF does not say. Do not copy phases or progress here.

## The big goal
Amr is a senior software engineer (C#/.NET). His goal: within a few months become strong in **AI engineering / generative AI** (more than just using Claude Code for tasks), build a **portfolio of AI engineering work**, and stay a strong senior software engineer.

## How he is following it
- He follows the **AI Engineer Roadmap** (the PDF above) and also a **Software Engineer Refresh List** (not written yet).
- He starts with the **Python track**: one focus at a time, skipping basics he already knows.
- This project is where he **applies** what he studied. It is roadmap item **1.15** (Phase 1 project).

## Where this project fits
- The Support Assistant backend is a **small picture** inside the **big picture**: the foundation of one portfolio project that should **grow through the later roadmap phases**.
- That is why the structure must stay clean and parts swappable (see "Design note" in `ARCHITECTURE.md`).
- **Do not build anything for later phases now.** No LLM, no extra features. Phase 1 only.
- Notes and examples (Pydantic, async, FastAPI) also go in a GitHub repo that becomes part of the roadmap.

## How he learns (this explains the rules in CLAUDE.md)
- He learns by **understanding concepts**, not by retyping examples.
- In projects he **writes the code himself**. The assistant is only a navigator and reviewer.
- He wants the **"why"** behind everything and pushes back on explanations that do not make sense.
- He likes short answers in small steps, with approval before moving on, and C# comparisons.

## How this project may grow (ideas only, nothing to build now)
- Phase 4: LLM fallback when no keyword rule matches (swap behind `ChatService`).
- Phase 4 and later: escalation. Keep the conversation history, so a `question` ticket the bot could not help with can become a `complaint` (needs chat memory and a way to change a ticket's type). In Phase 1 each message is handled alone and the type is fixed at creation.
- Phases 5 and 6: answers from shop FAQ/policy documents via RAG.
- Phase 7: ticket actions as tools (create ticket, check status).
- Phase 12: evals and guardrails on the chat. Phase 14: Docker, CI, cloud deploy.
