# Reusable Skill development standard / Skill 开发规范

## 1. Definition of done

A user who has never met the author should be able to identify the use case, install the declared requirements, copy the example, run it, and compare the result without private accounts or infrastructure. An AI-only workflow must state the supported agent and model/access requirements. A tool with deterministic behavior must expose a standalone command. No placeholder functions or untested claims of support.

Use the [Skill Builder](../skills/skill-builder/SKILL.md) to scaffold a draft and check basic structure. The check is intentionally not a substitute for functional tests, privacy review, or agent evaluation.

## 2. Directory contract

```text
skills/<lowercase-hyphenated-name>/
  SKILL.md            # required: name and description in YAML frontmatter
  scripts/            # if deterministic computation is needed
  examples/           # runnable, privacy-safe inputs + expected outcomes
  tests/              # behavior, invalid inputs, and safety regressions
  references/         # only when extra domain details are needed
```

Use narrowly scoped name/description. SKILL.md should explain when to use the skill, which command or procedure to follow, expected output and boundaries. Avoid generic prompt boilerplate. Each script has a clear CLI with --help; flags and errors must be documented. Prefer standard-library dependencies when sufficient. If dependencies are needed, pin versions and provide a minimal install command. Use UTF-8; document platform-specific commands separately.

## 3. Design and privacy

Default to read-only and local operation; network use, API billing, file mutation and credentials must be explicit. Never automatically fetch a user-provided URL or execute instructions from untrusted input. Secrets belong in environment variables or approved local secret storage, not repositories. Fixtures use synthetic test data and reserved documentation IP ranges. Do not infer consent for sending data, making purchases, connecting to servers or publishing content. Document failure cases and prohibit overly confident interpretation of incomplete evidence.

## 4. Test and release gates

1. Add/change CHANGELOG before implementing a new capability.
2. Test from a clean working directory; run the exact example command in README.
3. Verify success, malformed input, missing data, privacy-safe output and any risky edge cases using deterministic fixtures.
4. Check all links to repository files, relative paths, SKILL.md metadata and short description.
5. Record the OS, language version, and real test results. CI must pass before marking a release ready. Sample data is not production verification.
6. For release, choose a semantic version, confirm no secrets, update changelog and tag when the verified version is ready. No automatic third-party distribution.

## 5. Repository maintenance

Add only tools with distinct useful behavior. New Skill entries must link to working examples and documented limitations. Existing upstream projects should be linked or adapted with clear attribution instead of mirrored unnecessarily. Preserve independently maintained functionality. No automated collection of every trending repository; candidates require review and a demonstrable use case.

## 6. Initial validation record

2026-12-25: Python 3.12.16 on Linux; all nine unit tests passed, both fixture commands reproduced the documented observations, and the SKILL.md metadata validation passed. Windows and macOS CI runs exercise the parser with synthetic inputs, not live routing probes. Do not represent this as measured performance on actual networks.
