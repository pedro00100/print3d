#!/usr/bin/env python3
# TOOL S01 session_resume | Startup in <20 lines: learnings status, recent parts, current part goal, unanswered unknowns, pending, last version
# USE: python3 -I session_resume.py [part]  (no arg = newest part)  | OUT: short text; run first on every skill invocation
"""Session resume in <20 lines: learnings status, recent parts, current part goal, unanswered unknowns, pending items.
Usage: session_resume.py [part-name]   (default: most recently modified part). Standard library only."""
import os, subprocess, sys, datetime
LAB = os.environ.get("LAB3D", os.path.expanduser("~/3d-lab")); P = os.path.join(LAB, "projects")
here = os.path.dirname(os.path.abspath(__file__))
print(subprocess.run([sys.executable, "-I", os.path.join(here, "learnings_manage.py"), "status"], capture_output=True, text=True).stdout.strip())
parts = []
if os.path.isdir(P):
    for d in os.listdir(P):
        dp = os.path.join(P, d)
        if os.path.isdir(dp): parts.append((max([os.path.getmtime(os.path.join(dp, f)) for f in os.listdir(dp)] + [os.path.getmtime(dp)]), d))
parts.sort(reverse=True)
if not parts: sys.exit("No parts yet -> ask the user what to design, then run part_new.sh <name>.")
print("Parts (newest first): " + ", ".join(f"{d} ({datetime.date.fromtimestamp(m)})" for m, d in parts[:5]))
name = sys.argv[1] if len(sys.argv) > 1 else parts[0][1]
notes = os.path.join(P, name, "notes.md")
if not os.path.exists(notes): sys.exit(f"{name}: no notes.md -> create it from assets/part_notes_template.md.")
sec, cur, goal = {}, None, ""
for line in open(notes, encoding="utf-8"):
    line = line.rstrip()
    if line.startswith("## "): cur = line[3:].split("(")[0].strip().lower(); sec[cur] = []
    elif line.startswith("Goal"): goal = line
    elif cur and line.strip() not in ("", "-"): sec[cur].append(line.strip())
get = lambda prefix: next((v for k, v in sec.items() if k.startswith(prefix)), [])
print(f"Current part: {name}\n{goal}")
ask = [l for l in get("blocking") if "[ ]" in l]
print("Unanswered unknowns (ask the user):" if ask else "No unanswered unknowns.")
for l in ask: print("  " + l)
if get("pending"): print("Pending:"); [print("  " + l) for l in get("pending")]
if get("versions"): print("Last version: " + get("versions")[-1])
