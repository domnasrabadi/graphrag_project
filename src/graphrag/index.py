from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Iterable

import networkx as nx
import numpy as np


def build_graph() -> nx.DiGraph:
    return nx.DiGraph()


def _norm(name: str) -> str:
    return " ".join(name.strip().split()).lower()


def add_entity(graph: nx.DiGraph, name: str, etype: str | None, chunk_id: str) -> str:
    clean = " ".join(name.strip().split())
    if not clean:
        return ""

    if clean not in graph:
        graph.add_node(clean, type=etype or "unknown", chunks=[])

    chunks = set(graph.nodes[clean].get("chunks", []))
    chunks.add(chunk_id)
    graph.nodes[clean]["chunks"] = sorted(chunks)
    if etype:
        graph.nodes[clean]["type"] = etype
    return clean


def add_relation(
    graph: nx.DiGraph, source: str, relation: str, target: str, chunk_id: str
) -> None:
    if not source or not target:
        return
    graph.add_edge(source, target, relation=relation, chunk_id=chunk_id)


def graph_to_data(graph: nx.DiGraph) -> dict[str, Any]:
    return nx.node_link_data(graph)


def graph_from_data(data: dict[str, Any]) -> nx.DiGraph:
    return nx.node_link_graph(data, directed=True)


def save_index(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=True)


def load_index(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def cosine_similarities(query: Iterable[float], matrix: list[list[float]]) -> list[float]:
    q = np.array(list(query), dtype=np.float32)
    m = np.array(matrix, dtype=np.float32)
    if m.size == 0:
        return []

    q_norm = np.linalg.norm(q)
    if q_norm == 0:
        return [0.0 for _ in range(len(m))]

    m_norm = np.linalg.norm(m, axis=1)
    denom = m_norm * q_norm
    sims = np.dot(m, q) / np.where(denom == 0, 1.0, denom)
    return [float(s) if not math.isnan(s) else 0.0 for s in sims]


def expand_entities(graph: nx.DiGraph, seeds: list[str], hops: int) -> set[str]:
    if hops <= 0:
        return set(seeds)

    nodes = set(seeds)
    frontier = set(seeds)
    for _ in range(hops):
        new_nodes: set[str] = set()
        for node in frontier:
            new_nodes.update(graph.successors(node))
            new_nodes.update(graph.predecessors(node))
        new_nodes -= nodes
        nodes.update(new_nodes)
        frontier = new_nodes
        if not frontier:
            break
    return nodes


def normalize_entity_map(graph: nx.DiGraph) -> dict[str, str]:
    return {_norm(name): name for name in graph.nodes}


def collect_chunks_for_entities(graph: nx.DiGraph, entities: list[str]) -> set[str]:
    chunk_ids: set[str] = set()
    for entity in entities:
        if entity not in graph:
            continue
        chunks = graph.nodes[entity].get("chunks", [])
        chunk_ids.update(chunks)
    return chunk_ids
