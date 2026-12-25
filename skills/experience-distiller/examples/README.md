# From a checked observation to a reusable lesson

The example comes from a real, public test in the repository's VPS Route Inspector, using synthetic network data (no live addresses or private logs). It demonstrates the difference between a test result and a production claim.

From the repository root:

```sh
python3 -m unittest discover -s skills/vps-route-inspector/tests -v
python3 skills/experience-distiller/scripts/distill.py check skills/experience-distiller/examples/intermediate-loss.json
python3 skills/experience-distiller/scripts/distill.py preview skills/experience-distiller/examples/intermediate-loss.json
```

The first command exercises the evidence. Inspect the test cases named in the card and verify that its observation is supported. The second command reports a valid verified card structure. The third prints a readable card with question, observation, evidence, transferable principle, limits and next verification step. None of these commands writes or sends data.

To simulate approval, create a fresh local folder (choose a new name if it exists):

```sh
mkdir lesson-demo
python3 skills/experience-distiller/scripts/distill.py export skills/experience-distiller/examples/intermediate-loss.json --directory lesson-demo --approved
python3 skills/experience-distiller/scripts/distill.py find --directory lesson-demo "intermediate loss"
```

Expected: `Created mtr-intermediate-loss.md` and `["mtr-intermediate-loss.md"]`. A second export refuses to overwrite. Open that Markdown file in any editor. Real reviews must be based on the exact candidate, not this example's approval flag.

For contrast, duplicate the JSON card with status `candidate` and a different ID. Preview works, exporting fails. A real unverified claim must remain candidate until supported. The checker also rejects obvious credentials, IP addresses and email addresses in card text; it cannot replace a review for subtle personal or commercial details.

Run functional tests:

```sh
python3 -m unittest discover -s skills/experience-distiller/tests -v
```

The local scripts require no network or AI subscription. AI provides the semantic abstraction from evidence; the standalone CLI validates, renders and locates the resulting cards. No hidden service, project-wide log ingestion, automatic Git commit, or background memory management.
