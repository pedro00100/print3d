<!-- KB K02 sculta_reference | Minimal verified Sculta syntax, CLI flags, primitives, limits -->
<!-- USE: read only when writing or debugging a .sculta file -->
CLI: `./lab sculta eval --strict --unit mm --out x.stl [--render x.png --view top|iso|quad --size 700] [--draw x.svg] < x.sculta`
Useful output: `WT=ok NM=0` (watertight), `g` (genus = through-holes), `vol`, `bbox`. `--strict` rolls back if the result stops being watertight.
Syntax: `name = expr | op | op`; `_x` = local (not exported); `[e for i in range(n)]`; a list of meshes acts as a union in `cut/add`.
Axes: Z up. Primitives are centered at the origin unless `z0=` (base height) or `at=(x,y,z)`. Start with `units("mm")` (default is meters).
Primitives: `box(sx,sy,sz)`, `cyl(r,h,segs=32,axis=)`, `cone(r0,r1,h)`, `revolve([(r,z),...],segs)` (profile closed to the axis), `extrude2d([(x,y),..],z0,z1,holes=)`,
 `loft([(z,[(x,y)..]),..])` (same vertex count in every section), `gear(teeth,module=,h=,pressure_angle=20,bore=,z0=)` (tooth 0 on +X),
 `text3d("T",height=,depth=)` (pixel font, centered, base z=0), `thread`, `tube`, `load("f.stl|obj|glb")`.
Operations: `add/cut(b, at=[..])`, `intersect`, `bevel(sel,w)`, `shell(t)`, `move(x,y,z)`, `rot(rx,ry,rz)` in degrees, `mat("n",color=(r,g,b))`.
Queries: `section(part,z)` -> loops and area; `clearance(a,b)` -> minimum distance. Several parts: use `--scene` to export all.
Limits: polyhedral (no true fillets; curves = facets), no simulation. Big plus: ~80 ms per evaluation and compact numeric output.
Order: apply `bevel` before `shell`; through-cuts must overshoot the part; overlap 0.02 mm when joining solids.
