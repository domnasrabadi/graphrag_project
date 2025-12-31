from __future__ import annotations

from typing import Any

from .config import DEFAULT_SETTINGS
from .index import cosine_similarities
from .llm import embed_texts, resolve_entity_cluster


def normalize_name(name: str) -> str:
    return " ".join(name.strip().split()).lower()


def _cluster_names(names: list[str], embeddings: list[list[float]]) -> list[list[int]]:
    clusters: list[list[int]] = []
    for idx, _ in enumerate(names):
        assigned = False
        for cluster in clusters:
            rep = cluster[0]
            sim = cosine_similarities(embeddings[idx], [embeddings[rep]])[0]
            if sim >= DEFAULT_SETTINGS.entity_similarity_threshold:
                cluster.append(idx)
                assigned = True
                break
        if not assigned:
            clusters.append([idx])
    return clusters


def resolve_entities(names: list[str]) -> dict[str, Any]:
    unique = sorted({n.strip() for n in names if n.strip()})
    if not unique:
        return {"alias_map": {}, "canonicals": []}

    embeddings = embed_texts(unique)
    clusters = _cluster_names(unique, embeddings)

    alias_map: dict[str, str] = {}
    canonicals: list[str] = []

    for cluster in clusters:
        cluster_names = [unique[i] for i in cluster]
        if len(cluster_names) == 1:
            canonical = cluster_names[0]
            canonicals.append(canonical)
            alias_map[normalize_name(canonical)] = canonical
            continue

        decision = resolve_entity_cluster(cluster_names)
        if not decision.get("same"):
            for name in cluster_names:
                canonicals.append(name)
                alias_map[normalize_name(name)] = name
            continue

        canonical = str(decision.get("canonical", "")).strip() or cluster_names[0]
        canonicals.append(canonical)
        for alias in cluster_names:
            alias_map[normalize_name(alias)] = canonical

    return {"alias_map": alias_map, "canonicals": canonicals}
