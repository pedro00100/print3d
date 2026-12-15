#!/usr/bin/env python3
# TOOL T04 print_dfm_check | Printability check of an STL: watertight, volume/mass, fits the bed, best print orientation (overhang area per axis), bed contact, thin walls (<min_wall)
# USE: ./lab --in <part> python3 /tools/print_dfm_check.py part.stl [--min-wall 1.2]  | IN: STL | OUT: short report; use it to propose orientation/chamfers/wall changes
import sys, numpy as np, trimesh
sys.path.insert(0, "/tools"); from printer_profile import profile
a = sys.argv[1:]; p = profile(); mw = float(a[a.index("--min-wall") + 1]) if "--min-wall" in a else p["min_wall"]
m = trimesh.load(a[0]); size = m.extents; vol = m.volume
print(f"watertight={m.is_watertight} vol={vol:.0f}mm3 mass~{vol/1000*p['density_g_cm3']:.1f}g size={np.round(size,1).tolist()} bed_ok={all(s <= b for s, b in zip(sorted(size), sorted(p['bed'])))}")
N, A, C = m.face_normals, m.area_faces, m.triangles_center; tot = A.sum(); print("orientation (up axis): overhang>45deg area / bed-contact area")
best = None
for name, up in [("+z", (0, 0, 1)), ("-z", (0, 0, -1)), ("+x", (1, 0, 0)), ("-x", (-1, 0, 0)), ("+y", (0, 1, 0)), ("-y", (0, -1, 0))]:
    u = np.array(up, float); h = C @ u; low = (m.vertices @ u).min()
    over = A[(N @ u < -0.7071) & (h > low + 0.05)].sum(); touch = A[(N @ u < -0.99) & (h < low + 0.05)].sum()
    print(f"  {name}: {over:7.0f} mm2 ({100*over/tot:4.1f}%) / {touch:6.0f} mm2"); best = min(best or (over, name), (over, name))
print(f"least overhang with up={best[1]} (strength: orient so the main load lies in the layer plane, not across layers)")
rng = np.random.default_rng(0); idx = rng.choice(len(A), size=1500, p=A/tot); tri = m.triangles; e1, e2, v0 = tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0], tri[:, 0]; th = []
for i in idx:
    o, d = C[i] - N[i]*0.01, -N[i]; h = np.cross(d, e2); det = (e1*h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1/np.where(ok, det, 1), 0)
    s = o - v0; u = f*(s*h).sum(1); q = np.cross(s, e1); v = f*(d*q).sum(1); t = f*(e2*q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0.02); th.append(t[hit].min() if hit.any() else np.nan)
th = np.array(th); th = th[~np.isnan(th)]
print(f"local thickness (inward rays, {len(th)} samples): p5={np.percentile(th,5):.2f} p50={np.percentile(th,50):.2f} mm | below {mw} mm: {100*(th<mw).mean():.1f}% of surface")
