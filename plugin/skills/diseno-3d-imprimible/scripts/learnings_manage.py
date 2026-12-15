#!/usr/bin/env python3
# TOOL S02 learnings_manage | Add/show/check/compact-status the global learnings file (K01): dedup, tag/length/privacy validation
# USE: python3 -I learnings_manage.py status | show <tags> | add <tag> "symptom -> cause -> fix" | check | compacted  | OUT: short text
"""Global 3D-design learnings manager. One line per learning:  L012|tag|2026-12-15|symptom -> cause -> fix
Usage: learnings_manage.py status | show <tag...> | add <tag> "<symptom -> cause -> fix>" [--force] | check | compacted
Standard library only. Knowledge path: $LAB3D/knowledge or ~/3d-lab/knowledge."""
import os, re, sys, datetime
KB = os.path.join(os.environ.get("LAB3D", os.path.expanduser("~/3d-lab")), "knowledge")
F, META = os.path.join(KB, "learnings.md"), os.path.join(KB, ".meta")
TAGS = {"sculta", "fea", "print", "measure", "workflow", "infra"}
MAXLEN, MAX_ENTRIES, MAX_DAYS, MAX_NEW = 300, 60, 30, 15
HEADER = ("<!-- KB K01 learnings | Global generic learnings (symptom -> cause -> fix), one line each; managed ONLY via skill S02 learnings_manage.py -->\n"
          "<!-- USE: python3 -I S02 show <tag>; never edit by hand. Format ID|tag|date|text -->\n"
          "# Format: ID|tag|date|text. Tags: " + ", ".join(sorted(TAGS)) + "\n")

def entries():
    if not os.path.exists(F): return []
    out = []
    for line in open(F, encoding="utf-8"):
        p = line.rstrip("\n").split("|", 3)
        if len(p) == 4 and re.fullmatch(r"L\d{3,}", p[0]): out.append(p)
    return out
def meta():
    d = {"compacted": "never", "count_at_compact": "0"}
    if os.path.exists(META):
        for line in open(META):
            if "=" in line: k, v = line.strip().split("=", 1); d[k] = v
    return d
def toks(s): return set(re.findall(r"\w{4,}", s.lower()))
def validate(tag, text):
    if tag not in TAGS: return f"invalid tag '{tag}' (use: {', '.join(sorted(TAGS))})"
    if len(text) > MAXLEN: return f"too long ({len(text)}>{MAXLEN}): condense it"
    if text.count("->") < 2: return "format: symptom -> cause -> fix"
    if re.search(r"/home/|/Users/|@\w+\.\w+|\|", text): return "contains a personal path, email or '|': keep it generic"
    return None

def main(a):
    os.makedirs(KB, exist_ok=True)
    if not a or a[0] == "status":
        es, m = entries(), meta()
        new = len(es) - int(m["count_at_compact"])
        days = 999 if m["compacted"] == "never" else (datetime.date.today() - datetime.date.fromisoformat(m["compacted"])).days
        due = len(es) > MAX_ENTRIES or new >= MAX_NEW or (days > MAX_DAYS and new > 0)
        print(f"{len(es)} learnings ({new} new since last compaction {m['compacted']}) -> {'COMPACT' if due else 'OK'}")
    elif a[0] == "show":
        want = set(a[1:]) or TAGS
        for e in entries():
            if e[1] in want: print("|".join(e))
    elif a[0] == "add" and len(a) >= 3:
        tag, text, force = a[1], a[2].strip(), "--force" in a
        err = validate(tag, text)
        if err: sys.exit("REJECTED: " + err)
        es = entries()
        if not force:
            for e in es:
                t1, t2 = toks(text), toks(e[3]); c = len(t1 & t2)
                if min(len(t1), len(t2)) >= 5 and (c / len(t1 | t2) > 0.45 or c / min(len(t1), len(t2)) > 0.6):
                    sys.exit(f"DUPLICATE of {e[0]}: refine that line or use --force")
        nid = f"L{max([int(e[0][1:]) for e in es] + [0]) + 1:03d}"
        fresh = not os.path.exists(F)
        with open(F, "a", encoding="utf-8") as f:
            if fresh: f.write(HEADER)
            f.write(f"{nid}|{tag}|{datetime.date.today()}|{text}\n")
        print("added", nid)
    elif a[0] == "check":
        bad = [(e[0], validate(e[1], e[3])) for e in entries() if validate(e[1], e[3])]
        print("OK" if not bad else "\n".join(f"{i}: {m}" for i, m in bad))
    elif a[0] == "compacted":
        open(META, "w").write(f"compacted={datetime.date.today()}\ncount_at_compact={len(entries())}\n"); print("meta updated")
    else: print(__doc__)
main(sys.argv[1:])
