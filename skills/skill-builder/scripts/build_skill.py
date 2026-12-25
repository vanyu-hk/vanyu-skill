"""Local scaffold and structural check for reproducible Agent Skills."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
DRAFT = "SKILL_BUILDER_DRAFT"


def valid_name(name: str) -> bool:
    reserved = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}
    return 1 <= len(name) <= 64 and NAME.fullmatch(name) is not None and name not in reserved


def valid_description(description: str) -> bool:
    return 1 <= len(description.strip()) <= 1024 and all(c.isprintable() for c in description)


def create_skill(parent: Path, name: str, description: str) -> Path:
    if not valid_name(name):
        raise ValueError("name must be 1-64 lowercase letters, digits and single hyphens")
    if not valid_description(description):
        raise ValueError("description must be a nonempty printable single line, at most 1024 characters")
    if not parent.is_dir():
        raise ValueError("parent must be an existing directory")
    root = parent / name
    root.mkdir(exist_ok=False)  # Never overwrite even an empty existing folder.
    (root / "examples").mkdir()
    (root / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {json.dumps(description.strip(), ensure_ascii=False)}\n---\n\n"
        f"# {name.replace('-', ' ').title()}\n\n"
        f"{DRAFT}: Replace with the proven workflow, decision rules, requirements and boundaries.\n\n"
        "See [examples/README.md](examples/README.md) for a reproducible example.\n",
        encoding="utf-8",
    )
    (root / "examples" / "README.md").write_text(
        f"# Example\n\n{DRAFT}: Add synthetic input, exact command or agent request, expected result, "
        "failure case and requirements. Record observed verification separately from expectations.\n",
        encoding="utf-8",
    )
    return root


def read_local(path: Path, root: Path) -> str:
    # Reject symlinks in intermediate components and at the leaf; do not read elsewhere.
    relative = path.relative_to(root)
    cursor = root
    for part in relative.parts:
        cursor /= part
        if cursor.is_symlink():
            raise ValueError(f"linked resource is not portable: {relative.as_posix()}")
    if not path.is_file():
        raise ValueError(f"missing file: {relative.as_posix()}")
    if path.stat().st_size > 1_000_000:
        raise ValueError(f"file too large to check: {relative.as_posix()}")
    return path.read_text(encoding="utf-8")


def check_skill(root: Path) -> list[str]:
    errors: list[str] = []
    if not root.is_dir() or root.is_symlink():
        return ["skill must be a real directory"]
    if not valid_name(root.name):
        errors.append("invalid skill directory name")
    try:
        content = read_local(root / "SKILL.md", root)
    except (OSError, UnicodeError, ValueError) as exc:
        return errors + [str(exc)]
    lines = content.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        errors.append("SKILL.md must start with YAML frontmatter delimited by ---")
    else:
        end = lines.index("---", 1)
        fields: dict[str, str] = {}
        for line in lines[1:end]:
            match = re.fullmatch(r"(name|description):\s*(.*)", line)
            if match:
                key, raw = match.groups()
                if key in fields:
                    errors.append(f"duplicate field: {key}")
                # Support the generated JSON-quoted YAML subset and plain one-line values.
                if raw.startswith('"'):
                    try:
                        raw = json.loads(raw)
                    except json.JSONDecodeError:
                        errors.append(f"invalid quoted field: {key}")
                        raw = ""
                elif raw.startswith(("'", "|", ">", "[", "{", "&", "*", "!")):
                    errors.append(f"unsupported YAML field style: {key}; use plain or JSON-quoted text")
                    raw = ""
                fields[key] = raw
        if fields.get("name") != root.name:
            errors.append("frontmatter name must match the directory name")
        if not valid_description(fields.get("description", "")):
            errors.append("description must be nonempty single-line text up to 1024 characters")
        if not "\n".join(lines[end + 1:]).strip():
            errors.append("SKILL.md body is empty")
    if DRAFT in content:
        errors.append("unfinished draft marker in SKILL.md")
    try:
        example = read_local(root / "examples" / "README.md", root)
        if not example.strip() or DRAFT in example:
            errors.append("examples/README.md is empty or unfinished")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(str(exc))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create a new draft skill; never overwrite")
    init.add_argument("name")
    init.add_argument("--parent", type=Path, required=True)
    init.add_argument("--description", required=True)
    check = commands.add_parser("check", help="Check folder structure and draft markers; do not execute code")
    check.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "init":
        try:
            root = create_skill(args.parent, args.name, args.description)
        except (OSError, ValueError) as exc:
            print(f"Cannot create skill: {exc}", file=sys.stderr)
            return 1
        print(f"Created draft: {root}. Complete the workflow and example before release.")
        return 0
    errors = check_skill(args.path)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: portable folder structure and draft-marker check. Functional and privacy review still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
