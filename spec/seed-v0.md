# Kalam seed v0

Hand-written. Frozen. Every other Kalam spec is written in this format, and this document is the only one not produced by Kalam itself.

## Idea file

An idea file is one JSON object.

```json
{
  "schema": "kalam/0",
  "id": "KLM-PRD-001",
  "ontology": "prd",
  "title": "string",
  "version": "sha256:<hex>",
  "parent": null,
  "fields": {
    "<field-name>": { "state": "provided", "value": "..." }
  }
}
```

## Rules

1. `schema` must equal `"kalam/0"`.
2. `id` matches `^KLM-[A-Z]+-[0-9]{3,}$`. IDs are stable and never reused.
3. `ontology` is a short uppercase-free slug, one of the ontologies the engine knows. v0 knows only `prd`.
4. Every field entry has a `state`, one of:
   - `provided`: has a `value`, which must be a non-empty string.
   - `missing`: the author has not supplied it. No `value` key.
   - `not_applicable`: the author has said it does not apply. No `value` key.
5. A field with no entry at all is invalid. Every field the ontology defines must appear, even if `missing`.
6. `version` is `sha256:` plus the hash of the canonical form of the file with the `version` key removed.
7. `parent` is `null` or the `version` string of the version this one was forked from.

## Canonical form

Used only for hashing.

- UTF-8 JSON, keys sorted at every level, no insignificant whitespace (`separators=(",", ":")`), `ensure_ascii=False`.
- The `version` key is removed before serializing.
- The `parent` key is included in the hash. (Decision recorded in the PR for review. See Open decisions.)

## Open decisions (must be resolved by Swapnil before schema v1)

- Whether `parent` should be excluded from the hash.
- Artifact format long term: JSON is used here. YAML may replace it.
- Whether required fields can be `missing` at all. v0 allows it, since runners decide what to do with gaps.
