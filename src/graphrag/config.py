from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    notes_dir: Path = Path("notes")
    data_dir: Path = Path("data")
    chat_model: str = "gpt-4.1-nano"
    embed_model: str = "text-embedding-3-small"
    chunk_max_chars: int = 1200
    top_k: int = 6
    graph_hops: int = 1
    entity_similarity_threshold: float = 0.86
    validate_relations: bool = True


DEFAULT_SETTINGS = Settings()
