#!/usr/bin/env python3
"""Turn audit.json into map.html (interactive) and audit.md (plain text).

Usage: python3 build_audit.py audit.json [--out folder]

It refuses files that claim a result without evidence, or that test only one
side of a gate. Standard library only.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

KINDS = ["navigate", "read", "practice", "reflect", "gate", "media", "takeaway"]
STAKES = ["stops", "misleads", "slows"]
STATUSES = ["not run", "pass", "needs fix"]
# One line per kind of stop. Sources are in references/the-ideas.md.
IDEAS = {
    "navigate": ["Working memory is limited. Attention spent finding your place isn't spent on the lesson.", "Sweller, van Merriënboer and Paas, 1998"],
    "read": ["People learn more deeply when material that doesn't serve the point is left out.", "Mayer, 2023, coherence"],
    "practice": ["Feedback has to answer “where to next?”, not only “how am I going?”", "Hattie and Timperley, 2007"],
    "gate": ["A first check should lead to specific help and a second try. A lock on its own only does half of that.", "Guskey, 2010, on Bloom’s mastery learning"],
    "media": ["Spoken words share one limited channel, so two voices at once compete.", "Mayer, 2023"],
    "takeaway": ["Cues that show how things are organized help people find what matters. The same name in both places is one.", "Mayer, 2023, signaling"],
    "reflect": ["People say less when they think they’re being marked.", "a design judgment, not a finding"],
}
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "map-template.html"


def text(obj, key):
    value = obj.get(key) if isinstance(obj, dict) else None
    return value.strip() if isinstance(value, str) else ""


def is_todo(value):
    return isinstance(value, str) and bool(re.search(r"\bTODO\b", value))


def validate(audit):
    """Return a list of problems, each in words the designer can act on."""
    problems = []
    if not isinstance(audit, dict):
        return ["The file should hold one audit, inside { }."]
    for key in ("title", "course", "learner", "goal", "signal", "account"):
        if not text(audit, key):
            problems.append(f'"{key}" is missing. Write "TODO: ..." if you don\'t know it yet.')
    for key in ("start", "end"):
        if not text(audit.get(key), "label"):
            problems.append(f'"{key}" needs a label.')
    if not [n for n in audit.get("not_covered") or [] if isinstance(n, str) and n.strip()]:
        problems.append('"not_covered" is empty. Every audit leaves something out, so name it.')

    assumed = audit.get("assumptions", [])
    if not isinstance(assumed, list) or not all(isinstance(a, str) for a in assumed):
        problems.append('"assumptions" should be a list of notes.')

    stops = audit.get("stops")
    if not isinstance(stops, list) or not 1 <= len(stops) <= 7:
        return problems + ['"stops" should be a list of one to seven stops.']
    seen = set()
    for n, stop in enumerate(stops, 1):
        if not isinstance(stop, dict):
            problems.append(f"Stop {n} should be an object.")
            continue
        where = f'Stop {n} ({text(stop, "label") or "no label"})'
        for key in ("label", "question"):
            if not text(stop, key):
                problems.append(f'{where}: "{key}" is missing.')
        stop_id = text(stop, "id")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", stop_id):
            problems.append(f'{where}: "id" should be lowercase letters, numbers and hyphens.')
        if stop_id in seen:
            problems.append(f'{where}: the id "{stop_id}" is used twice.')
        seen.add(stop_id)
        kind = stop.get("kind")
        if kind not in KINDS:
            problems.append(f'{where}: "kind" should be one of {", ".join(KINDS)}.')
        checks = stop.get("checks")
        if not isinstance(checks, list) or not checks:
            problems.append(f"{where}: add at least one check.")
            continue
        for m, check in enumerate(checks, 1):
            at = f"{where}, check {m}"
            if not isinstance(check, dict):
                problems.append(f"{at} should be an object.")
                continue
            for key in ("do", "expect", "if_it_fails"):
                if not text(check, key):
                    problems.append(f'{at}: "{key}" is missing.')
            if check.get("stakes") not in STAKES:
                problems.append(f'{at}: "stakes" should be one of {", ".join(STAKES)}.')
            if check.get("owner", "course") not in ("course", "platform"):
                problems.append(f'{at}: "owner" should be course or platform.')
            history = check.get("history", [])
            if not isinstance(history, list) or not all(isinstance(h, str) for h in history):
                problems.append(f'{at}: "history" should be a list of notes.')
            if check.get("first", False) not in (True, False):
                problems.append(f'{at}: "first" should be true or false.')
            status = check.get("status")
            if status not in STATUSES:
                problems.append(f'{at}: "status" should be one of {", ".join(STATUSES)}.')
            elif status == "not run":
                if text(check, "evidence") or text(check, "tested_on"):
                    problems.append(f'{at}: it has a test note but still says "not run". Which is right?')
            else:
                if not text(check, "evidence") or is_todo(check.get("evidence")):
                    problems.append(f'{at}: it says "{status}" with no evidence. What did the tester see?')
                if is_todo(check.get("expect")):
                    problems.append(f'{at}: it says "{status}", but what to expect is still a TODO.')
                try:
                    if date.fromisoformat(text(check, "tested_on")) > date.today():
                        problems.append(f'{at}: "tested_on" is in the future.')
                except ValueError:
                    problems.append(f'{at}: it says "{status}" with no test date. Use a date like 2027-01-15.')
        if kind == "gate":
            if not text(stop, "rule"):
                problems.append(f'{where}: a gate needs its "rule".')
            sides = {c.get("side") for c in checks if isinstance(c, dict)}
            if not {"below", "meets"} <= sides:
                problems.append(f'{where}: test both sides of the rule, one check with side "below" and one with "meets".')
            if sides - {"below", "meets"}:
                problems.append(f'{where}: every check on a gate needs a "side", below or meets.')
    firsts = [c for s in stops if isinstance(s, dict) for c in s.get("checks") or [] if isinstance(c, dict) and c.get("first") is True and c.get("status") == "not run"]
    if len(firsts) > 5:
        problems.append(f'{len(firsts)} checks are marked "first". Keep it to five.')
    return problems


def summarize(audit):
    checks = [c for s in audit["stops"] for c in s["checks"]]
    run = [c for c in checks if c["status"] != "not run"]
    fix = [c for c in checks if c["status"] == "needs fix"]
    mine = [c for c in fix if c.get("owner", "course") == "course"]
    platform = len(fix) - len(mine)
    counts = f"{len(run)} of {len(checks)} checks run"
    if platform:
        counts += f", {platform} platform issue{'s' if platform > 1 else ''}"
    todos = sum(1 for _ in find_todos(audit))
    if todos:
        counts += f", {todos} question{'s' if todos > 1 else ''} open"
    if not run:
        # Nothing has been walked yet, so this is a plan and not a verdict.
        line = f"Plan drafted. {len(checks)} checks to walk"
        if todos:
            line += f", {todos} question{'s' if todos > 1 else ''} for the designer"
        line += "."
    elif mine:
        line = f"Not ready. {counts}, {len(mine)} to fix."
    elif len(run) < len(checks) or todos:
        line = f"Not ready. {counts}."
    else:
        line = f"Ready. {counts}."
    return {"line": line, "ready": line.startswith("Ready"), "planned": not run, "run": len(run), "total": len(checks)}


def find_todos(value, path=""):
    if isinstance(value, dict):
        name = value.get("label") or value.get("do") or ""
        for key, child in value.items():
            here = path if key in ("stops", "checks") else f"{name or path} · {key}".strip(" ·")
            yield from find_todos(child, here)
    elif isinstance(value, list):
        for child in value:
            yield from find_todos(child, path)
    elif is_todo(value):
        yield path, re.split(r"\bTODO\b:?\s*", value, maxsplit=1)[1].strip() or "to fill in"


def md(value):
    """Escape text for a Markdown table cell or line."""
    value = re.sub(r"\s+", " ", str(value)).strip()
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", value)


def to_markdown(audit, summary):
    out = [f"# {md(audit['title'])}", "", f"**{summary['line']}**", ""]
    for label, key in (("Course", "course"), ("Learner", "learner"), ("Goal", "goal"), ("You'd know it worked if", "signal"), ("Test from", "account")):
        out.append(f"- **{label}:** {md(audit[key])}")
    fix = [(s, c) for s in audit["stops"] for c in s["checks"] if c["status"] == "needs fix"]
    if fix:
        out += ["", "## To fix, then run again", ""]
        for s, c in fix:
            whose = " (platform)" if c.get("owner") == "platform" else ""
            out.append(f"- **{md(s['label'])}{whose}:** {md(c['evidence'])}")
    first = [(s, c) for s in audit["stops"] for c in s["checks"] if c.get("first") and c["status"] == "not run"]
    if first:
        out += ["", "## Run first", ""]
        out += [f"{n}. {md(s['label'])}: {md(c['do'])}" for n, (s, c) in enumerate(first, 1)]
    todos = list(find_todos(audit))
    if todos:
        out += ["", "## Still to answer", ""]
        out += [f"- [ ] {md(where)}: {md(question)}" for where, question in todos]
    out += ["", "## The path", "", f"**Start: {md(audit['start']['label'])}.** {md(text(audit['start'], 'context'))}".rstrip()]
    for n, stop in enumerate(audit["stops"], 1):
        out += ["", f"### {n}. {md(stop['label'])}", "", f"*{md(stop['question'])}* · {stop['kind']}"]
        if stop["kind"] == "gate":
            out += ["", f"Rule: {md(stop['rule'])}"]
        idea, source = IDEAS[stop["kind"]]
        out += ["", f"Why look here: {idea} ({source})"]
        out += ["", "| Do | Expect | If it fails | Stakes | Result |", "| --- | --- | --- | --- | --- |"]
        sides = {"below": "(rule not met) ", "meets": "(rule met) "}
        for c in stop["checks"]:
            result = c["status"]
            if c["status"] != "not run":
                result += f", {c['tested_on']}: {c['evidence'].strip()}"
            if c.get("owner") == "platform":
                result += " (platform)"
            if c.get("history"):
                result += " Earlier: " + "; ".join(c["history"])
            cells = [sides.get(c.get("side"), "") + c["do"], c["expect"], c["if_it_fails"], c["stakes"], result]
            out.append("| " + " | ".join(md(x) for x in cells) + " |")
    out += ["", f"**End: {md(audit['end']['label'])}.** {md(text(audit['end'], 'context'))}".rstrip()]
    if audit.get("assumptions"):
        out += ["", "## Assumed", ""] + [f"- {md(x)}" for x in audit["assumptions"]]
    out += ["", "## Not covered", ""] + [f"- {md(x)}" for x in audit["not_covered"]]
    out += ["", "Stakes: *stops* means the learner can't continue, *misleads* means they continue with the wrong idea, "
                "*slows* means they lose time or patience.", ""]
    return "\n".join(out)


def to_html(audit, summary):
    page = TEMPLATE.read_text(encoding="utf-8")
    data = json.dumps({"audit": audit, "summary": summary, "ideas": IDEAS}, ensure_ascii=False)
    # Keep the text from closing the script tag it sits in.
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return page.replace("__AUDIT_DATA__", data)


def main():
    parser = argparse.ArgumentParser(description="Build map.html and audit.md from audit.json.")
    parser.add_argument("audit")
    parser.add_argument("--out", help="folder for the two files (default: next to audit.json)")
    args = parser.parse_args()
    source = Path(args.audit)
    try:
        audit = json.loads(source.read_text(encoding="utf-8"))
    except OSError as error:
        sys.exit(f"Can't read {source}: {error.strerror}")
    except json.JSONDecodeError as error:
        sys.exit(f"{source} isn't valid JSON. Line {error.lineno}: {error.msg}")
    problems = validate(audit)
    if problems:
        print("Nothing was written. To fix first:", file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        sys.exit(1)
    summary = summarize(audit)
    out = Path(args.out) if args.out else source.parent
    out.mkdir(parents=True, exist_ok=True)
    (out / "map.html").write_text(to_html(audit, summary), encoding="utf-8")
    (out / "audit.md").write_text(to_markdown(audit, summary), encoding="utf-8")
    print(f"Wrote {out / 'map.html'} and {out / 'audit.md'}")
    print(summary["line"])
    todos = sum(1 for _ in find_todos(audit))
    if todos:
        print(f"{todos} thing{'s' if todos > 1 else ''} still marked TODO.")


if __name__ == "__main__":
    main()
