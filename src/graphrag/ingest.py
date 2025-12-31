from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any
import math

from .config import DEFAULT_SETTINGS
from .index import add_entity, add_relation, build_graph, graph_to_data, save_index
from .llm import embed_texts, extract_entities_relations
from .resolve import normalize_name, resolve_entities


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
WORD_RE = re.compile(r"\b\w+\b")


def list_markdown_files(notes_dir: Path) -> list[Path]:
    return sorted([p for p in notes_dir.rglob("*.md") if p.is_file()])


def filter_files(files: list[Path], include: list[str] | None) -> list[Path]:
    if not include:
        return files
    include_set = {name.strip() for name in include if name.strip()}
    return [p for p in files if p.name in include_set]


def split_sections(text: str) -> list[dict[str, Any]]:
    lines = text.splitlines()
    sections: list[dict[str, Any]] = []
    heading_stack: list[str] = []
    current_lines: list[str] = []

    def flush_section():
        if not current_lines:
            return
        section_text = "\n".join(current_lines).strip()
        if section_text:
            sections.append({"heading": " / ".join(heading_stack), "text": section_text})

    for line in lines:
        match = HEADING_RE.match(line)
        if match:
            flush_section()
            hashes, title = match.groups()
            level = len(hashes)
            heading_stack[:] = heading_stack[: level - 1]
            heading_stack.append(title.strip())
            current_lines = []
        else:
            current_lines.append(line)

    flush_section()
    if not sections:
        sections.append({"heading": "", "text": text.strip()})
    return sections


def split_long_text(text: str, max_chars: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + max_chars)
        chunks.append(text[start:end].strip())
        start = end
    return [c for c in chunks if c]


def chunk_section(text: str, max_chars: int) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    buffer = ""
    for para in paragraphs:
        if not buffer:
            buffer = para
            continue

        candidate = f"{buffer}\n\n{para}"
        if len(candidate) <= max_chars:
            buffer = candidate
        else:
            chunks.extend(split_long_text(buffer, max_chars))
            buffer = para

    if buffer:
        chunks.extend(split_long_text(buffer, max_chars))
    return chunks


def build_index(
    notes_dir: Path,
    out_path: Path,
    max_chars: int,
    include_files: list[str] | None = None,
) -> dict[str, Any]:
    files = filter_files(list_markdown_files(notes_dir), include_files)
    graph = build_graph()
    chunks: list[dict[str, Any]] = []
    raw_entity_names: list[str] = []

    for file_path in files:
        raw = file_path.read_text(encoding="utf-8", errors="ignore")
        sections = split_sections(raw)
        for sec_idx, section in enumerate(sections):
            chunk_texts = chunk_section(section["text"], max_chars)
            for chunk_idx, chunk_text in enumerate(chunk_texts):
                chunk_id = f"{file_path.name}:{sec_idx}:{chunk_idx}"
                payload_text = (
                    f"{section['heading']}\n{chunk_text}" if section["heading"] else chunk_text
                )
                extraction = extract_entities_relations(payload_text)

                raw_entities = []
                for entity in extraction.get("entities", []):
                    name = str(entity.get("name", "")).strip()
                    etype = str(entity.get("type", "")).strip() or None
                    if name:
                        raw_entities.append({"name": name, "type": etype})
                        raw_entity_names.append(name)

                raw_relations = []
                for rel in extraction.get("relations", []):
                    source = str(rel.get("source", "")).strip()
                    target = str(rel.get("target", "")).strip()
                    relation = str(rel.get("relation", "")).strip()
                    supported = bool(rel.get("supported", True))
                    if source and target and relation:
                        raw_relations.append(
                            {
                                "source": source,
                                "relation": relation,
                                "target": target,
                                "supported": supported,
                            }
                        )

                chunks.append(
                    {
                        "id": chunk_id,
                        "text": chunk_text,
                        "meta": {
                            "file": file_path.name,
                            "heading": section["heading"],
                            "section_index": sec_idx,
                            "chunk_index": chunk_idx,
                        },
                        "raw_entities": raw_entities,
                        "raw_relations": raw_relations,
                    }
                )

    resolution = resolve_entities(raw_entity_names)
    alias_map = resolution["alias_map"]

    for chunk in chunks:
        entities: list[str] = []
        for entity in chunk.get("raw_entities", []):
            name = str(entity.get("name", "")).strip()
            etype = entity.get("type")
            canonical = alias_map.get(normalize_name(name), name)
            clean = add_entity(graph, canonical, etype, chunk["id"])
            if clean:
                entities.append(clean)

        relations = chunk.get("raw_relations", [])
        for rel in relations:
            if DEFAULT_SETTINGS.validate_relations and not rel.get("supported", True):
                continue
            source = alias_map.get(normalize_name(rel["source"]), rel["source"])
            target = alias_map.get(normalize_name(rel["target"]), rel["target"])
            relation = rel["relation"]
            source_clean = add_entity(graph, source, None, chunk["id"])
            target_clean = add_entity(graph, target, None, chunk["id"])
            if source_clean and target_clean:
                add_relation(graph, source_clean, relation, target_clean, chunk["id"])

        chunk["entities"] = sorted(set(entities))

    texts_for_embed = [c["text"] for c in chunks]
    embeddings = embed_texts(texts_for_embed)

    payload = {
        "created_at": datetime.utcnow().isoformat() + "Z",
        "settings": {
            "notes_dir": str(notes_dir),
            "embed_model": DEFAULT_SETTINGS.embed_model,
            "chat_model": DEFAULT_SETTINGS.chat_model,
            "chunk_max_chars": max_chars,
        },
        "chunks": chunks,
        "embeddings": embeddings,
        "graph": graph_to_data(graph),
        "alias_map": alias_map,
    }

    save_index(out_path, payload)
    return payload


def estimate_index(notes_dir: Path, max_chars: int) -> dict[str, int]:
    files = list_markdown_files(notes_dir)
    total_sections = 0
    total_chunks = 0
    total_words = 0
    total_chars = 0

    for file_path in files:
        raw = file_path.read_text(encoding="utf-8", errors="ignore")
        sections = split_sections(raw)
        total_sections += len(sections)
        for section in sections:
            chunk_texts = chunk_section(section["text"], max_chars)
            total_chunks += len(chunk_texts)
            for chunk in chunk_texts:
                total_chars += len(chunk)
                total_words += len(WORD_RE.findall(chunk))

    est_tokens = int(total_words * 1.3)
    embed_calls = math.ceil(est_tokens / 300_000) if est_tokens else 0

    return {
        "files": len(files),
        "sections": total_sections,
        "chunks": total_chunks,
        "words": total_words,
        "chars": total_chars,
        "est_tokens": est_tokens,
        "est_extraction_calls": total_chunks,
        "est_embedding_calls": embed_calls,
    }
