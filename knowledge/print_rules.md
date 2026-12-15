<!-- KB K04 print_rules | FDM design rules of thumb (walls, holes, orientation, chamfers, coupons) -->
<!-- USE: read for tolerances and orientation; measured numbers live in printer_profiles.json (K05) -->
## Measured calibration
See printer_profiles.json (K05); read it via tools/printer_profile.py (T02): hole(), fit().
## Rules of thumb (general, not measured; confirm on the machine)
- Small holes (dia<5) shrink ~0.2-0.4 mm; outer dimensions barely. Sliding clearance on a metal shaft: +0.05 to +0.10 over target.
- Minimum reliable wall with a 0.4 nozzle: >=1.2 mm (3 perimeters); prefer >=1.6 mm on loaded parts.
- Printed PETG is strong in the layer plane and weak between layers; orient so the main load lies in the plane.
- A 0.3-0.4 mm 45 deg entry chamfer eases shaft insertion and compensates elephant foot.
- Uncertain critical dimension -> coupon with 3 variants (+-0.06) before printing the big part (~5-10 min).
