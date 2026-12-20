"""Generate KiCad 7 boards for the 5.8 GHz inset-fed patch (FR4 variants + Rogers).

Usage: python3 gen_patch_pcb.py   -> writes <name>/<name>.kicad_pcb for each variant
Geometry matches the openEMS model (patch_5g8.py with PADS=1).
"""
import os

BOARD = 40.0          # mm, square
OX, OY = 100.0, 100.0  # KiCad page offset of the board's top-left corner
C = BOARD / 2


def P(x, y):
    """openEMS coords (origin at board centre, feed from -x edge) -> KiCad coords."""
    return (OX + C + x, OY + C + y)


VARIANTS = [
    # name, L, W, inset, feed width, pad inner edge, thickness, material label
    ("patch58_fr4_L10p30", 10.30, 15.74, 3.2, 3.06, 2.3, 1.6, "FR4"),
    ("patch58_fr4_L10p45", 10.45, 15.74, 3.2, 3.06, 2.3, 1.6, "FR4"),
    ("patch58_fr4_L10p60", 10.60, 15.74, 3.2, 3.06, 2.3, 1.6, "FR4"),
    ("patch58_ro4350b_L11p65", 11.65, 16.94, 4.3, 3.34, 2.4, 1.52, "RO4350B"),
]
GAP = 1.0        # notch gap each side of the feed
PAD_OUT = 3.6    # SMA ground pad outer edge (from feed centreline)
PAD_LEN = 4.0    # SMA ground pad length from board edge


def poly(pts, layer):
    s = " ".join(f"(xy {x:.4f} {y:.4f})" for x, y in pts)
    return f'  (gr_poly (pts {s}) (stroke (width 0) (type solid)) (fill solid) (layer "{layer}"))\n'


def rect(x0, y0, x1, y1, layer, fill="solid", w=0):
    a, b = P(x0, y0), P(x1, y1)
    return (f'  (gr_rect (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) '
            f'(stroke (width {w}) (type solid)) (fill {fill}) (layer "{layer}"))\n')


def text(s, x, y, layer="F.SilkS", size=1.0):
    a = P(x, y)
    return (f'  (gr_text "{s}" (at {a[0]:.4f} {a[1]:.4f}) (layer "{layer}") '
            f'(effects (font (size {size} {size}) (thickness 0.15)) (justify left{" mirror" if layer.startswith("B") else ""})))\n')


def via(x, y):
    a = P(x, y)
    return f'  (via (at {a[0]:.4f} {a[1]:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 0))\n'


def board(name, L, W, inset, fw, pad_in, h, mat):
    x0, x1 = -L / 2, L / 2
    xi = x0 + inset
    yn = fw / 2 + GAP
    e = -C  # feed (connector) edge
    pts = [(e, -fw / 2), (xi, -fw / 2), (xi, -yn), (x0, -yn), (x0, -W / 2), (x1, -W / 2),
           (x1, W / 2), (x0, W / 2), (x0, yn), (xi, yn), (xi, fw / 2), (e, fw / 2)]
    out = ['(kicad_pcb (version 20221018) (generator pcbnew)\n',
           f'  (general (thickness {h}))\n', '  (paper "A4")\n',
           '  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "B.Silkscreen") '
           '(37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) '
           '(44 "Edge.Cuts" user) (47 "F.CrtYd" user "F.Courtyard") (49 "F.Fab" user))\n',
           '  (setup (pad_to_mask_clearance 0))\n', '  (net 0 "")\n']
    # board outline
    out.append(rect(-C, -C, C, C, "Edge.Cuts", fill="none", w=0.1))
    # top copper: patch + inset notch + feed to the board edge
    out.append(poly([P(x, y) for x, y in pts], "F.Cu"))
    # top SMA ground pads, tied to bottom ground with vias
    for s in (1, -1):
        out.append(rect(e, s * pad_in, e + PAD_LEN, s * PAD_OUT, "F.Cu"))
        for vx in (e + 1.2, e + 3.0):
            out.append(via(vx, s * (pad_in + PAD_OUT) / 2))
    # bottom copper: solid ground over the whole board
    out.append(rect(-C, -C, C, C, "B.Cu"))
    # solder mask: top fully open (bare copper antenna, as simulated); bottom open at the connector
    out.append(rect(-C, -C, C, C, "F.Mask"))
    out.append(rect(-C, -6, -C + 6, 6, "B.Mask"))
    # labels in empty corners
    out.append(text(f"5.8GHz patch {mat} {h}mm", -18.5, 16.5, size=1.0))
    out.append(text(f"L={L:.2f} W={W:.2f} inset={inset}", -18.5, 18.3, size=1.0))
    out.append(text("SMA", -18.5, -8.5, size=1.0))
    out.append(text("SeasonedTurtle/antenna-ew", 18.5, 17.5, layer="B.SilkS", size=0.8))
    out.append(")\n")
    os.makedirs(name, exist_ok=True)
    with open(os.path.join(name, name + ".kicad_pcb"), "w") as f:
        f.writelines(out)


if __name__ == "__main__":
    for v in VARIANTS:
        board(*v)
        print("wrote", v[0])
