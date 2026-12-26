# Kalam: A Meta Harness for Your Best Ideas

**Whitepaper v0.2, design stage.** Authors: Swapnil Singh (Bodmash). Date: 2026-12-26.
Status: the seed v0 format and validator exist on branch `feat/seed-v0`, unmerged. The CLI, web core, desktop wrapper, and runners are not implemented. No benchmark results exist yet.

## Abstract

Execution is getting cheap. Intent is not. Today the idea behind a product, script, or research task lives inside the tool that executes it, in prompts, configs, and chat history, so each runner change forces a rewrite and each rewrite quietly changes the idea. Kalam separates the two. It stores an idea as a versioned, validated file in one ontology, with every gap marked explicitly. Runners receive an immutable idea version and return outputs, which are recorded against that version. This paper states the thesis, defines the seed v0 file format and its validation rules precisely, and proposes a benchmark protocol for comparing runners on identical input. The format is implemented in part. The benchmark is not.

## 1. Thesis

An idea should outlive its implementation. Three properties follow from that:

1. **Identity.** An idea version has a stable identity derived from its content, so two people can refer to the same idea without ambiguity.
2. **Immutability.** A version never changes. A change produces a new version that points to its parent. History is never rewritten.
3. **Replaceability.** Runners consume versions. A runner can be swapped without changing the idea, and two runners can be compared on the same version.

Kalam is a harness for the idea and nothing else. It does not decide how work is executed.

## 2. Positioning

Adjacent work addresses parts of this problem.

| Work | What it optimizes or separates | Where it stops, relative to Kalam |
|---|---|---|
| Meta-Harness (Lee et al., arXiv 2603.28052) | Searches over harness code for LLM applications, using execution traces | Optimizes the executor. There is no idea format. |
| Anthropic's meta-harness | Separates the model ("brain") from sandboxes and tools ("hands") | An execution architecture. The idea is not a first-class artifact. |
| AlphaDiana (arXiv 2610.20675) | Separates benchmark, agent, environment, and scorer | The benchmark specifies a problem, but there is no versioned, ontology-checked idea record. |
| HER-Bench (arXiv 2612.09903) | A builder writes an executor from a specification, then evolves it | The specification is written once. It is not versioned or validated as a record. |

Kalam's claim is narrower than "separating spec from execution." It is a versioned, validated, ontology-scoped idea format with explicit missing data, plus a protocol for comparing runners on identical versions. Whether that is useful beyond code is untested.

## 3. Specification: seed v0 (`kalam/0`)

This section is normative for seed v0. The reference implementation is `packages/engine/kalam_seed` on branch `feat/seed-v0`.

### 3.1 Idea file

An idea file is one JSON object with these top-level keys:

| Key | Type | Rule |
|---|---|---|
| `schema` | string | Must equal `"kalam/0"`. |
| `id` | string | Must match `^KLM-[A-Z]+-[0-9]{3,}$`. IDs are stable and never reused. |
| `ontology` | string | Must be a key in the ontology registry. Seed v0 registers only `prd`. |
| `title` | string | Non-empty after trimming whitespace. |
| `version` | string | `sha256:` followed by 64 lowercase hex characters. Must equal the canonical hash (3.3). |
| `parent` | string or null | `null`, or a `version` string of the version this one was derived from. |
| `fields` | object | Each key is a field name. Each value is a field entry (3.2). |

Unknown top-level keys are not defined by seed v0. Validators in this version do not check them.

### 3.2 Field entries and states

Each field entry is an object with a `state`:

- `provided`: must carry a `value` that is a non-empty string after trimming.
- `missing`: must not carry a `value`. The author has not supplied the field.
- `not_applicable`: must not carry a `value`. The author has stated the field does not apply.

Any other state is invalid.

### 3.3 Ontology requirements

Every field the ontology requires must appear in `fields`, even if its state is `missing`. A field that is absent is invalid, which is different from `missing`.

Seed v0 registry:

| Ontology | Required fields |
|---|---|
| `prd` | `problem`, `users`, `goals`, `non_goals`, `success_metrics` |

Field names in an idea file are not free text. They are the registry keys for that ontology.

### 3.4 Canonical form and version

The version is computed as follows.

1. Take the idea object and remove the `version` key. Keep all other keys, including `parent`.
2. Serialize as UTF-8 JSON, with object keys sorted at every level, separators `,` and `:` (no whitespace), and `ensure_ascii=False`.
3. Hash the bytes with SHA-256. Prefix the hex digest with `sha256:`.

Consequences, verified by the seed v0 test suite:

- Key order and whitespace do not change the version.
- Any change to content changes the version.
- Changing `parent` changes the version. This is a decision, not an oversight. An idea's version identifies both its content and its lineage.

### 3.5 Validation

A conforming validator returns a list of errors. An empty list means valid. The validator must check, in addition to the rules above:

- The `version` matches the canonical hash of the file (stale versions are rejected).
- `parent` is `null` or a valid version string.
- An unknown ontology is rejected.

### 3.6 Worked example

The following file passes seed v0 validation. Its `version` was computed by the reference canonical hash.

```json
{
  "schema": "kalam/0",
  "id": "KLM-PRD-002",
  "ontology": "prd",
  "title": "Onboarding redesign for first-week retention",
  "version": "sha256:baafbfad727e3072eba63bbab73cb015c51063fb8acfc54af949478990ad0573",
  "parent": null,
  "fields": {
    "problem": { "state": "provided", "value": "New users drop off before completing setup." },
    "users": { "state": "provided", "value": "Individual users signing up on mobile." },
    "goals": { "state": "provided", "value": "Raise the share of new users who finish setup in their first week." },
    "non_goals": { "state": "not_applicable" },
    "success_metrics": { "state": "missing" }
  }
}
```

A runner that receives this version knows that success metrics are missing. It can proceed on a stated assumption or ask for the metric. Either way, the gap is in the record.

### 3.7 Open decisions for schema v1

- Whether the artifact stays JSON or moves to YAML. Seed v0 uses JSON.
- Whether `missing` is allowed on required fields in v1. Seed v0 allows it.
- How ontologies are versioned and shared. Seed v0 hardcodes one.

## 4. Runner model

A runner is any executor that accepts one idea version and returns an output, with a record of what it did.

- **Input:** a validated idea version, unmodified.
- **Gap handling:** the runner must either proceed on stated assumptions or ask for the missing fields. Silently filling a gap is a conformance failure.
- **Output record:** runner identity, idea version hash, timestamp, and output reference. Runs are stored until deleted.

Runners may be third-party agents, media generators, or Kalam's own minimal runtime. The protocol does not depend on which.

## 5. Benchmark protocol (proposed, not implemented)

The core claim is that runners can be compared fairly on the same idea version. The protocol below defines how that comparison should work. It has not been run.

1. **Fix the input.** Select one idea version by its hash. No runner receives a modified copy.
2. **Fix the runners and their configuration.** Record runner name, version, model, and settings. Settings are part of the record.
3. **Run each runner** against the same version, with the same gap-handling rules. Record each output with its run record.
4. **Score.** Scoring criteria are defined per ontology before any run. For `prd`, criteria should cover coverage of each required field, consistency with `goals` and `non_goals`, and whether assumptions made for missing fields are stated. Scoring is blind to runner identity where the output allows it.
5. **Report.** Report every run, including failures, against the version hash. Results are valid only for that version.

Known confounds: runners differ in how they read the same idea. Scores should separate reading quality from output quality where possible. Repeated runs are needed because outputs vary.

## 6. Limits

- **Expressiveness.** Seed v0 has one ontology. Ideas that do not fit `prd` have no home yet.
- **Ontology authorship.** Who writes ontologies, and how they are versioned, is undecided.
- **Benchmark validity.** Section 5 is a protocol, not a result. Any claim about runner quality is future work.
- **Novelty.** This paper does not claim the separation of specification from execution is new. Its contribution is the combined format, versioning, and comparison protocol, and the evidence for it is not yet produced.

## 7. Status and roadmap

- Done: seed v0 spec and reference validator with tests (`feat/seed-v0`, unmerged).
- Next: resolve the open decisions in 3.7, merge seed v0, implement the `cli` package.
- Later: runner adapters, benchmark harness, web core, desktop wrapper.

## 8. Conclusion

If execution is cheap, the durable asset is the idea. Kalam makes that asset a versioned, validated file that survives a change of runner, tool, or body. The format is specified here and partly implemented. The claim that it improves outcomes is not yet tested, and this paper does not make it.
