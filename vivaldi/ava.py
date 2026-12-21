"""Antipodal Vivaldi antenna (AVA) on FR4, ~0.85-6 GHz, openEMS FDTD.

Top layer: 50-ohm microstrip feed -> fin flaring to +x.
Bottom layer: ground that tapers (microstrip -> parallel strip) into a fin flaring to -x.
Beam points along +y (end-fire).

Env overrides: W (aperture), LA (flare length), R (exp rate), LE (outer ellipse length fraction),
Y0 (feed length), OUT.
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0, EPS0

g = lambda k, d: float(os.environ.get(k, d))
er, tand, h = 4.4, 0.02, 1.6
W = g("W", 150.0)          # board width = aperture (mm)
LA = g("LA", 130.0)        # flare length
R = g("R", 0.035)          # exponential rate (1/mm)
LE = g("LE", 0.35)         # outer-edge ellipse length as fraction of LA
Y0 = g("Y0", 35.0)         # end of feed / start of flare
YG = 5.0                   # full-width ground ends here, then tapers to Y0
wf = 3.06                  # 50-ohm microstrip width on 1.6 mm FR4
LT = Y0 + LA               # board length
out = os.path.abspath(os.environ.get("OUT", "ava_results"))
os.makedirs(out, exist_ok=True)
sim = os.path.join(out, "sim")
unit = 1e-3
fmin, fmax = 0.5e9, 6.5e9
f0, fc = (fmin + fmax) / 2, (fmax - fmin) / 2

# ---------- geometry (2D outlines, mm) ----------
t = np.linspace(0, LA, 121)
x_in = -wf / 2 + (W / 2 + wf / 2) * (np.exp(R * t) - 1) / (np.exp(R * LA) - 1)
le = LE * LA
x_out = np.where(t < le, wf / 2 + (W / 2 - wf / 2) * np.sqrt(np.clip(1 - (1 - t / le) ** 2, 0, 1)), W / 2)
x_out = np.maximum(x_out, x_in)
top_fin = np.vstack([np.r_[x_out, x_in[::-1]], np.r_[Y0 + t, Y0 + t[::-1]]])
bot_fin = top_fin * np.array([[-1], [1]])
u = np.linspace(0, 1, 41)
xr = wf / 2 + (W / 2 - wf / 2) * np.sqrt(1 - u ** 2)
yy = YG + (Y0 - YG) * u
gnd = np.vstack([np.r_[-W / 2, W / 2, xr, -xr[::-1]], np.r_[0, 0, yy, yy[::-1]]])
strip = np.array([[-wf / 2, wf / 2, wf / 2, -wf / 2], [0, 0, Y0 + 0.5, Y0 + 0.5]])

def geometry_plot(path):
    fig, ax = plt.subplots(figsize=(5, 5.5))
    ax.fill(*gnd, color="tab:blue", alpha=.5, label="bottom (ground + fin)")
    ax.fill(*bot_fin, color="tab:blue", alpha=.5)
    ax.fill(*strip, color="tab:red", alpha=.6, label="top (feed + fin)")
    ax.fill(*top_fin, color="tab:red", alpha=.6)
    ax.plot([-W/2, W/2, W/2, -W/2, -W/2], [0, 0, LT, LT, 0], "k", lw=.8)
    ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)"); ax.legend(loc="lower right", fontsize=8)
    ax.set_title(f"Antipodal Vivaldi {W:.0f} x {LT:.0f} mm, FR4 1.6 mm")
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

if "--geom" in sys.argv:
    geometry_plot(os.path.join(out, "geometry.png")); sys.exit()

# ---------- openEMS ----------
FDTD = openEMS(NrTS=int(g("NTS", 60000)), EndCriteria=1e-4)
FDTD.SetGaussExcite(f0, fc)
FDTD.SetBoundaryCond(["MUR"] * 6)
CSX = ContinuousStructure(); FDTD.SetCSX(CSX)
mesh = CSX.GetGrid(); mesh.SetDeltaUnit(unit)

sub = CSX.AddMaterial("FR4", epsilon=er, kappa=tand * 2 * np.pi * 3e9 * EPS0 * er)
sub.AddBox([-W / 2, 0, 0], [W / 2, LT, h], priority=0)
top = CSX.AddMetal("top"); bot = CSX.AddMetal("bot")
top.AddPolygon(strip, "z", h, priority=10)
top.AddPolygon(top_fin, "z", h, priority=10)
bot.AddPolygon(gnd, "z", 0, priority=10)
bot.AddPolygon(bot_fin, "z", 0, priority=10)

port = FDTD.AddLumpedPort(1, 50, [-wf / 2, 0, 0], [wf / 2, 0, h], "z", excite=1.0, priority=5)

m_air = 40
res_air = C0 / fmax / unit / 15
res_brd = C0 / fmax / unit / 22
mesh.AddLine("x", np.r_[-W / 2 - m_air, np.linspace(-W / 2, W / 2, int(W / res_brd) + 1), W / 2 + m_air])
mesh.AddLine("x", [-wf / 2, wf / 2, -wf / 6, wf / 6])
mesh.AddLine("y", np.r_[-m_air, np.linspace(0, LT, int(LT / res_brd) + 1), LT + m_air])
mesh.AddLine("y", [YG, Y0])
mesh.AddLine("z", np.r_[-m_air, np.linspace(0, h, 4), h + m_air])
mesh.SmoothMeshLines("all", res_air, 1.4)
nf2ff = FDTD.CreateNF2FFBox()

if "--norun" not in sys.argv:
    FDTD.Run(sim, cleanup=True, verbose=0)

f = np.linspace(0.5e9, 6.5e9, 601)
port.CalcPort(sim, f)
s11 = 20 * np.log10(np.abs(port.uf_ref / port.uf_inc))
np.savetxt(os.path.join(out, "s11.csv"), np.c_[f / 1e9, s11], delimiter=",", header="f_GHz,S11_dB", comments="")

bands = [("915 MHz", 0.902, 0.928), ("1.2 GHz ham", 1.24, 1.30), ("2.4 GHz", 2.40, 2.4835), ("5.8 GHz", 5.725, 5.875)]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(f / 1e9, s11, lw=2)
for n, a, b in bands:
    ax.axvspan(a, b, color="g", alpha=.2)
    ax.text((a + b) / 2, 1.5, n, ha="center", fontsize=8)
ax.axhline(-10, ls="--", c="gray")
ax.set_ylim(-40, 3); ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("S11 (dB)"); ax.grid(alpha=.3)
ax.set_title("Antipodal Vivaldi return loss")
fig.tight_layout(); fig.savefig(os.path.join(out, "s11.png"), dpi=130); plt.close(fig)

lines = []
fc_list = [0.915e9, 1.27e9, 2.44e9, 5.8e9]
theta = np.arange(0, 181, 2.0); phi = [90.0]   # theta from +z; phi=90 is the y-z plane
pats = []
for fq in fc_list:
    r = nf2ff.CalcNF2FF(sim, fq, np.arange(0, 181, 2.0), [0.0, 90.0], center=[0, LT / 2 * unit, h / 2 * unit], read_cached=False)
    Pacc = np.interp(fq, f, port.P_acc)
    eff = r.Prad[0] / Pacc
    # end-fire direction +y = theta 90, phi 90
    E = r.E_norm[0]
    D_lin = r.Dmax[0] * (E[:, 1] / E.max()) ** 2
    i90 = np.argmin(np.abs(np.arange(0, 181, 2.0) - 90))
    G_endfire = 10 * np.log10(max(D_lin[i90] * eff * (1 - 10 ** (np.interp(fq / 1e9, f / 1e9, s11) / 10)), 1e-6))
    lines.append(f"{fq/1e9:.3f} GHz: S11 {np.interp(fq/1e9, f/1e9, s11):.1f} dB, Dmax {10*np.log10(r.Dmax[0]):.1f} dBi, "
                 f"efficiency {100*eff:.0f} %, realized gain toward +y {G_endfire:.1f} dBi")
bw = f[s11 < -10] / 1e9
lines.append(f"S11 < -10 dB from {bw.min():.2f} GHz" if bw.size else "never below -10 dB")
lines.append(f"Geometry: W={W} LA={LA} R={R} LE={LE} Y0={Y0} board {W} x {LT} mm, FR4 h={h}")
open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
geometry_plot(os.path.join(out, "geometry.png"))
print("\n".join(lines))
