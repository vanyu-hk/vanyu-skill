"""Local-only, evidence-card validation, preview, export and discovery."""
import argparse
import html
import ipaddress
import json
import re
import sys
import unicodedata
from pathlib import Path

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
RESERVED_IDS = {"con", "prn", "aux", "nul"} | {f"{p}{n}" for p in ("com","lpt") for n in range(1,10)}
MARKER = "<!-- experience-distiller:v1 -->"
FIELDS = {"schema_version", "id", "title", "status", "question", "observation",
          "evidence", "lesson", "applies_when", "does_not_apply_when", "verify_next_time", "tags"}
KINDS = {"synthetic-test", "local-test", "user-observation", "public-source"}
MAX_BYTES = 128 * 1024
PRIVACY = [
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", re.I),
    re.compile(r"\b[a-z][a-z0-9+.-]{1,20}://", re.I),
    re.compile(r"(?i)\b(?:token|password|passwd|secret|api[_ -]?key|authorization|cookie|subscription)\s*[:=]\s*\S+"),
    re.compile(r"(?i)\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,}|Bearer\s+\S+|\d{7,12}:[A-Za-z0-9_-]{20,})\b"),
    re.compile(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)(?:^|\s)(?:/(?:home|Users|root|etc|var|tmp|workspace)/|[A-Z]:[\\/]|~[/\\])"),
]

def unique_pairs(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key")
        obj[k] = v
    return obj

def read_json(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("input must be a regular JSON file no larger than 128 KiB")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)

def sensitive(text):
    if any(p.search(text) for p in PRIVACY):
        return True
    for candidate in re.findall(r"(?<![\w])(?:\d{1,3}\.){3}\d{1,3}(?![\w])|(?<![\w])[0-9a-fA-F:]*:[0-9a-fA-F:]+(?![\w])",text):
        try:
            ipaddress.ip_address(candidate)
            return True
        except ValueError:
            pass
    return False

def slug(s):
    return isinstance(s,str) and 3 <= len(s) <= 64 and SLUG.fullmatch(s) is not None

def validate(card):
    errors = []
    if not isinstance(card, dict) or set(card) != FIELDS:
        return ["object must contain exactly the v1 fields"]
    if type(card["schema_version"]) is not int or card["schema_version"] != 1:
        errors.append("schema_version must be 1")
    if not slug(card["id"]) or card["id"] in RESERVED_IDS or sensitive(card["id"]):
        errors.append("id must be a 3–64 character lowercase slug")
    if card["status"] not in ("candidate", "verified"):
        errors.append("status must be candidate or verified")

    def line(value, field):
        if not isinstance(value,str) or not value.strip() or len(value)>2000 or any(unicodedata.category(c) in ("Cc","Cf","Cs") for c in value):
            errors.append(field+" must be a nonempty single-line string up to 2000 characters")
        elif sensitive(value):
            errors.append(field+" contains a possible private identifier or credential")

    def lines(value,field):
        if not isinstance(value,list) or not 1<=len(value)<=10:
            errors.append(field+" must contain 1–10 items")
        else:
            for i,v in enumerate(value):
                line(v,f"{field}[{i}]")

    for field in ("title","question","observation","lesson","verify_next_time"):
        line(card[field],field)
    for field in ("applies_when","does_not_apply_when"):
        lines(card[field],field)
    tags=card["tags"]
    if not isinstance(tags,list) or not 1<=len(tags)<=10 or any(not slug(t) or sensitive(t) for t in tags):
        errors.append("tags must contain 1–10 lowercase slugs (3–64 characters)")
    elif len(set(tags))!=len(tags):
        errors.append("tags must be unique")
    ev=card["evidence"]
    if not isinstance(ev,list) or not 1<=len(ev)<=10:
        errors.append("evidence must contain 1–10 entries")
    else:
        for i,e in enumerate(ev):
            name=f"evidence[{i}]"
            if not isinstance(e,dict) or set(e)!={"kind","reference","result"}:
                errors.append(name+" must contain kind, reference and result")
                continue
            if not isinstance(e["kind"],str) or e["kind"] not in KINDS:
                errors.append(name+".kind is invalid")
            for field in ("reference","result"):
                line(e[field],name+"."+field)
    return errors

def safe(text):
    # Treat card strings as plain text, not Markdown/HTML instructions.
    return re.sub(r"([\\\x60*_{}\[\]()#!|~])",r"\\\1",html.escape(text,quote=False))

def render(card):
    lines=[MARKER,"# "+safe(card["title"]),"","**ID:** "+card["id"],
           "**Status:** "+card["status"],"**Tags:** "+", ".join(card["tags"])]
    for title,key in (("Question","question"),("Observation","observation"),("Reusable lesson","lesson")):
        lines += ["","## "+title,safe(card[key])]
    lines += ["","## Evidence"]
    for e in card["evidence"]:
        lines += [f"- **{e['kind']}** — {safe(e['reference'])}: {safe(e['result'])}"]
    for title,key in (("Applies when","applies_when"),("Does not apply when / limits","does_not_apply_when")):
        lines += ["","## "+title]+["- "+safe(x) for x in card[key]]
    lines += ["","## Verify next time",safe(card["verify_next_time"]),""]
    return "\n".join(lines)

def folder(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError("directory must be an existing non-symlink folder")
    return path

def export(card,directory,approved):
    if card["status"]!="verified" or not approved:
        raise ValueError("export requires a verified card and explicit --approved")
    path=folder(directory)/(card["id"]+".md")
    # Exclusive creation prevents accidental replacement, including a symlink.
    with path.open("x",encoding="utf-8",newline="\n") as f:
        f.write(render(card))
    return path.name

def find(directory,query):
    words=query.casefold().split()
    if not words:
        raise ValueError("search query must not be empty")
    matches=[]
    for path in sorted(folder(directory).glob("*.md")):
        if path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_BYTES:
            continue
        try:
            text=path.read_text(encoding="utf-8")
        except (OSError,UnicodeError):
            continue
        if not text.startswith(MARKER+"\n# ") or not slug(path.stem):
            continue
        if all(word in text.casefold() for word in words):
            matches.append(path.name)
    return matches

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("check","preview","export"):
        p=sub.add_parser(name)
        p.add_argument("card",type=Path)
        if name=="export":
            p.add_argument("--directory",required=True,type=Path)
            p.add_argument("--approved",action="store_true")
    p=sub.add_parser("find")
    p.add_argument("--directory",required=True,type=Path)
    p.add_argument("query")
    args=parser.parse_args(argv)
    try:
        if args.command=="find":
            print(json.dumps(find(args.directory,args.query),ensure_ascii=False))
            return 0
        card=read_json(args.card)
        errors=validate(card)
        if errors:
            for error in errors:
                print(error,file=sys.stderr)
            return 2
        if args.command=="check":
            print("PASS: "+card["status"]+" card structure; evidence and privacy still require review.")
        elif args.command=="preview":
            print(render(card),end="")
        else:
            print("Created "+export(card,args.directory,args.approved))
        return 0
    except FileExistsError:
        print("Refusing to overwrite an existing card.",file=sys.stderr)
    except (ValueError,OSError,UnicodeError) as exc:
        # Do not echo arbitrary input, paths, or parser exception excerpts.
        print("Operation refused: "+(str(exc) if type(exc) is ValueError and not isinstance(exc,json.JSONDecodeError) else "invalid input or file access"),file=sys.stderr)
    return 2

if __name__=="__main__":
    # Stable UTF-8 output for redirected Windows terminals and pipes.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
