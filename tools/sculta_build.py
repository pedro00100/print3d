#!/usr/bin/env python3
# TOOL T03 sculta_build | Builds a .sculta with Sculta (--strict, mm), writes STL (+optional PNG) and prints ONE numeric line per part (watertight, genus, volume, size); exit 1 if not watertight
# USE: ./lab --in <part> python3 /tools/sculta_build.py x.sculta [--stl out.stl] [--png out.png --view top|iso|quad]  | IN: .sculta | OUT: stdout line + STL
import re, subprocess, sys
a = sys.argv[1:]
if not a: sys.exit(__doc__ or "usage: sculta_build.py x.sculta [--stl out.stl] [--png out.png --view iso]")
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
src = a[0]; stl = opt("--stl", src.rsplit(".", 1)[0] + ".stl"); png = opt("--png")
cmd = ["sculta", "eval", "--strict", "--unit", "mm", "--out", stl] + (["--render", png, "--view", opt("--view", "iso"), "--size", "700"] if png else [])
r = subprocess.run(cmd, stdin=open(src), capture_output=True, text=True); out = r.stdout + r.stderr
rows = re.findall(r"- (\S+): V=\d+ F=\d+ (WT=\S+) (NM=\d+).*? g=(\d+) vol=([\d.]+) bbox=.*? size=(\[[^\]]*\])", out)
if not rows or r.returncode: print(out[-700:]); sys.exit(1)
for n, wt, nm, g, vol, size in rows: print(f"{n}: {wt} {nm} genus={g} vol={vol}mm3 size={size} -> {stl}")
sys.exit(0 if all(w == "WT=ok" and n == "NM=0" for _, w, n, *_ in rows) else 1)
