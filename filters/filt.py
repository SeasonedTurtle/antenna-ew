"""Edge-coupled microstrip bandpass filter on FR4 -- openEMS 2-port simulation.

Env: F0 (Hz), FBW, SCALE (length tuning factor), OUT.
"""
import os, sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0, EPS0
from synth import design

g = lambda k, d: float(os.environ.get(k, d))
F0 = g("F0", 2.44e9); FBW = g("FBW", 0.12); SCALE = g("SCALE", 1.0)
er, tand, h = 4.4, 0.02, 1.6
DL_OPEN = 0.7      # open-end extension correction (mm)
FEED = 6.0
MARGIN = 8.0
out = os.path.abspath(os.environ.get("OUT", f"filt_{F0/1e9:.3f}"))
os.makedirs(out, exist_ok=True)
sim = os.path.join(out, "sim")
unit = 1e-3


def layout():
    """Staircase of coupled sections. Where widths change, strips are edge-aligned so an open end
    never sits closer than the design gap to a neighbouring strip."""
    _, secs, w50 = design(F0, FBW, h=h, er=er)
    rects = []                       # (x0, y0, x1, y1)
    x = FEED
    w0 = secs[0]["w"]
    lo_b, lo_t = -w0 / 2, w0 / 2     # lower strip of section 1
    for k, s in enumerate(secs):
        L = s["L"] * SCALE - DL_OPEN
        w, gap = s["w"], s["s"]
        up_b, up_t = lo_t + gap, lo_t + gap + w
        rects.append((x, lo_b, x + L, lo_t))
        rects.append((x, up_b, x + L, up_t))
        x += L
        if k + 1 < len(secs):
            wn = secs[k + 1]["w"]
            if wn >= w:
                lo_b, lo_t = up_b, up_b + wn
            else:
                lo_b, lo_t = up_t - wn, up_t
    xe = x
    l1_t = rects[0][3]
    feed_in = (0, l1_t - w50, FEED, l1_t)                 # top edges aligned
    un_b = rects[-1][1]
    feed_out = (xe, un_b, xe + FEED, un_b + w50)          # bottom edges aligned
    rects += [feed_in, feed_out]
    ys = [r[1] for r in rects] + [r[3] for r in rects]
    board = (0, min(ys) - MARGIN, xe + FEED, max(ys) + MARGIN)
    return rects, board, ((feed_in[1] + feed_in[3]) / 2, (feed_out[1] + feed_out[3]) / 2), w50, secs


rects, board, (yin, yout), w50, secs = layout()
bx0, by0, bx1, by1 = board
json.dump(dict(F0=F0, FBW=FBW, SCALE=SCALE, DL_OPEN=DL_OPEN, FEED=FEED, rects=rects, board=board,
               w50=w50, secs=secs), open(os.path.join(out, "layout.json"), "w"), indent=1)

if "--norun" not in sys.argv:
    fmax = 2.4 * F0
    FDTD = openEMS(NrTS=200000, EndCriteria=1e-4)
    FDTD.SetGaussExcite((0.3 * F0 + fmax) / 2, (fmax - 0.3 * F0) / 2)
    FDTD.SetBoundaryCond(["MUR"] * 6)
    CSX = ContinuousStructure(); FDTD.SetCSX(CSX)
    mesh = CSX.GetGrid(); mesh.SetDeltaUnit(unit)
    sub = CSX.AddMaterial("FR4", epsilon=er, kappa=tand * 2 * np.pi * F0 * EPS0 * er)
    sub.AddBox([bx0, by0, 0], [bx1, by1, h], priority=0)
    cu = CSX.AddMetal("cu")
    for (x0, y0, x1, y1) in rects:
        cu.AddBox([x0, y0, h], [x1, y1, h], priority=10)
        mesh.AddLine("x", [x0, x1]); mesh.AddLine("y", [y0, y1])
    gnd = CSX.AddMetal("gnd"); gnd.AddBox([bx0, by0, 0], [bx1, by1, 0], priority=10)
    p1 = FDTD.AddLumpedPort(1, 50, [bx0, yin - w50 / 2, 0], [bx0, yin + w50 / 2, h], "z", excite=1.0, priority=5)
    p2 = FDTD.AddLumpedPort(2, 50, [bx1, yout - w50 / 2, 0], [bx1, yout + w50 / 2, h], "z", priority=5)
    res = C0 / fmax / unit / np.sqrt(er) / 20
    m = 15
    mesh.AddLine("x", [bx0 - m, bx0, bx1, bx1 + m]); mesh.AddLine("y", [by0 - m, by0, by1, by1 + m])
    mesh.AddLine("z", np.r_[-5, np.linspace(0, h, 4), h + 25])
    mesh.SmoothMeshLines("all", res, 1.4)
    FDTD.Run(sim, cleanup=True, verbose=0)
    f = np.linspace(0.3 * F0, 2.4 * F0, 1201)
    p1.CalcPort(sim, f); p2.CalcPort(sim, f)
    s11 = 20 * np.log10(np.abs(p1.uf_ref / p1.uf_inc))
    s21 = 20 * np.log10(np.abs(p2.uf_ref / p1.uf_inc))
    np.savetxt(os.path.join(out, "sparams.csv"), np.c_[f / 1e9, s11, s21], delimiter=",",
               header="f_GHz,S11_dB,S21_dB", comments="")
else:
    d = np.loadtxt(os.path.join(out, "sparams.csv"), delimiter=",", skiprows=1)
    f, s11, s21 = d[:, 0] * 1e9, d[:, 1], d[:, 2]

i = np.argmax(s21)
pb = f[s21 > s21[i] - 3]
fc = (pb.min() + pb.max()) / 2
summary = (f"Design f0 {F0/1e9:.3f} GHz, FBW {FBW:.0%}, 3rd-order 0.5 dB Chebyshev, SCALE {SCALE}\n"
           f"Peak S21 {s21[i]:.2f} dB at {f[i]/1e9:.3f} GHz; -3 dB passband {pb.min()/1e9:.3f}-{pb.max()/1e9:.3f} GHz "
           f"(centre {fc/1e9:.3f} GHz)\n"
           f"S21 at f0: {np.interp(F0, f, s21):.2f} dB, S11 at f0: {np.interp(F0, f, s11):.1f} dB\n"
           f"Board {bx1-bx0:.1f} x {by1-by0:.1f} mm\n")
for fb in (0.915e9, 1.27e9, 2.44e9, 5.8e9):
    if f.min() <= fb <= f.max():
        summary += f"  S21 at {fb/1e9:.3f} GHz: {np.interp(fb, f, s21):.1f} dB\n"
open(os.path.join(out, "summary.txt"), "w").write(summary)
print(summary)

fig, ax = plt.subplots(figsize=(7.5, 4))
ax.plot(f / 1e9, s21, lw=2, label="S21 (through)")
ax.plot(f / 1e9, s11, lw=1.5, label="S11 (reflected)")
ax.axvline(F0 / 1e9, ls=":", c="r")
ax.set_ylim(-50, 2); ax.grid(alpha=.3); ax.legend()
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("dB")
ax.set_title(f"{F0/1e9:.3f} GHz edge-coupled bandpass, FR4 1.6 mm")
fig.tight_layout(); fig.savefig(os.path.join(out, "sparams.png"), dpi=130); plt.close(fig)
