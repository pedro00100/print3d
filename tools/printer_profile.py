# TOOL T02 printer_profile | Python LIB: machine profile from knowledge/printer_profiles.json -> hole()/fit() size compensation, bed size, min wall, material properties
# USE: sys.path.insert(0, "/tools"); from printer_profile import *; hole(3.0) -> design dia; fit("slip") -> clearance  | IN: printed target mm | OUT: design size mm
"""Single source of printer/material calibration. Update the JSON after each measurement (date + status), never hard-code shrink in a part script."""
import json, os

def profile(name=None):
    for base in ("/knowledge", os.path.expanduser("~/3d-lab/knowledge")):
        f = os.path.join(base, "printer_profiles.json")
        if os.path.exists(f): d = json.load(open(f)); return d["profiles"][name or d["default"]]
    raise FileNotFoundError("printer_profiles.json not found")
def hole(target, prof=None, flat=False):
    """Design size so a small hole (flat=True: a flat-to-arc height) PRINTS at `target`: adds the measured shrink. Warns above 5 mm."""
    s = (prof or profile())["hole_shrink"]
    if target > 5: print(f"WARNING hole {target}: shrink was measured on {s['ref_feature_mm']} mm features; calibrate for this size")
    return target + (s["flat"] if flat else s["diam"])
def fit(kind, prof=None):
    """Clearance to ADD to the nominal mating size: press / slip / running / loose (starting values until calibrated)."""
    return (prof or profile())["fits"][kind]
