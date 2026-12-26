# Kalam

Kalam is a harness for writing down **what** needs to be done. It does not decide **how** it gets done. Implementation is handed to third-party runners and agents (for example OpenCode or Higgsfield), and Kalam benchmarks them against the same idea.

> Status: early design. The format, schema, and validator are not finished. Expect breaking changes.

## What Kalam does

- Captures an idea as a structured file, in one **ontology** (for example a screenplay series or a product requirements document).
- Helps the author enrich the idea. The assistant knows the ontology and asks for the detail it needs.
- Keeps every version of an idea. Versions are immutable and can branch, like git.
- Hands an idea version to a runner, records each run, and lets you compare runners on the same input.

## Core ideas

- **Idea** is the first-class record. One file, one ontology.
- **Idea version** is immutable. Its identity is a hash of the normalized file. Any content change creates a new version.
- **Implementation** is a run of a runner against one idea version. Runs are kept until you delete them.
- **Missing data is explicit.** Each field is marked as provided, missing, or not applicable. Runners decide what to do with gaps: proceed, or ask for more.
- **Disk is the source of truth.** Ideas are plain files in a Kalam folder. Git works on them as-is.

## Repository layout (planned)

```
kalam/
├── packages/
│   ├── engine/     # parsing, validation, hashing. No UI dependencies.
│   ├── cli/        # command-line interface, imports engine
│   ├── core/       # web app core
│   └── desktop/    # Electron wrapper around core
└── README.md
```

Only `engine` and `cli` are needed first. The rest will be added once the engine is stable.

## Project configuration

A project using Kalam has a `kalam.yml` at its root. It names the Kalam folder where ideas live.

```yaml
# kalam.yml (illustrative, format not final)
folder: kalam
```

## Getting started

Not available yet. Nothing is published.

## Contributing

Kalam is open source and the design is still moving. Before opening a large change, open an issue to discuss the approach. Keep pull requests small and tied to one requirement.

## Open questions

- Where a branch's parent pointer sits relative to the version hash.
- How required fields behave when the author skips them.
- The first ontology to ship.

## License

MIT. See [LICENSE](LICENSE).
