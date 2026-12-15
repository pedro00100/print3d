<!-- KB K03 fea_recipe | Gmsh+CalculiX meshing recipe, validation case, PETG assumptions, load rules -->
<!-- USE: read before any simulation; run it with tools/fea_run.py (T05) -->
Units: mm, N, MPa. Linear elastic; stress is proportional to load.
1. Mesh: `Merge "x.stl"; ClassifySurfaces{30*Pi/180,1,1,180*Pi/180}; CreateGeometry; Surface Loop(1)=Surface{:}; Volume(1)={1}; Physical Volume("g")={1};`
   `Mesh.ElementOrder=2; Mesh.SecondOrderLinear=1; Mesh.SaveAll=0; Mesh.MeshSizeMax~1.5` -> `gmsh -3 x.geo -o x.inp -format inp` (C3D10).
2. Conditions: read nodes from the .inp in Python and build NSETs by coordinates (clamp = mating surface; load = nodes of the loaded zone, force spread evenly).
3. `ccx run` with `*STATIC`, `*EL PRINT, ELSET=g` + `S`; von Mises per element (max over its integration points); group by zone using the element centroid.
4. Report p99 and max per zone away from load and clamp (avoids singularities); scale linearly to the real torque.
Chain check (done): cantilever 100x10x10, E=2000, delta=1 -> F=5.026 N vs theory 5.000 (0.5 %). Repeat after any version change.
Quick gear check (Lewis): sigma ~ F_t/(b*m*Y), F_t=T/r_pitch, Y~0.32 (20 teeth). Matched FEA (12.4 vs 15-22 MPa including stress concentration).
PETG (ASSUMPTIONS, not measured): E~2000 MPa, nu~0.38; strength ~45 MPa in the XY plane and ~50 % between layers; prudent allowable for repeated load ~15 MPa.
D-shaft coupling (estimate, not simulated): contact pressure ~ T/(arm~1 mm x flat width x engaged length); often the critical point, not the teeth.
Loads: for DC motors use stall torque (a start-up kick at full PWM is a brief stall), not nominal torque.
