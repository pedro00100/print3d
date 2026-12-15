<!-- REF R01 intake_checklist | Questions and proactive suggestions for any new printable part (use before modelling) -->
<!-- USE: read at intake of a NEW part or when notes.md has [ ] unknowns; ask ONE compact Spanish message with proposed defaults -->
# Intake (ask only what notes.md does not already answer; propose a default for each)
1. Function and loads: what it does, force/torque/speed, static vs repeated, impact? Environment (heat >60C, UV, moisture)?
2. Interfaces: for each mating part -> dimension, tolerance ±, fit (press / slip / running / loose), how it was measured (caliper ±0.02, scan, datasheet).
3. Critical vs free dimensions: which ones must be exact? Everything else gets a default tolerance ±0.2.
4. Print setup: printer/material/nozzle (defaults in printer_profiles.json), orientation preference, supports allowed?, layer height, infill/walls, quantity, post-processing (drilling, glue, inserts).
5. Priorities (rank): strength, weight/material, print time, looks, assembly ease.
6. Unknown measurements: offer a way to get them (caliper, depth rod, flatbed scan with scale, test coupon).
# Proactive suggestions (give <=3, ranked by impact, with the reason; skip the ones that do not apply)
- Orientation: run print_dfm_check.py (T04); load along layers, flat face on bed.
- Overhangs >45 deg: chamfer 45 deg instead of supports; teardrop/diamond for horizontal holes.
- Walls >=1.2 mm (>=1.6 loaded); fillet/chamfer at stress concentrations (FEA hot spots) and shaft entries (0.3-0.4 mm).
- Press/precise fit: print a 3-variant coupon first, then record the result in printer_profiles.json.
- Split the part if it exceeds the bed or needs supports in critical surfaces; add alignment features.
- Heat-set inserts / captured nuts instead of printed threads below M5.
