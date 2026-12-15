<!-- KB K01 learnings | Global generic learnings (symptom -> cause -> fix), one line each; managed ONLY via skill S02 learnings_manage.py -->
<!-- USE: python3 -I S02 show <tag>; never edit by hand. Format ID|tag|date|text -->
# Format: ID|tag|date|text. Tags: fea, infra, measure, print, sculta, workflow
L001|print|2026-12-15|Small printed holes come out smaller than the STL (~0.2-0.4 mm on dia 3, PETG 0.4) and the shaft will not fit -> the perimeter shrinks inward -> design = target + measured shrink; confirm with a 3-variant coupon before printing the full part
L002|measure|2026-12-15|Uncertain dimension in a hard-to-reach spot -> calipers cannot reach it -> measure by flatbed scan or orthogonal photo with a scale, or indirectly (depth rod, drill bits), and record the +- uncertainty in notes.md
L003|fea|2026-12-15|ccx 'nonpositive jacobian' on C3D10 when meshing from STL with gmsh -> mid-side nodes projected onto the discrete surface distort the tetrahedron -> set Mesh.SecondOrderLinear=1
L004|fea|2026-12-15|ccx fails or ignores the gmsh .inp with surface physical groups -> gmsh exports 2D elements without a section -> Mesh.SaveAll=0 with only a Physical Volume, and build clamp/load NSETs by coordinates in Python
L005|fea|2026-12-15|Misleading max stress (huge spikes) -> singularity at the load point and at the rigid clamp -> report p99 per zone away from both, not the global max
L006|fea|2026-12-15|Simulating every variant at every torque wastes tokens -> response is linear in load -> simulate one reference load and scale; max admissible torque = torque x allowable stress / peak stress
L007|fea|2026-12-15|FEA result with no backing -> unknown whether mesh+solver chain is right -> validate first with a cantilever (F=3EId/L^3); error <1% with C3D10 makes it trustworthy
L008|workflow|2026-12-15|Lightening without knowing the load -> stresses have no reference and decisions are arbitrary -> ask for stall torque or load first; for DC motors design for stall torque (start-up and spikes), not nominal
L009|sculta|2026-12-15|Corners and arcs with radius do not exist in Sculta (polyhedral, no fillets) -> curves are facets -> compute the outline in Python (fillet centers and tangents) and feed it to extrude2d with 8-12 points per arc
L010|sculta|2026-12-15|Re-implementing an involute gear profile is unnecessary -> gear(z,module,h) already matches the original within ~0.07 mm -> use it and adjust only thickness or clearance if the fit needs it
L011|sculta|2026-12-15|Chamfer or transition between non-circular outlines (e.g. a D bore) -> revolve and cone only handle circles -> loft between two polygons with the same vertex count
L012|sculta|2026-12-15|Chained repeated cuts are slow and verbose -> each cut() processes one mesh -> define a local cutter with a _ prefix and pass a list of rotated copies to cut(); the list acts as a union
L013|workflow|2026-12-15|Replica with high volume error (~5%) and unknown cause -> missing internal or per-layer features (reinforcements, cavities, engravings) -> compare section areas per z with tools/stl_compare_layers.py and measure profiles; drops below 1%
L014|infra|2026-12-15|apt says 'no installation candidate' for a CAE package in the base image -> that distro release dropped it -> check apt-cache policy on the candidate base (e.g. Ubuntu LTS) before pinning the Containerfile
L015|infra|2026-12-15|flatpak asks interactively which remote to use and fails without a terminal -> the remote exists in both system and user -> pass --user or --system explicitly
L016|sculta|2026-12-15|text3d uses a centered pixel font (base at z=0) -> the outline does not match a real typeface -> accept the approximation, add serifs with box, or use a custom polygon if fidelity matters
L017|workflow|2026-12-15|Script inside podman cannot import shared tools -> python -I ignores PYTHONPATH -> add sys.path.insert(0, "/tools") explicitly in the script
L018|infra|2026-12-15|Shell variable holding a multi-word command fails in zsh (no word splitting) -> zsh does not split unquoted $VAR -> use a shell function or an array
L019|workflow|2026-12-15|Rewriting a helper in every part wastes tokens -> no reuse index -> run tools/catalog.py <keyword> first; promote code used twice or >=15 lines to tools/ with an ID header
