# GraphRAG Design Questions (Dec 31)

## LLM extraction involvement
- How will the LLM be used to parse notes, what prompt shape will it use, and what structured output will it return?
  - Approach: per-chunk call with strict JSON schema: entities [{name,type}], relations [{source,relation,target}].
  - Tradeoff: concise prompt is cheap but noisier; richer schema costs more but improves consistency.

## Ontology + graph design
- How will we map the ontology (minimal free-form vs typed schema), and why?
  - Approach A: minimal schema for speed/flex; noisy edges.
  - Approach B: typed ontology with allowed relations; more precise, more curation.
- What entity/relation granularity is right for this notes corpus?
  - Coarse: fewer nodes, clearer; loses nuance.
  - Fine: richer insights; more noise and cost.
- How will we evaluate ontology quality (human review, LLM judge, downstream QA)?
  - Human spot-check: cheap, subjective.
  - LLM judge: scalable, adds cost/bias.
  - Downstream QA: pragmatic, indirect.

## Extraction prompt design
- How detailed must the extraction prompt be to get reliable entities/relations?
  - Minimal rules: faster, more variance.
  - Detailed constraints: steadier output, brittle.
- Do we need few-shot examples to stabilize output?
  - Few-shot helps consistency; higher token cost, domain drift risk.
- Will we use human-in-the-loop to approve or correct outputs?
  - HITL boosts precision; slower and manual.

## Entity resolution
- How will we deduplicate entity name variants (normalization, alias map, embeddings, LLM)?
  - Normalize + alias map: simple, misses synonyms.
  - Embedding clustering: better merges, risk false merges.
  - LLM canonicalization: semantic, higher cost.
- How will we avoid false merges while still resolving synonyms?
  - Hybrid: normalize first, embed+LLM only for ambiguous pairs.

## Evidence and validation
- How will we ensure evidence spans truly support each edge?
  - Store span ids; require same-paragraph co-occurrence.
  - LLM verify span->edge; adds cost.
- Will we verify edges with rules, LLM checks, or both?
  - Rules for low cost, LLM for high precision; combo best.

## Post-processing
- What canonicalization will we apply (case, punctuation, acronyms)?
  - Lowercase, trim, collapse whitespace, expand acronyms if known.
- How will we merge duplicates and resolve aliases?
  - Merge by similarity + type; keep alias map.
- Will we run contradiction checks across edges?
  - Optional LLM pass; expensive, only if needed.

## Human-in-the-loop
- Where does human review add the most value (low-confidence edges, alias merges)?
  - Review low-confidence edges and merge suggestions.
- How will approvals/rejections feed back into prompts or rules?
  - Use accept/reject to refine prompts or add allow/deny rules.
