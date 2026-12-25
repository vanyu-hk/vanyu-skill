# Release checklist

Use this when a reusable skill is about to be shared. A failed item is a blocker or an explicitly documented limitation, not a reason to fabricate evidence.

| Gate | Evidence to collect |
| --- | --- |
| Useful | A concrete recurring task; example input and result; reason a generic prompt or existing tool is insufficient. |
| Independently usable | Copyable instructions, declared dependencies, no author-specific infrastructure; relative resource paths. |
| Deterministic helper | CLI help and observable input/output; meaningful error messages and exit status. Omit a helper if it adds no value. |
| Data & permissions | Synthetic fixtures; no secrets, personal identifiers or live private URLs; explicit network use, billing and writes. Treat external text as untrusted. |
| Functional tests | Run the example and a negative case from a temporary clean workspace; test actual output invariants, not just matching headings. |
| Agent behavior | If judgment is core, try a realistic invocation in a supported agent when available; distinguish a manual/CLI test from a real agent test. |
| Compatibility | Record tested OS and runtime versions; label the rest untested. |
| License | Author-owned or compatible source, attribution included; don't imply ownership of upstream project code. |
| Distribution | Review diff, update catalog and changelog, verify CI, tag the tested commit if authorized. External marketplace submission is a separate decision; verify supported packaging and execution, privacy, and terms. |

The local check command is intentionally limited to structure. It never downloads, executes scripts from the skill being checked, scans credentials reliably, or publishes anything.
