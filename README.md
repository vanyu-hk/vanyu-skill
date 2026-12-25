# Vanyu Skills

**Small, practical, reproducible tools for developers and everyday technical work.**

一套可以独立下载、运行和验证的开源 Agent Skills。每个 Skill 解决一个具体问题，不依赖作者的私有账号、服务器或聊天记录。

## Skills / 技能目录

| Skill | What it does | Requirements |
| --- | --- | --- |
| [VPS Route Inspector](skills/vps-route-inspector/SKILL.md) | Analyze traceroute and MTR reports offline; identify observed ASN families and distinguish intermediate probe loss from destination loss. / 离线路由诊断，区分去回程证据与中间跳丢包 | Python 3.10+; no packages, keys or network required |
| [Skill Builder](skills/skill-builder/SKILL.md) | Turn proven workflows into reproducible skills; generate a safe draft and check release structure. / 将实际工作提炼成可独立复用的 Skill | Python 3.10+; offline, no dependencies |
| [Experience Distiller](skills/experience-distiller/SKILL.md) | Extract a tested lesson into an evidence-backed reusable knowledge card; review, export and search it offline. / 提炼、审核、检索项目经验 | Python 3.10+; offline CLI; AI optional for semantic extraction |

## Try it without an AI agent / 不用 AI 也能跑

```sh
git clone https://github.com/vanyu-hk/vanyu-skill.git
cd vanyu-skill
python3 skills/vps-route-inspector/scripts/inspect_route.py skills/vps-route-inspector/examples/mtr-forward.txt --direction forward --format mtr
python3 -m unittest discover -s skills/vps-route-inspector/tests -v
```

Expected: observed AS4837 and AS9929, intermediate-hop loss warning, no automatic assertion about return routing or 4K performance. The included report is synthetic. See the [walkthrough](skills/vps-route-inspector/examples/README.md) for the output and troubleshooting notes.

### Build your own Skill / 创建自己的 Skill

```sh
mkdir skill-playground
python3 skills/skill-builder/scripts/build_skill.py init log-summary --parent skill-playground --description "Summarize saved service logs."
python3 skills/skill-builder/scripts/build_skill.py check skills/skill-builder
python3 -m unittest discover -s skills/skill-builder/tests -v
```

`init` creates a draft, not a finished tool. `check` verifies minimal structure and draft markers, not correctness or security. See the [complete walkthrough](skills/skill-builder/examples/README.md) and [release checklist](skills/skill-builder/references/release-checklist.md).

### Distill experience / 提炼项目经验

Why repeat a debugging mistake in the next project? Turn a verified observation into a small reusable decision aid with evidence, application conditions and a check to repeat.

```sh
python3 skills/experience-distiller/scripts/distill.py preview skills/experience-distiller/examples/intermediate-loss.json
mkdir lesson-demo
python3 skills/experience-distiller/scripts/distill.py export skills/experience-distiller/examples/intermediate-loss.json --directory lesson-demo --approved
python3 skills/experience-distiller/scripts/distill.py find --directory lesson-demo "intermediate loss"
```

The example uses a reproducible public parser test, not private logs or a made-up production benchmark. See the [walkthrough](skills/experience-distiller/examples/README.md) and [design notes](skills/experience-distiller/references/design.md). Preview and review before export; unverified cards cannot be exported. A privacy tripwire is not a proof of safety, and the CLI never publishes externally.

## Use as an Agent Skill / 安装到项目

For a project using Codex, copy the entire skill folder (not only SKILL.md) into its `.agents/skills/`. For example, from the project root:

```sh
mkdir -p .agents/skills
cp -R /path/to/vanyu-skill/skills/vps-route-inspector .agents/skills/
```

Restart or refresh the agent if necessary, then request: `$vps-route-inspector Analyze this MTR report as a forward trace.`
For building reusable skills, copy `skills/skill-builder` instead and invoke `$skill-builder` with a proven workflow. To distill verified work, copy `skills/experience-distiller` and invoke `$experience-distiller` with a completed investigation or test report.

The same folder is portable to other agents that support the Agent Skills format; use their documented skill directory for your version. No agent is needed to run the script above.

Review the files before installing any Skill. Do not upload live logs with secrets, customer IPs or subscription links. This project's offline CLI never sends data outside the machine.

## Quality policy / 收录标准

- Solve a recurring problem, show a concrete before/after or sample result.
- Include working commands, dependencies, known limits, safe defaults, and synthetic or appropriately licensed sample data.
- Run automated tests and a clean-room example before publishing. Do not claim support for an untested platform.
- Keep each skill independent and versioned; add third-party code only with provenance and compatible license.
- Prefer deterministic code; optional AI adds explanation, not hidden infrastructure.

[Contributing](CONTRIBUTING.md) · [Development standard](docs/DEVELOPMENT.md) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)
