# Kalam: A Meta Harness for Your Best Ideas

**Whitepaper, design stage. Status: early design, format and validator not final.**

## Abstract

Ideas move faster than execution. A product, a screenplay, a song, or a research project starts as an idea, and the idea is then rewritten inside the tools that build it. Each tool keeps its own version of the work, so the original intent is lost or buried in prompts, configs, and chat logs. Kalam is a harness for the idea itself. It captures what needs to be done in a structured, versioned file. It does not decide how that work gets done. Execution is handed to runners, which can be coding agents, generation services, or Kalam's own minimal runtime. Because the idea is immutable and separate from every runner, runners can be swapped, compared, and discarded without losing the idea.

## 1. The problem

Most current agent and generation tools combine three things in one place: the intent, the instructions to the model, and the execution. When the tool changes, the intent is trapped in the old tool's format. When the author wants to try a second runner, they rewrite the idea for that runner. Three problems follow:

1. **Lock-in.** The idea is expressed in one runner's dialect and cannot move cleanly.
2. **Drift.** Each rewrite changes the idea a little, and no one can say which version was the original.
3. **No fair comparison.** Two runners cannot be judged on the same input if the input differs between them.

Kalam's position is that the idea should be the first-class record, and everything else should be replaceable.

## 2. Design principles

- **The idea is the first-class citizen.** It is a structured file that can be refined down to fine detail.
- **What, not how.** An idea states the outcome and its constraints. It does not state the tool, model, or steps.
- **Immutable versions.** An idea version is never edited in place. Its identity is a hash of its normalized content. Any change creates a new version, and versions can branch, as in git.
- **Missing data is explicit.** Every field is marked as provided, missing, or not applicable. Silence is not allowed to look like intent.
- **Disposable bodies.** The execution layer (runners, providers, the Kalam UI) can be replaced without changing the idea.
- **Disk is the source of truth.** Ideas are plain files in a Kalam folder. Git works on them as they are.

## 3. Core concepts

**Ontology.** A set of rules for one kind of work: for example, a screenplay series or a product requirements document. An ontology defines the fields, their types, and what counts as complete. The assistant uses the ontology to ask for the detail it needs. One idea file uses one ontology.

**Idea.** The first-class record. One file, one ontology, one identity over time.

**Idea version.** An immutable snapshot of an idea. Its hash is its identity. Branching creates a new idea lineage from an existing version.

**Runner.** Any executor that takes an idea version and produces an output. Runners include third-party coding agents, media generators, and Kalam's own runtime. A runner receives the idea and decides how to proceed on gaps: act on what is given, or ask for more.

**Implementation.** One run of one runner against one idea version. Runs are recorded and kept until the user deletes them.

**Benchmark.** A comparison of several implementations of the same idea version, so that runners are judged on identical input.

## 4. Architecture (planned)

```
kalam/
├── packages/
│   ├── engine/     parsing, validation, hashing. No UI dependencies.
│   ├── cli/        command-line interface. Imports engine.
│   ├── core/       web app core.
│   └── desktop/    Electron wrapper around core.
```

The engine is the single source of validation. The CLI, the web app, and the runners all depend on it, so there is one definition of a valid idea. The Electron wrapper stays thin. Only `engine` and `cli` are needed first. The rest follow once the engine is stable.

**Project configuration.** A project has a `kalam.yml` at its root. It names the Kalam folder where ideas live. The name is configurable, so the folder does not have to be called `kalam`.

## 5. The idea file (illustrative)

The format follows the seed v0 spec in `spec/seed-v0.md` on branch `feat/seed-v0`. That spec is the only hand-written document in the project. Every other Kalam spec is meant to be written in this format. Field names below are illustrative. The ontology defines the real ones.

```json
{
  "schema": "kalam/0",
  "id": "KLM-PRD-001",
  "ontology": "prd",
  "title": "Onboarding redesign for first-week retention",
  "version": "sha256:<hex>",
  "parent": null,
  "fields": {
    "problem": { "state": "provided", "value": "New users drop off before completing setup." },
    "target_user": { "state": "provided", "value": "Individual users signing up on mobile." },
    "success_metric": { "state": "missing" },
    "constraints": { "state": "not_applicable" }
  }
}
```

A runner that receives this file knows that the success metric is missing. It can proceed with a stated assumption, or it can ask for the metric. Either way, the gap is visible in the record.

## 6. Workflow

1. **Capture.** The author creates an idea in an ontology. The assistant asks for missing fields.
2. **Refine.** Each change produces a new immutable version. Earlier versions remain.
3. **Hand off.** The author sends a version to one or more runners.
4. **Record.** Each run is stored with its runner, version, and output.
5. **Compare.** Runs of the same version are compared. The idea does not change during comparison.
6. **Iterate.** If the idea is changed, it becomes a new version, and the cycle repeats.

## 7. Relation to existing work

Kalam is not the first project to separate specification from execution. The research and industry work below addresses adjacent problems, and Kalam's claim should be read against them.

- **Meta-Harness** (Lee et al., arXiv 2603.28052). An outer-loop system that searches over harness code for LLM applications, using execution traces as feedback. It optimizes the harness, not the idea.
- **Anthropic's meta-harness.** An orchestration layer that separates the model ("brain") from sandboxes and tools ("hands"). It is an execution architecture, not an idea format.
- **AlphaDiana** (arXiv 2610.20675). A measurement system that separates benchmark, agent, environment, and scorer. Its benchmark "specifies what problem is to be solved, not how it should be solved," which is close to Kalam's principle.
- **HER-Bench** (arXiv 2612.09903). A builder writes an executor harness from a specification, then evolves it on a development set.

Kalam's narrower claim is this: a spec-first, ontology-aware idea format with immutable versions, explicit missing data, and runner comparison on identical input, for creative and product work as well as code. Whether the format is useful at that scope is the open question this paper does not answer yet.

## 8. Limits and open questions

- **Expressiveness.** Some ideas will not fit a fixed ontology. The format needs an escape path that keeps versioning intact.
- **Fair comparison.** Runners differ in how they read the same idea. Benchmark design must control for this, or the comparison measures the runner's reading as much as its output.
- **Ontology authorship.** Who writes ontologies, and how they are versioned and shared, is undecided.
- **Open decisions from seed v0.** Whether `parent` is included in the version hash, whether the artifact stays JSON or moves to YAML, and whether required fields may be `missing`. The seed spec lists these as blockers for schema v1.
- **Scope.** Ontology-aware assistance, a validator, and runner benchmarking are three products. The plan is to prove the engine and CLI first.
- **Claims of novelty.** This paper does not claim that the what-versus-how separation is new. Its contribution is the combination above, and the evidence for it has yet to be produced.

## 9. Status

- `main` contains a README, an MIT license, and the design statement.
- Branch `feat/seed-v0` contains the seed v0 spec (`spec/seed-v0.md`), an engine package (`packages/engine/kalam_seed`) with a validator and canonical hash, and tests. It is not merged to `main`.
- The CLI, the web core, the desktop wrapper, and runners are not implemented.
- No benchmark results exist. Any claim about performance is a future claim, not a current one.

## 10. Conclusion

Capability is becoming cheap. Intent is not. Kalam treats the idea as the durable asset and everything else as replaceable. If that holds, an idea should survive a change of runner, a change of tool, and a change of body, and it should stay the same file, with a history of how it changed.
