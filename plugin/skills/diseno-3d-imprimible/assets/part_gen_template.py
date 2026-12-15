#!/usr/bin/env python3
# ASSET A01 part_gen_template | Parametric generator skeleton: params on top -> printer-compensated holes -> .sculta; example = plate with 4 holes + D-bore
# USE: copy as gen.py in the part folder, edit PART section; ./lab --in <part> python3 /tools/sculta_build.py x.sculta  | IN: params | OUT: <name>.sculta
"""Pattern: every number is a parameter on top; curves are polygons from /tools/geom_outlines.py (T01); hole sizes come from
/tools/printer_profile.py (T02) so shrink is never hard-coded here. Run inside the lab: ./lab --in <part> python3 -I gen.py <name>."""
import sys; sys.path.insert(0, "/tools")
from geom_outlines import circle, dshape, rrect, pts
from printer_profile import hole
name = sys.argv[1] if len(sys.argv) > 1 else "part"
# ---- PRINTED targets (what the real part must measure) ----
W, L, T, CORNER_R = 40.0, 30.0, 4.0, 3.0
SCREW_D, SCREW_INSET = 3.4, 5.0          # M3 clearance holes
SHAFT_D, SHAFT_H = 3.0, 2.5              # D-shaft: diameter, flat-to-arc height
# ---- design sizes = target + measured shrink (profile) ----
screw = hole(SCREW_D); dd, dh = hole(SHAFT_D), hole(SHAFT_H, flat=True)
r, flat = dd / 2, dh - dd / 2
holes = "".join(f"_h{i} = extrude2d({pts(circle(screw/2, 32, sx*(W/2-SCREW_INSET), sy*(L/2-SCREW_INSET)))}, -1, {T+1})\n"
                for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]))
code = f'''units("mm")
_plate = extrude2d({pts(rrect(W, L, CORNER_R))}, 0, {T})
{holes}_d = extrude2d({pts(dshape(r, flat))}, -1, {T+1})
part = _plate | cut([_h0, _h1, _h2, _h3]) | cut(_d)
'''
open(f"{name}.sculta", "w").write(code); print(f"{name}.sculta | screw design {screw:.2f} | D design {dd:.2f}x{dh:.2f}")
