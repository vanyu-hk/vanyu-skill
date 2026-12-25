# Contributing / 贡献指南

Submit a focused change for one reusable task. New proposals should describe the intended user, sample input, expected output, existing alternatives and why this tool is useful. Do not submit generic prompt collections merely to increase the number of skills.

New skills must follow [the development standard](docs/DEVELOPMENT.md). Verify commands from a clean clone with only declared dependencies. Include reproducible positive and negative examples, offline tests wherever practical, and limitations of untested operating systems. Update the catalog and CHANGELOG before adding or modifying features.

Never include API keys, production credentials, tokens, private logs, subscription URLs, private customer data or copied material without permission. Use synthetic fixtures and document attribution. Do not add a dependency, network action, or privilege requirement that is unnecessary for the workflow. Report security issues through a private maintainer contact if available rather than publishing sensitive details in an issue.

PRs should list:
- what problem is solved and the scope;
- exact commands executed and results;
- known limitations and any external services or risks;
- whether a fresh clone reproduces the documented example.
