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
- Isolated nodes: many nodes have degree=0; they don't help graph hops but their chunks still help via vector search.
  - Option A: hide in visualization only; no retrieval impact.
  - Option B: prune degree=0 nodes; smaller graph, potential loss if entity needed for linking later.
  - Option C: add a second pass to infer links for isolated nodes; higher cost, risk of noisy edges.

## Additional backlog
- Hybrid search (embeddings + keyword).
- Gradio UI + citation formatting.
- Research SOTA GraphRAG practices/design.
