#!/usr/bin/env python3
# TOOL T05 fea_run | Generic linear-elastic FEM (Gmsh tets + CalculiX) from a JSON config: clamps, force/torque loads, result zones -> stress per zone, load-node displacement, admissible load factor
# USE: ./lab --in <part> python3 /tools/fea_run.py fea.json  (schema: skill asset A03 part_fea_config_template.json) | IN: STL + JSON | OUT: stdout table (mm, N, MPa)
import sys, json, math, subprocess
sys.path.insert(0, "/tools")
cfg = json.load(open(sys.argv[1])); name = cfg.get("name", "fea_run"); stl = cfg["stl"]
try: from printer_profile import profile; mp = profile()["material_props"]
except Exception: mp = {}
mt = cfg.get("material", {}); E, NU = mt.get("E", mp.get("E_MPa", 2000)), mt.get("nu", mp.get("nu", 0.38)); ALLOW = mt.get("allow", mp.get("allow_repeated_MPa"))
hmax, hmin = cfg.get("mesh", {}).get("max", 1.5), cfg.get("mesh", {}).get("min", 0.5)
SAFE = {"__builtins__": {"min": min, "max": max, "abs": abs, "any": any, "all": all, "range": range, "sum": sum}, **vars(math)}

def ok(sel, x, y, z):        # selector = AND of its keys: box / cyl / expr
    if "box" in sel:
        (x0, y0, z0), (x1, y1, z1) = sel["box"]
        if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1): return False
    if "cyl" in sel:
        c = sel["cyl"]; cx, cy = c.get("center", [0, 0]); a, b, h = {"z": (x, y, z), "x": (y, z, x), "y": (z, x, y)}[c.get("axis", "z")]
        if not (c.get("rmin", 0) <= math.hypot(a-cx, b-cy) <= c.get("rmax", 1e9) and c.get("hmin", -1e9) <= h <= c.get("hmax", 1e9)): return False
    if "expr" in sel and not eval(sel["expr"], dict(SAFE, x=x, y=y, z=z, r=math.hypot(x, y))): return False
    return True
def nset(nm, ids): return f"*NSET,NSET={nm}\n" + "\n".join(", ".join(map(str, ids[i:i+8])) + "," for i in range(0, len(ids), 8)) + "\n"

open(f"{name}.geo", "w").write(f'''Merge "{stl}";
Mesh.MeshSizeMax = {hmax}; Mesh.MeshSizeMin = {hmin}; Mesh.Algorithm = 6; Mesh.Algorithm3D = 1;
ClassifySurfaces{{30*Pi/180, 1, 1, 180*Pi/180}};
CreateGeometry;
Surface Loop(1) = Surface{{:}};
Volume(1) = {{1}};
Physical Volume("g") = {{1}};
Mesh.ElementOrder = 2; Mesh.SecondOrderLinear = 1; Mesh.SaveAll = 0;
''')
r = subprocess.run(["gmsh", "-3", f"{name}.geo", "-o", f"{name}_mesh.inp", "-format", "inp"], capture_output=True, text=True)
if r.returncode: sys.exit("gmsh failed:\n" + (r.stdout + r.stderr)[-800:])
nodes, elems, sect = {}, {}, None
for line in open(f"{name}_mesh.inp"):
    if line.startswith("*"): sect = line.split(",")[0].strip().upper(); continue
    p = [x.strip() for x in line.strip().rstrip(",").split(",") if x.strip()]
    if sect == "*NODE": nodes[int(p[0])] = tuple(map(float, p[1:4]))
    elif sect == "*ELEMENT": elems[int(p[0])] = list(map(int, p[1:]))
sets = lambda sels: [n for n, c in nodes.items() if any(ok(s, *c) for s in sels)]
clamp = sets(cfg["clamp"]); inp = [f"*INCLUDE, INPUT={name}_mesh.inp\n" + nset("CLAMP", clamp)]
if not clamp: sys.exit("clamp selector matched 0 nodes")
cload, prints, forces = [], "", {}
for i, L in enumerate(cfg["loads"]):
    ids = sets([L["sel"]]);
    if not ids: sys.exit(f"load {i} selector matched 0 nodes")
    inp.append(nset(f"LOAD{i}", ids))
    if "force" in L:
        f = L["force"]; forces[i] = f
        cload += [f"LOAD{i}, {d+1}, {f[d]/len(ids):.6f}" for d in range(3) if f[d]]; prints += f"*NODE PRINT, NSET=LOAD{i}\nU\n"
    else:                                        # torque about an axis through `center`: tangential forces proportional to radius, total moment = Nmm
        T = L["torque"]; ax = T.get("axis", "z"); cx, cy = T.get("center", [0, 0]); idx = {"z": (0, 1), "x": (1, 2), "y": (2, 0)}[ax]
        rv = [(n, nodes[n][idx[0]] - cx, nodes[n][idx[1]] - cy) for n in ids]; s2 = sum(a*a + b*b for _, a, b in rv)
        for n, a, b in rv:
            fa, fb = -b * T["Nmm"] / s2, a * T["Nmm"] / s2; cload += [f"{n}, {idx[0]+1}, {fa:.6f}", f"{n}, {idx[1]+1}, {fb:.6f}"]
inp.append(f"*MATERIAL, NAME=M\n*ELASTIC\n{E}, {NU}\n*SOLID SECTION, ELSET=g, MATERIAL=M\n*STEP\n*STATIC\n*BOUNDARY\nCLAMP, 1, 3\n*CLOAD\n" + "\n".join(cload) + f"\n{prints}*EL PRINT, ELSET=g\nS\n*END STEP\n")
open(f"{name}_run.inp", "w").write("".join(inp))
r = subprocess.run(["ccx", f"{name}_run"], capture_output=True, text=True)
vm, disp, mode, cur = {}, {}, None, None
for line in open(f"{name}_run.dat"):
    t = line.split()
    if "displacements" in line: mode, cur = "u", line.split("for set")[1].split()[0]; disp[cur] = []; continue
    if "stresses" in line: mode = "s"; continue
    if mode == "u" and len(t) == 4: disp[cur].append(tuple(map(float, t[1:])))
    elif mode == "s" and len(t) == 8:
        e = int(t[0]); s = list(map(float, t[2:])); vm[e] = max(vm.get(e, 0), math.sqrt(0.5*((s[0]-s[1])**2 + (s[1]-s[2])**2 + (s[2]-s[0])**2) + 3*(s[3]**2 + s[4]**2 + s[5]**2)))
if not vm: sys.exit("ccx produced no stresses:\n" + r.stdout[-1000:])
print(f"mesh {len(nodes)} nodes / {len(elems)} tets | E={E} nu={NU} allow={ALLOW} MPa")
for i, f in forces.items():
    u = disp.get(f"LOAD{i}", []); fm = math.sqrt(sum(c*c for c in f)); mean = sum(sum(a*b for a, b in zip(v, f))/fm for v in u)/max(1, len(u))
    print(f"load{i} force={f} N: displacement along force mean={mean:.3f} mm, max|u|={max(math.sqrt(sum(c*c for c in v)) for v in u):.3f} mm")
worst = 0
for z in cfg.get("zones", []):
    l = sorted(v for e, v in vm.items() if ok(z["sel"], *[sum(c)/4 for c in zip(*[nodes[i] for i in elems[e][:4]])]))
    if not l: print(f"  {z['name']:40s} (no elements)"); continue
    p99 = l[int(0.99*(len(l)-1))]; worst = max(worst, p99); print(f"  {z['name']:40s} p99={p99:7.2f}  max={l[-1]:7.2f} MPa (n={len(l)})")
if ALLOW and worst: print(f"worst zone p99={worst:.2f} MPa -> loads can scale x{ALLOW/worst:.2f} before reaching allow={ALLOW} MPa (stress is linear in load)")
