# AGENTS.md

## Project overview
Build a personal GraphRAG-based LLM chatbot over the markdown notes in `notes/`. The system should ingest notes, build a graph of entities/relationships, and answer questions with context-rich, source-grounded responses and surfaced connections across notes.

## Key decisions (initial)
- Use `uv` for Python env and dependency management.
- Build a minimal, extensible GraphRAG pipeline: ingest -> parse -> entity/relationship extraction -> graph build -> retrieval -> LLM response.
- LLM provider: OpenAI API via `.env` key.
- Model: start with `gpt-4.1-nano`.
- Interface: CLI only.
- Notes size: small, up to ~20k words per note.
- Online ok; no privacy constraints.

## Interaction rules
- In all interactions and commit messages, be extremely concise and sacrifice grammar for concision.

## Planning rule
- At the end of each plan, include unresolved questions, if any. Keep questions extremely concise; sacrifice grammar for concision.

## Open questions
- Graph store: in-memory (networkx) vs Neo4j or other?
- Preferred embedding model?
- Desired answer format: snippets, bullet summary, or both?
