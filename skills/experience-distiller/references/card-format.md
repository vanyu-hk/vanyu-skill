# Knowledge card format (v1)

One UTF-8 JSON object, all fields required; unknown fields rejected.

| Field | Value |
| --- | --- |
| schema_version | Integer 1 |
| id | Lowercase slug, 3–64 ASCII letters/digits/hyphens; unique inside the selected local library |
| title | Short sentence naming the conclusion |
| status | candidate or verified |
| question | Question a future operator faces |
| observation | What actually happened, not a generalization |
| evidence | Array of one or more objects: kind (synthetic-test, local-test, user-observation, public-source), reference (safe, portable citation label), result (concrete observed outcome) |
| lesson | Transferable action or principle |
| applies_when | Nonempty array of conditions |
| does_not_apply_when | Nonempty array of exceptions, unknowns or limits |
| verify_next_time | One portable verification procedure (text only, never automatically executed) |
| tags | Array of one or more short lowercase slugs |

All text is single-line, 1–2,000 characters, with no control characters. Up to 10 items per array. Public-leaning content rules reject common credential patterns, IP addresses, email strings, absolute private file paths and URI schemes, but cannot determine whether every detail is sensitive. Use public test identifiers or sanitized evidence labels; don't attach original logs or transcripts. For an external publication, explicitly review the intended audience and provenance.

A verified card requires a documented outcome and factual human/agent verification in context; the CLI cannot establish truth. If an observation is unresolved, leave the status candidate until evidence changes. A candidate can be previewed but never exported. Markdown output is for reuse; it contains the scope, limitations and evidence, not a raw input transcript. IDs are stable across revisions but automatic overwrites are prohibited. Revise deliberately, with review, or use a distinct ID for an incompatible lesson.
