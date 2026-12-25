# Design decisions and roadmap

## Problem

Project teams can solve a problem once, but repeat it in another repository because the useful lesson is hidden in logs or discussions. A long summary is rarely actionable; it often mixes facts and guesses. The reusable unit should explain a decision with conditions and evidence, not record every turn.

The idea of retaining experience across projects was inspired by [Project Cairn](https://github.com/iBlinkQ/project-cairn), an MIT-licensed project knowledge skill. Experience Distiller is an independent implementation: it uses explicit evidence cards and local CLI validation instead of reproducing Cairn's project-state directory, provider adapters or lifecycle. No Cairn code or templates are bundled.

## V1 workflow

```mermaid
flowchart TD
  A[Specific project decision or mistake] --> B[Collect authorized evidence]
  B --> C{Supported conclusion?}
  C -->|No| D[Candidate: record unknowns]
  C -->|Yes| E[Scoped JSON card]
  E --> F[Local structure and privacy tripwires]
  F --> G[Human review preview]
  G -->|Approved for local destination| H[Exclusive Markdown export]
  H --> I[Search from another project]
  I --> J[Recheck conditions and evidence]
  J -->|Conflicting evidence| D
```

AI supplies semantic judgment; the tool provides reproducible validation, output and retrieval. Human approval applies to the exact candidate and destination. Local Markdown files remain usable without this skill or an AI service.

## Practical distinctions

- Do not create empty project scaffolding or continuously scan a repository.
- Capture a single portable lesson rather than writing a log or global prompt.
- A test can verify a code behavior, but it does not automatically verify the user's production environment.
- Privacy checks are conservative and deliberately flag raw identifiers. Do not call them complete anonymization.
- Existing approved notes are never overwritten automatically, and no Git or web publishing happens in the CLI.

## Future work only after real use

- Try several independently verifiable cases (client configuration import, network routes, build failures), with the user's review.
- Measure whether the card helps a new agent reach a better decision without the original conversation.
- Add conflict detection, revision/version provenance or a provider adapter only if repeated use demonstrates the need. A Git repository adapter may support **private** review and separate explicitly approved public publication; no automatic syncing in V1.
- Assess whether a polished, interactive demo makes the evidence-to-lesson journey understandable. Keep the CLI useful even without the demo.
