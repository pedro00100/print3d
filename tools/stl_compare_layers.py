#!/usr/bin/env python3
# TOOL T06 stl_compare_layers | Compares two STL files layer by layer (pure Python): volume, symmetric difference (XOR), worst layers; or section area per z of one STL
# USE: ./lab --in <part> python3 /tools/stl_compare_layers.py ref.stl new.stl [z_step=0.2] [res=0.1]   |   ... part.stl --areas  | OUT: XOR% / IoU and worst layers
"""Use when replicating a reference: layers with high XOR point to missing features (windows, reinforcements, engravings). --areas reads profiles and cavities."""
import struct, re, sys
def load(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:1000]:
        v = [tuple(map(float, m)) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", d)]
        return [tuple(v[i:i+3]) for i in range(0, len(v), 3)]
    n = struct.unpack("<I", d[80:84])[0]; o = 84
    return [tuple(struct.unpack("<3f", d[o+i*50+12+12*k:o+i*50+24+12*k]) for k in range(3)) for i in range(n)]
def section(tris, z):
    segs = []
    for t in tris:
        zs = [p[2] - z for p in t]
        if all(x > 0 for x in zs) or all(x <= 0 for x in zs): continue
        pts = []
        for i in range(3):
            p, q, zp, zq = t[i], t[(i+1) % 3], zs[i], zs[(i+1) % 3]
            if (zp > 0) != (zq > 0): u = zp/(zp-zq); pts.append((p[0]+u*(q[0]-p[0]), p[1]+u*(q[1]-p[1])))
        if len(pts) == 2: segs.append(tuple(pts))
    return segs
def raster(segs, res, ext):
    n, rows = int(2*ext/res), {}
    for a, b in segs:
        if a[1] == b[1]: continue
        lo, hi = min(a[1], b[1]), max(a[1], b[1])
        for j in range(max(0, int((lo+ext)/res)), min(n-1, int((hi+ext)/res)+1) + 1):
            y = -ext + (j+0.5)*res
            if lo <= y < hi: rows.setdefault(j, []).append(a[0] + (y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
    out = {}
    for j, xs in rows.items():
        xs.sort(); s = set()
        for i in range(0, len(xs)-1, 2): s.update(range(int((xs[i]+ext)/res), int((xs[i+1]+ext)/res) + 1))
        out[j] = s
    return out
def zrange_ext(t): zs = [p[2] for tr in t for p in tr]; xy = [abs(c) for tr in t for p in tr for c in p[:2]]; return min(zs), max(zs), max(xy) + 1
a = sys.argv[1:]
if len(a) >= 2 and a[1] == "--areas":
    t = load(a[0]); z0, z1, ext = zrange_ext(t)
    for i in range(int((z1-z0)/0.5)):
        z = z0 + 0.25 + 0.5*i; r = raster(section(t, z), 0.1, ext); print(f"z={z:6.2f} area={sum(len(s) for s in r.values())*0.01:8.2f}")
else:
    A, B = load(a[0]), load(a[1]); dz = float(a[2]) if len(a) > 2 else 0.2; res = float(a[3]) if len(a) > 3 else 0.1
    z0, z1, e1 = zrange_ext(A); _, _, e2 = zrange_ext(B); ext = max(e1, e2); va = vb = vx = 0.0; worst = []; z = z0 + dz/2
    while z < z1:
        ra, rb = raster(section(A, z), res, ext), raster(section(B, z), res, ext)
        x = sum(len(ra.get(j, set()) ^ rb.get(j, set())) for j in set(ra) | set(rb)) * res * res
        aa, ab = sum(len(s) for s in ra.values())*res*res, sum(len(s) for s in rb.values())*res*res
        va += aa*dz; vb += ab*dz; vx += x*dz; worst.append((x, z, aa, ab)); z += dz
    print(f"approx vol ref={va:.0f} new={vb:.0f} mm3 | XOR={vx:.1f} mm3 = {100*vx/va:.2f}% | IoU={(va+vb-vx)/(va+vb+vx):.4f}")
    print("worst layers (XOR mm2, z, area_ref, area_new):"); [print(f"  {w[0]:.2f} z={w[1]:.1f} {w[2]:.1f} {w[3]:.1f}") for w in sorted(worst, reverse=True)[:6]]
