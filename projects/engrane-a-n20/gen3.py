"""Gear A N20 - parametric generator. Usage: python3 -I gen3.py <name> <H> <Ro> <printed_D_diam> <printed_D_height>
H  = half spoke width (mm)         Ro = window outer radius (mm)
D_* = PRINTED target dimensions; the measured P1S/PETG shrink is added (see SHRINK)."""
import math, sys
name, H, Ro, Dd_t, Dh_t = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
SHRINK_D, SHRINK_H = 0.36, 0.27            # measured: 3.30->2.94 and 2.74->2.47
Dd, Dh = Dd_t + SHRINK_D, Dh_t + SHRINK_H   # DESIGN dimensions in the STL
Ri, RF = 6.67, 1.05
def pts(l): return "[" + ", ".join(f"({x:.4f}, {y:.4f})" for x, y in l) + "]"
def arc_pts(c, r, a0, a1, n):
    d = (a1 - a0 + math.pi) % (2*math.pi) - math.pi
    return [(c[0]+r*math.cos(a0+d*i/n), c[1]+r*math.sin(a0+d*i/n)) for i in range(n+1)]
ang = lambda c, p: math.atan2(p[1]-c[1], p[0]-c[0])
u = (math.cos(math.radians(30)), math.sin(math.radians(30))); nrm = (math.sin(math.radians(30)), -math.cos(math.radians(30)))
def centre(Rc, off):
    t = math.sqrt(Rc*Rc - off*off); return (t*u[0]+off*nrm[0], t*u[1]+off*nrm[1])
Co, Ci = centre(Ro-RF, H+RF), centre(Ri+RF, H+RF)
side = lambda C: (C[0]-RF*nrm[0], C[1]-RF*nrm[1])
arc_o = tuple(c*Ro/math.hypot(*Co) for c in Co); arc_i = tuple(c*Ri/math.hypot(*Ci) for c in Ci)
up  = arc_pts((0,0), Ro, 0, math.atan2(*arc_o[::-1]), 20)
up += arc_pts(Co, RF, ang(Co, arc_o), ang(Co, side(Co)), 10)[1:]
up += arc_pts(Ci, RF, ang(Ci, side(Ci)), ang(Ci, arc_i), 10)
up += arc_pts((0,0), Ri, math.atan2(*arc_i[::-1]), 0, 12)[1:]
win = up + [(x, -y) for x, y in reversed(up)][1:-1]
def dshape(r, yflat, n=40):
    a0 = math.degrees(math.asin(yflat/r)); s, e = 180-a0, 360+a0
    return [(r*math.cos(math.radians(s+(e-s)*i/n)), r*math.sin(math.radians(s+(e-s)*i/n))) for i in range(n+1)]
r, fl = Dd/2, Dh - Dd/2
D, Dch = dshape(r, fl), dshape(r+0.35, fl+0.35)
def rrect(w, h, rr, cx, cy, n=8):
    cs = [(w/2-rr, h/2-rr, 0), (-(w/2-rr), h/2-rr, 90), (-(w/2-rr), -(h/2-rr), 180), (w/2-rr, -(h/2-rr), 270)]
    return [(cx+x+rr*math.cos(math.radians(a+90*i/n)), cy+y+rr*math.sin(math.radians(a+90*i/n))) for (x, y, a) in cs for i in range(n+1)]
slot = rrect(1.6, 2.6, 0.4, 0, 4.0)
code = f'''units("mm")
_outer  = revolve([(0,0),(6,0),(6,11.6),(5.2,12.6),(5.2,18.6),(6,19.6),(6,20.8),(5.6,21.2),(0,21.2)], segs=96)
_teeth  = gear(20, module=1.5, h=5.6, z0=0)
_flare  = revolve([(0,-1),(6.67,-1),(6.67,4.25),(7.73,5.6),(7.73,5.7),(0,5.7)], segs=96)
_win    = extrude2d({pts(win)}, -1, 5.7) | cut(_flare)
_wins   = [_win | rot(0, 0, 60 * i) for i in range(6)]
_dbore  = extrude2d({pts(D)}, -1, 22.2)
_dcham  = loft([(0.0, {pts(Dch)}), (0.35, {pts(D)})])
_cavity = revolve([(0,10.14),(1.65,10.14),(3.339,12.0),(3.339,16.0),(1.65,17.86),(0,17.86)], segs=64)
_slot   = extrude2d({pts(slot)}, 20.2, 22.0)
_one    = (text3d("1", height=2.4, depth=0.8) | add(box(1.7, 0.3, 0.8, z0=0) | move(0.0, -1.05, 0)) | move(-0.15, -3.65, 20.7))
body = _outer | add(_teeth) | cut(_wins) | cut(_dbore) | cut(_dcham) | cut(_cavity) | cut(_slot) | cut(_one)
  | mat("petg", color=(0.55, 0.78, 0.72), metallic=0.0, roughness=0.5)
'''
open(f"{name}.sculta", "w").write(code)
rim = 13.125 - Ro
print(f"{name}: D design dia {Dd:.2f} x height {Dh:.2f} (printed target {Dd_t:.2f}/{Dh_t:.2f}) | spoke {2*H:.2f} mm | rim above window {rim:.2f} mm | entry chamfer dia {2*(r+0.35):.2f}")
