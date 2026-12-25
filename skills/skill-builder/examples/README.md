# Example: turn an existing workflow into a reusable skill

Start with the repository's [VPS Route Inspector](../../vps-route-inspector/SKILL.md), a completed example of separating AI interpretation from offline Python parsing. Its source, fixture, expected results and tests can be reproduced without a VPS or credentials. Skill Builder helps establish that same pattern for future tools.

## Run the builder from the repository root

Python 3.10+; no package installation, API key, or internet access is needed after obtaining the files. Choose an existing writable scratch directory; `./skill-playground` below is new. If it already exists, choose a different directory. On Windows PowerShell use `python` instead of `python3` if necessary.

```sh
mkdir skill-playground
python3 skills/skill-builder/scripts/build_skill.py init log-summary --parent skill-playground --description "Summarize a saved service log for troubleshooting."
python3 skills/skill-builder/scripts/build_skill.py check skill-playground/log-summary
```

Expected: `init` creates `SKILL.md` and `examples/README.md`; `check` exits 1 because the draft is not complete. Trying the same `init` again exits 1 and preserves existing files. The draft is not an implemented log analyzer. Add a proven method, runnable synthetic case and tests before using or sharing it.

To test a completed skill without creating a draft:

```sh
python3 skills/skill-builder/scripts/build_skill.py check skills/vps-route-inspector
python3 skills/vps-route-inspector/scripts/inspect_route.py skills/vps-route-inspector/examples/mtr-forward.txt --format mtr --direction forward --destination-reached
python3 -m unittest discover -s skills/skill-builder/tests -v
```

Expected: the check exits 0 for the existing folder structure; the parser reports observed AS4837 and AS9929 from the synthetic MTR fixture. The structural check is not a safety audit or a substitute for functional tests. The test suite exercises CLI exit codes, invalid names and unsafe folder operations, unfinished drafts, metadata, and successful validation against a supplied example.

## Use with an agent

Install the complete `skill-builder` folder into your agent's documented skill directory, then request: “Use skill-builder to turn this recurring offline CSV cleanup workflow into a portable skill. Preserve the sample behavior, add negative test cases, and stop before publication.” Supply the actual workflow and a synthetic CSV. The helper scaffolds the folder; the agent implements and verifies the specific workflow. No model or agent is needed for the standalone scaffolding/check commands.
