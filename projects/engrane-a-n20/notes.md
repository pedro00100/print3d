# engrane-a-n20
Goal: 20-tooth gear (m=1.5) with integrated roller and rubber-band groove on the D shaft of an N20 gearmotor; replicate `original.stl`, fix the fit, lighten with verification.

## Dimensions  (value ± uncertainty | origin | critical)
- D shaft: dia 3.00, flat-to-arc height 2.50, exposed length 8.96 mm | measured | yes
- Motor: gearbox 12x10 mm, boss dia 4 x 0.85 at shaft base | measured/to confirm | no
- D bore designed 3.30/2.74 -> printed 2.94/2.47 (PETG, P1S) | measured | yes -> calibration in knowledge/print.md

## Blocking unknowns  (`- [ ] item` = ask the user; `- [none] item | assumption used` = user has no data, never ask again)
- [ ] Motor stall torque (label: voltage and reduction)
- [ ] Mating part (what the gear meshes with)
- [ ] Rubber-band tension on the roller

## Parameters and decisions
- D design = printed target (3.06/2.56) + shrink (0.36/0.27) -> dia 3.42 x 2.83; 0.35 chamfer gives entry dia 4.12 > boss dia 4.
- Window: arcs r 6.67 and 11.20, half-spoke H, corners R=1.05; conical hub reinforcement z 4.25->5.6 (measured from the original).
- Variant B (H=1.00, window to r=11.55): -5.6 % material, +7 % peak stress vs A. C (H=0.85) rejected: +54 %.

## Versions (name | change | volume | result)
- original.stl | reference | 4104.7 | -
- A_compensado | D compensation only | 4113.1 | peak 22.3 MPa at 0.5 N*m (assumed)
- B_ligero | recommended lightening | 3881.8 | peak 23.9 MPa at 0.5 N*m (assumed)
- C_agresivo | strong lightening | 3762.6 | peak 34.4 MPa at 0.5 N*m

## Pending
- D calibration coupon (printed 3.00/3.06/3.12) to confirm shrink.
- Close with the real torque; check contact pressure on the D flat (estimated ~25 MPa at 0.5 N*m, not simulated).
