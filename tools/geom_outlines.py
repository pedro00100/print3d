# TOOL T01 geom_outlines | Python LIB: 2D outline generators (circle, arc, rounded polygon/rect with fillets, D-shaft, annular sector, hexagon) -> point lists for Sculta extrude2d/loft
# USE: import sys; sys.path.insert(0, "/tools"); from geom_outlines import *  | IN: mm and degrees | OUT: [(x,y),...]; pts(list) -> Sculta text; write_sculta(name, code)
"""Sculta is polyhedral (no true fillets): compute curves here and feed them as polygons. python -I ignores PYTHONPATH, so insert /tools explicitly."""
import math

def pts(l, nd=4): return "[" + ", ".join(f"({x:.{nd}f}, {y:.{nd}f})" for x, y in l) + "]"
def circle(r, n=48, cx=0.0, cy=0.0): return [(cx + r*math.cos(2*math.pi*i/n), cy + r*math.sin(2*math.pi*i/n)) for i in range(n)]
def arc(c, r, a0, a1, n=12): return [(c[0] + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), c[1] + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n + 1)]
def sector(ri, ro, a0, a1, n=16): return arc((0, 0), ro, a0, a1, n) + arc((0, 0), ri, a1, a0, n)          # annular window between angles
def dshape(r, flat, n=40):                                                                                  # circle of radius r cut by a flat at y=+flat
    a0 = math.degrees(math.asin(flat / r)); return arc((0, 0), r, 180 - a0, 360 + a0, n)
def hexagon(across_flats): r = across_flats / math.sqrt(3); return [(r*math.cos(math.radians(60*i)), r*math.sin(math.radians(60*i))) for i in range(6)]

def rpoly(points, radii, n=8):
    """Polygon with a fillet of radius radii[i] (or one scalar) at every vertex; the radius shrinks if the edges are too short."""
    k = len(points); radii = [radii] * k if not isinstance(radii, (list, tuple)) else radii; out = []
    for i in range(k):
        p, a, b = points[i], points[i-1], points[(i+1) % k]; r = radii[i]
        if r <= 0: out.append(p); continue
        u = (a[0]-p[0], a[1]-p[1]); v = (b[0]-p[0], b[1]-p[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = (u[0]/lu, u[1]/lu), (v[0]/lv, v[1]/lv)
        th = math.acos(max(-1, min(1, u[0]*v[0] + u[1]*v[1]))); t = r / math.tan(th/2)
        if t > min(lu, lv) / 2: t = min(lu, lv) / 2; r = t * math.tan(th/2)
        A, B = (p[0]+u[0]*t, p[1]+u[1]*t), (p[0]+v[0]*t, p[1]+v[1]*t)
        bis = (u[0]+v[0], u[1]+v[1]); lb = math.hypot(*bis); d = r / math.sin(th/2)
        C = (p[0] + bis[0]/lb*d, p[1] + bis[1]/lb*d)
        a0, a1 = math.atan2(A[1]-C[1], A[0]-C[0]), math.atan2(B[1]-C[1], B[0]-C[0]); da = (a1 - a0 + math.pi) % (2*math.pi) - math.pi
        out += [(C[0] + r*math.cos(a0 + da*j/n), C[1] + r*math.sin(a0 + da*j/n)) for j in range(n + 1)]
    return out
def rrect(w, h, r, cx=0.0, cy=0.0, n=8):
    x, y = w/2, h/2; return [(px + cx, py + cy) for px, py in rpoly([(x, y), (-x, y), (-x, -y), (x, -y)], r, n)]
def write_sculta(name, code, header='units("mm")\n'): open(f"{name}.sculta", "w").write(header + code)
