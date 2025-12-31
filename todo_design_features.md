# TODO Design Features

## Open design questions
- Ontology mapping: minimal vs typed schema.
- Granularity: coarse vs fine.
- Ontology quality eval: human review vs LLM judge vs downstream QA.
- Extraction prompt detail: minimal vs constrained schema.
- Few-shot examples: needed or not.
- Human-in-the-loop: where to insert reviews.
- Entity resolution: normalize vs embed+LLM vs hybrid.
- False merge prevention strategy.
- Evidence validation: rules vs LLM vs hybrid.
- Post-processing: canonicalization depth.
- Alias resolution + duplicate merge policy.
- Contradiction checks: needed or not.
- HITL feedback loop: how to operationalize approvals.

## Additional backlog
- Hybrid search (embeddings + keyword).
- Gradio UI + citation formatting.
- Research SOTA GraphRAG practices/design.
