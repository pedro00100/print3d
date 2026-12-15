#!/usr/bin/env python3
# TOOL T00 catalog | Lists every reusable tool, knowledge file and skill script with ID + purpose + usage by reading only 2 header lines each
# USE: python3 -I ~/3d-lab/tools/catalog.py [keyword]  | IN: optional keyword (case-insensitive) | OUT: one line per item + next free IDs
import os, re, sys
LAB = os.environ.get("LAB3D", os.path.expanduser("~/3d-lab")); SK = os.path.expanduser("~/.claude/skills/diseno-3d-imprimible")
DIRS = [(f"{LAB}/tools", "tool"), (f"{LAB}/knowledge", "kb"), (f"{SK}/scripts", "skill-script"), (f"{SK}/assets", "skill-asset"), (f"{SK}/references", "skill-ref")]
HEAD = re.compile(r'(?:TOOL|KB|ASSET|REF)\s+([A-Z]\d{2})\s+(\S+)\s*\|\s*(.*?)\s*(?:-->|",?)?\s*$')
USE = re.compile(r'USE:\s*(.*?)\s*(?:-->|",?)?\s*$')
kw = (sys.argv[1].lower() if len(sys.argv) > 1 else ""); ids = {}; rows = []
for d, kind in DIRS:
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if not os.path.isfile(p) or f.startswith(".") or f.endswith((".pyc", ".stl", ".png")): continue
        head = [l for l in open(p, encoding="utf-8", errors="ignore").readlines()[:6]]
        m = next((HEAD.search(l) for l in head if HEAD.search(l)), None)
        if not m: rows.append(f"?? {f} ({kind}) NO HEADER - add a 'TOOL/KB/ASSET/REF <ID> <name> | <purpose>' line"); continue
        u = next((USE.search(l).group(1) for l in head if USE.search(l)), "")
        ids.setdefault(m[1][0], []).append(int(m[1][1:]))
        rows.append(f"{m[1]} {f} ({kind}) - {m[3]}" + (f"  || USE: {u}" if u else ""))
for r in rows:
    if kw in r.lower(): print(r)
print("next free IDs: " + ", ".join(f"{k}{max(v)+1:02d}" for k, v in sorted(ids.items())))
