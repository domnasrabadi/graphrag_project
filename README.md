# GraphRAG Notes Bot

CLI-only GraphRAG over markdown notes in `notes/`.

## Structure

- `src/graphrag/config.py`: defaults for models, chunking, and retrieval.
- `src/graphrag/llm.py`: OpenAI SDK wrappers for embeddings, extraction, and answering.
- `src/graphrag/ingest.py`: read notes, chunk, extract entities/relations, build graph, embed, save index.
- `src/graphrag/index.py`: graph utilities, cosine similarity, index save/load.
- `src/graphrag/qa.py`: query pipeline that fuses vector + graph context.
- `src/graphrag/cli.py`: CLI entrypoints for ingest/query.

## Data flow

1. Ingest: `notes/*.md` -> section split by headings -> chunk -> LLM extraction -> graph + chunk metadata -> embeddings -> `data/index.json`.
2. Query: question -> embedding -> top vector hits -> LLM entity extraction -> graph neighborhood -> merge + re-rank -> context -> answer.

## Setup

```sh
uv venv
uv pip install -e .
```

Create `.env` with:

```
OPENAI_API_KEY=... 
```

## Fresh clone checklist

1. Clone repo and enter it.
2. Install deps:
   ```sh
   uv venv
   uv pip install -e .
   ```
3. Add API key:
   - Create `.env` in repo root with `OPENAI_API_KEY=...`
4. Add notes:
   - Put markdown files in `notes/` (headings/sections recommended).
5. Pick models/config:
   - Defaults in `src/graphrag/config.py`:
     - `chat_model` (default `gpt-4.1-nano`)
     - `embed_model` (default `text-embedding-3-small`)
     - `chunk_max_chars`, `top_k`, `graph_hops`
   - Or override via CLI flags where available.
6. Build index:
   ```sh
   uv run graphrag ingest
   ```
7. Query:
   ```sh
   uv run graphrag query "your question" --show-sources
   ```

## Build index

```sh
uv run graphrag ingest
```

Limit to specific notes:

```sh
uv run graphrag ingest --include "note1.md" "note2.md"
```

## Estimate calls

```sh
uv run graphrag estimate
```

## Ask questions

```sh
uv run graphrag query "What are common failure modes for multi-agent systems?"
```

Show sources:

```sh
uv run graphrag query "..." --show-sources
```

## Visualize graph

```sh
uv run graphrag visualize
```
