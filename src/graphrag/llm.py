from __future__ import annotations

import json
import re
from typing import Any

from openai import OpenAI

from .config import DEFAULT_SETTINGS


def get_client() -> OpenAI:
    return OpenAI()


def embed_texts(texts: list[str], model: str | None = None) -> list[list[float]]:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.embed_model
    response = client.embeddings.create(model=use_model, input=texts)
    return [item.embedding for item in response.data]


def _extract_json_block(text: str) -> dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    if start == -1:
        raise ValueError("no json object in model output")

    depth = 0
    in_string = False
    escape = False
    for idx in range(start, len(text)):
        ch = text[idx]
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == "\"":
                in_string = False
            continue

        if ch == "\"":
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start : idx + 1])

    raise ValueError("no complete json object in model output")


def extract_entities_relations(text: str, model: str | None = None) -> dict[str, Any]:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Extract fine-grained entities and relations from the input text. "
        "Return JSON with keys: entities (list of {name, type}) and "
        "relations (list of {source, relation, target, supported}). "
        "Only use info in the text. Keep names short and specific. "
        "If none, return empty lists. Output only JSON."
    )

    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=f"Return JSON. {text}",
        text={"format": {"type": "json_object"}},
    )

    payload = _extract_json_block(response.output_text)
    payload.setdefault("entities", [])
    payload.setdefault("relations", [])
    return payload


def extract_query_entities(text: str, model: str | None = None) -> list[str]:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Extract key entities from the user question. "
        "Return JSON with key entities as list of strings. "
        "Use canonical names. Output only JSON."
    )

    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=f"Return JSON. {text}",
        text={"format": {"type": "json_object"}},
    )

    payload = _extract_json_block(response.output_text)
    entities = payload.get("entities", [])
    return [str(e).strip() for e in entities if str(e).strip()]


def resolve_entity_cluster(names: list[str], model: str | None = None) -> dict[str, Any]:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Decide if all names refer to the same entity or concept. "
        "If yes, return JSON {same: true, canonical: string, aliases: [strings]}. "
        "If no, return {same: false, canonical: \"\", aliases: []}. "
        "Output only JSON."
    )
    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=f"Return JSON. {json.dumps({'names': names})}",
        text={"format": {"type": "json_object"}},
    )
    payload = _extract_json_block(response.output_text)
    payload.setdefault("same", False)
    payload.setdefault("canonical", "")
    payload.setdefault("aliases", [])
    return payload


def validate_relation(
    text: str, source: str, relation: str, target: str, model: str | None = None
) -> bool:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Check if the evidence supports the relation. "
        "Return JSON {supported: true|false}. Output only JSON."
    )
    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=(
            "Return JSON. "
            + json.dumps(
                {
                    "evidence": text,
                    "relation": {"source": source, "relation": relation, "target": target},
                }
            )
        ),
        text={"format": {"type": "json_object"}},
    )
    payload = _extract_json_block(response.output_text)
    return bool(payload.get("supported", False))


def validate_relations_batch(
    text: str, relations: list[dict[str, str]], model: str | None = None
) -> list[bool]:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Check if the evidence supports each relation. "
        "Return JSON {supported: [true|false]} aligned to input order. "
        "Output only JSON."
    )
    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=(
            "Return JSON. "
            + json.dumps(
                {
                    "evidence": text,
                    "relations": relations,
                }
            )
        ),
        text={"format": {"type": "json_object"}},
    )
    payload = _extract_json_block(response.output_text)
    supported = payload.get("supported", [])
    return [bool(x) for x in supported] if isinstance(supported, list) else []


def answer_with_context(question: str, context: str, model: str | None = None) -> str:
    client = get_client()
    use_model = model or DEFAULT_SETTINGS.chat_model
    instructions = (
        "Answer the question using only the provided context. "
        "Cite sources inline using [source] tags from the context. "
        "If unsure, say so briefly."
    )

    response = client.responses.create(
        model=use_model,
        instructions=instructions,
        input=f"Context:\n{context}\n\nQuestion: {question}",
    )

    return response.output_text.strip()
