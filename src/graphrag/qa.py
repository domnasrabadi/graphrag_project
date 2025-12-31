from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import DEFAULT_SETTINGS
from .index import (
    collect_chunks_for_entities,
    cosine_similarities,
    expand_entities,
    graph_from_data,
    load_index,
    normalize_entity_map,
)
from .llm import answer_with_context, embed_texts, extract_query_entities
from .resolve import normalize_name


def build_context(chunks: list[dict[str, Any]], chunk_ids: list[str]) -> str:
    lines: list[str] = []
    chunk_map = {c["id"]: c for c in chunks}
    for cid in chunk_ids:
        chunk = chunk_map.get(cid)
        if not chunk:
            continue
        meta = chunk.get("meta", {})
        heading = meta.get("heading", "")
        source = f"{meta.get('file', 'unknown')}: {heading}".strip()
        lines.append(f"[{cid}] {source}\n{chunk['text']}")
    return "\n\n".join(lines)


def query_index(
    index_path: Path,
    question: str,
    top_k: int | None = None,
    graph_hops: int | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    payload = load_index(index_path)
    chunks = payload.get("chunks", [])
    embeddings = payload.get("embeddings", [])
    graph = graph_from_data(payload.get("graph", {}))
    alias_map = payload.get("alias_map", {})

    query_embedding = embed_texts([question])[0]
    sims = cosine_similarities(query_embedding, embeddings)

    top_k = top_k or DEFAULT_SETTINGS.top_k
    graph_hops = graph_hops if graph_hops is not None else DEFAULT_SETTINGS.graph_hops

    ranked = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)
    vector_hits = [chunks[i]["id"] for i in ranked[: top_k * 2]]

    query_entities = extract_query_entities(question)
    name_map = normalize_entity_map(graph)
    matched = []
    for entity in query_entities:
        canonical = alias_map.get(normalize_name(entity))
        if canonical:
            matched.append(canonical)
            continue
        mapped = name_map.get(entity.lower())
        if mapped:
            matched.append(mapped)

    expanded = list(expand_entities(graph, matched, graph_hops))
    graph_chunk_ids = collect_chunks_for_entities(graph, expanded)

    scores: dict[str, float] = {chunks[i]["id"]: sims[i] for i in range(len(chunks))}
    for cid in graph_chunk_ids:
        scores[cid] = scores.get(cid, 0.0) + 0.15

    merged_ids = list({*vector_hits, *graph_chunk_ids})
    merged_ids.sort(key=lambda cid: scores.get(cid, 0.0), reverse=True)
    final_ids = merged_ids[:top_k]

    context = build_context(chunks, final_ids)
    answer = answer_with_context(question, context)

    used_chunks = [c for c in chunks if c["id"] in final_ids]
    return answer, used_chunks
