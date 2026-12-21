"""KiCad 7 boards for the antipodal Vivaldi and the four edge-coupled bandpass filters.

Inputs: ava_geom.npz (from ava.py geometry), bpf_*/layout.json (from filt.py).
Every port gets an edge-launch SMA footprint: centre pin on the 50-ohm line, two top ground pads
(2.3-3.6 mm from the line centre, 4 mm long) with two vias each to the bottom ground.
"""
import json, os
import numpy as np

OX, OY = 100.0, 100.0
PAD_IN, PAD_OUT, PAD_LEN = 2.3, 3.6, 4.0

HEADER = ('(kicad_pcb (version 20221018) (generator pcbnew)\n  (general (thickness 1.6))\n  (paper "A3")\n'
          '  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "B.Silkscreen") '
          '(37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user))\n'
          '  (setup (pad_to_mask_clearance 0))\n  (net 0 "")\n')


class Board:
    def __init__(self, to_kicad):
        self.T = to_kicad
        self.items = []

    def poly(self, xs, ys, layer):
        pts = " ".join(f"(xy {a:.4f} {b:.4f})" for a, b in (self.T(x, y) for x, y in zip(xs, ys)))
        self.items.append(f'  (gr_poly (pts {pts}) (stroke (width 0) (type solid)) (fill solid) (layer "{layer}"))\n')

    def rect(self, x0, y0, x1, y1, layer, outline=False):
        self.poly([x0, x1, x1, x0], [y0, y0, y1, y1], layer) if not outline else self.outline(x0, y0, x1, y1)

    def outline(self, x0, y0, x1, y1):
        for (a, b), (c, d) in zip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]):
            p, q = self.T(a, b), self.T(c, d)
            self.items.append(f'  (gr_line (start {p[0]:.4f} {p[1]:.4f}) (end {q[0]:.4f} {q[1]:.4f}) '
                              f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))\n')

    def via(self, x, y):
        p = self.T(x, y)
        self.items.append(f'  (via (at {p[0]:.4f} {p[1]:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 0))\n')

    def text(self, s, x, y, layer="F.SilkS", size=1.0):
        p = self.T(x, y)
        mirror = " mirror" if layer.startswith("B") else ""
        self.items.append(f'  (gr_text "{s}" (at {p[0]:.4f} {p[1]:.4f}) (layer "{layer}") '
                          f'(effects (font (size {size} {size}) (thickness 0.15)) (justify left{mirror})))\n')

    def sma(self, xe, yc, direction, axis):
        """Edge SMA ground pads + vias. axis 'x': line runs along x, edge at x=xe, board interior in +direction.
        axis 'y': line runs along y, edge at y=xe (here xe is the edge y), centre x = yc."""
        for s in (1, -1):
            if axis == "x":
                x0, x1 = sorted((xe, xe + direction * PAD_LEN))
                self.rect(x0, yc + s * PAD_IN, x1, yc + s * PAD_OUT, "F.Cu")
                for d in (1.2, 3.0):
                    self.via(xe + direction * d, yc + s * (PAD_IN + PAD_OUT) / 2)
            else:
                y0, y1 = sorted((xe, xe + direction * PAD_LEN))
                self.rect(yc + s * PAD_IN, y0, yc + s * PAD_OUT, y1, "F.Cu")
                for d in (1.2, 3.0):
                    self.via(yc + s * (PAD_IN + PAD_OUT) / 2, xe + direction * d)

    def save(self, name):
        os.makedirs(name, exist_ok=True)
        with open(os.path.join(name, name + ".kicad_pcb"), "w") as f:
            f.write(HEADER); f.writelines(self.items); f.write(")\n")


def vivaldi():
    gm = np.load("ava_geom.npz")
    W, LT = float(gm["W"]), float(gm["LT"])
    b = Board(lambda x, y: (OX + W / 2 + x, OY + LT - y))
    b.outline(-W / 2, 0, W / 2, LT)
    b.poly(*gm["strip"], "F.Cu"); b.poly(*gm["top_fin"], "F.Cu")
    b.poly(*gm["gnd"], "B.Cu"); b.poly(*gm["bot_fin"], "B.Cu")
    b.sma(0.0, 0.0, +1, "y")
    b.rect(-W / 2, 0, W / 2, LT, "F.Mask")                      # bare copper both sides (as simulated)
    b.rect(-W / 2, 0, W / 2, LT, "B.Mask")
    b.text("Antipodal Vivaldi 0.9-6 GHz  FR4 1.6mm", -W / 2 + 3, 8, size=1.5)
    b.text("SeasonedTurtle/antenna-ew", -W / 2 + 3, 12, size=1.2)
    b.text("SMA", 5, 6, size=1.0)
    b.save("vivaldi_ava_0p9to6ghz")


def bpf(folder, label):
    d = json.load(open(os.path.join(folder, "layout.json")))
    bx0, by0, bx1, by1 = d["board"]
    b = Board(lambda x, y: (OX + x - bx0, OY + by1 - y))
    b.outline(bx0, by0, bx1, by1)
    for r in d["rects"]:
        b.rect(r[0], r[1], r[2], r[3], "F.Cu")
    fin, fout = d["rects"][-2], d["rects"][-1]
    b.sma(bx0, (fin[1] + fin[3]) / 2, +1, "x")
    b.sma(bx1, (fout[1] + fout[3]) / 2, -1, "x")
    b.rect(bx0, by0, bx1, by1, "B.Cu")
    b.rect(bx0, by0, bx1, by1, "F.Mask")
    b.rect(bx0, by0, bx0 + 6, by1, "B.Mask"); b.rect(bx1 - 6, by0, bx1, by1, "B.Mask")
    w = bx1 - bx0
    size = 1.0 if w > 60 else 0.8
    b.text(f"BPF {label}", bx0 + 1.5, by1 - 2.5, size=size)
    b.text("IN", bx0 + 1.0, (fin[1] + fin[3]) / 2 - 5.5, size=0.8)
    b.text("OUT", bx1 - 4.0, (fout[1] + fout[3]) / 2 + 6.5, size=0.8)
    b.save(f"bpf_{folder.split('_')[1]}")


if __name__ == "__main__":
    vivaldi()
    for f, lab in [("bpf_915", "915 MHz"), ("bpf_1270", "1.27 GHz"), ("bpf_2440", "2.44 GHz"), ("bpf_5800", "5.8 GHz")]:
        bpf(f, lab)
    print("done")
