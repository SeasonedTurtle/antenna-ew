"""
5.8 GHz inset-fed microstrip patch antenna on 1.6 mm FR4  --  openEMS FDTD simulation.

Outputs (in ./results):
  s11.png / s11.csv          return loss vs frequency (is it tuned to 5.8 GHz?)
  zin.png                    input impedance (is it matched to 50 ohm?)
  pattern.png                gain pattern in E-plane (phi=0) and H-plane (phi=90)
  phase.png                  far-field phase vs angle (phase center / array prep)
  summary.txt                resonance, bandwidth, gain, efficiency

Run:
  source ~/opt/openEMS/venv/bin/activate
  python3 patch_5g8.py
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0, EPS0

# ---------------- design (mm) ----------------
f0, fc = 5.8e9, 2.0e9          # center freq, excitation half-bandwidth
sub_er = float(os.environ.get("ER", 4.4)); sub_tand = float(os.environ.get("TAND", 0.02)); sub_h = float(os.environ.get("SUBH", 1.6))  # default FR4 1.6 mm
patch_L = float(os.environ.get("PATCH_L", 10.45))  # resonant length (x)
patch_W = float(os.environ.get("PATCH_W", 15.74))  # width (y)
inset   = float(os.environ.get("INSET", 3.2))     # inset-feed depth
gap     = 1.0                   # notch gap each side of feed
feed_w  = float(os.environ.get("FEED_W", 3.06))   # 50 ohm microstrip width
sub_L = sub_W = float(os.environ.get("BOARD", 40.0))  # board size
unit = 1e-3
out = os.path.abspath(os.environ.get("OUT", "results"))
os.makedirs(out, exist_ok=True)
sim_path = os.path.abspath(os.path.join(out, "sim"))

# ---------------- setup ----------------
FDTD = openEMS(NrTS=40000, EndCriteria=1e-4)
FDTD.SetGaussExcite(f0, fc)
FDTD.SetBoundaryCond(["MUR"] * 6)
CSX = ContinuousStructure()
FDTD.SetCSX(CSX)
mesh = CSX.GetGrid()
mesh.SetDeltaUnit(unit)
res = C0 / (f0 + fc) / unit / 20          # ~1.9 mm max cell in air

box = [100, 100, 60]
mesh.AddLine("x", [-box[0] / 2, box[0] / 2])
mesh.AddLine("y", [-box[1] / 2, box[1] / 2])
mesh.AddLine("z", [-box[2] / 3, box[2] * 2 / 3])

# substrate
sub = CSX.AddMaterial("FR4", epsilon=sub_er, kappa=sub_tand * 2 * np.pi * f0 * EPS0 * sub_er)
sub.AddBox([-sub_L / 2, -sub_W / 2, 0], [sub_L / 2, sub_W / 2, sub_h], priority=0)
mesh.AddLine("z", np.linspace(0, sub_h, 5))

# ground
gnd = CSX.AddMetal("gnd")
gnd.AddBox([-sub_L / 2, -sub_W / 2, 0], [sub_L / 2, sub_W / 2, 0], priority=10)

# patch with inset notch (feed enters from -x side)
pat = CSX.AddMetal("patch")
x0, x1 = -patch_L / 2, patch_L / 2
xi = x0 + inset
yn = feed_w / 2 + gap
z = sub_h
pat.AddBox([xi, -patch_W / 2, z], [x1, patch_W / 2, z], priority=10)          # main body
pat.AddBox([x0, yn, z], [xi, patch_W / 2, z], priority=10)                    # upper tab
pat.AddBox([x0, -patch_W / 2, z], [xi, -yn, z], priority=10)                  # lower tab
pat.AddBox([-sub_L / 2, -feed_w / 2, z], [xi, feed_w / 2, z], priority=10)    # feed line

# optional: top-side SMA ground pads with vias to the bottom ground (PADS=1)
if os.environ.get("PADS") == "1":
    pg = CSX.AddMetal("sma_gnd")
    px0, px1 = -sub_L / 2, -sub_L / 2 + 4.0
    for sgn in (1, -1):
        pin = float(os.environ.get("PAD_IN", 2.1)); ya, yb = sorted((sgn * pin, sgn * 3.6))
        pg.AddBox([px0, ya, sub_h], [px1, yb, sub_h], priority=10)
        for vx in (px0 + 1.2, px0 + 3.0):
            yc = sgn * 2.85
            pg.AddBox([vx - 0.3, yc - 0.3, 0], [vx + 0.3, yc + 0.3, sub_h], priority=10)
        mesh.AddLine("y", [ya, yb])
    mesh.AddLine("x", [px1])

# mesh lines on all metal edges (with 1/3-2/3 rule-ish refinement)
for v in [x0, x1, xi, -sub_L / 2, sub_L / 2]:
    mesh.AddLine("x", v)
for v in [-patch_W / 2, patch_W / 2, -yn, yn, -feed_w / 2, feed_w / 2, -sub_W / 2, sub_W / 2]:
    mesh.AddLine("y", v)
mesh.AddLine("y", np.linspace(-feed_w / 2, feed_w / 2, 4))

# 50 ohm lumped port at board edge (where the SMA goes)
port = FDTD.AddLumpedPort(1, 50, [-sub_L / 2, -feed_w / 2, 0], [-sub_L / 2, feed_w / 2, sub_h],
                          "z", excite=1.0, priority=5, edges2grid="xy")

mesh.SmoothMeshLines("all", res, 1.4)
nf2ff = FDTD.CreateNF2FFBox()

if "--norun" not in sys.argv:
    FDTD.Run(sim_path, cleanup=True, verbose=0)

# ---------------- post-processing ----------------
f = np.linspace(4.5e9, 7.0e9, 501)
port.CalcPort(sim_path, f)
s11 = port.uf_ref / port.uf_inc
s11_db = 20 * np.log10(np.abs(s11))
zin = port.uf_tot / port.if_tot
i = np.argmin(s11_db)
f_res = f[i]
bw = f[s11_db < -10]
bw_txt = f"{bw.min()/1e9:.3f}-{bw.max()/1e9:.3f} GHz ({(bw.max()-bw.min())/1e6:.0f} MHz)" if bw.size else "none below -10 dB"

np.savetxt(os.path.join(out, "s11.csv"), np.c_[f / 1e9, s11_db, zin.real, zin.imag],
           delimiter=",", header="f_GHz,S11_dB,Re_Zin,Im_Zin", comments="")

plt.figure(figsize=(7, 4))
plt.plot(f / 1e9, s11_db, lw=2)
plt.axhline(-10, ls="--", c="gray"); plt.axvline(5.8, ls=":", c="r")
plt.xlabel("Frequency (GHz)"); plt.ylabel("S11 (dB)"); plt.grid(alpha=.3)
plt.title(f"Return loss  |  min {s11_db[i]:.1f} dB at {f_res/1e9:.3f} GHz")
plt.tight_layout(); plt.savefig(os.path.join(out, "s11.png"), dpi=130); plt.close()

plt.figure(figsize=(7, 4))
plt.plot(f / 1e9, zin.real, lw=2, label="Re(Zin)")
plt.plot(f / 1e9, zin.imag, lw=2, label="Im(Zin)")
plt.axhline(50, ls="--", c="gray"); plt.axvline(5.8, ls=":", c="r")
plt.xlabel("Frequency (GHz)"); plt.ylabel("Ohm"); plt.legend(); plt.grid(alpha=.3)
plt.title("Input impedance"); plt.tight_layout()
plt.savefig(os.path.join(out, "zin.png"), dpi=130); plt.close()

theta = np.arange(-180.0, 180.0, 2.0)
phi = [0.0, 90.0]
r = nf2ff.CalcNF2FF(sim_path, f_res, theta, phi, center=[0, 0, sub_h * unit])
Dmax = r.Dmax[0]
P_acc = np.interp(f_res, f, port.P_acc)
eff = r.Prad[0] / P_acc
G = Dmax * eff
E = r.E_norm[0] / np.max(r.E_norm[0])
G_pat = 20 * np.log10(np.maximum(E, 1e-6)) + 10 * np.log10(G)

fig = plt.figure(figsize=(9, 4.5))
for k, name in enumerate(["E-plane (phi=0)", "H-plane (phi=90)"]):
    ax = fig.add_subplot(1, 2, k + 1, projection="polar")
    ax.plot(np.deg2rad(theta), np.maximum(G_pat[:, k], -30), lw=2)
    ax.set_rmin(-30); ax.set_rmax(max(10, G_pat.max() + 1))
    ax.set_theta_zero_location("N"); ax.set_title(name, pad=12)
fig.suptitle(f"Realized gain (dBi) at {f_res/1e9:.3f} GHz  |  peak {10*np.log10(G):.1f} dBi")
plt.tight_layout(); plt.savefig(os.path.join(out, "pattern.png"), dpi=130); plt.close()

plt.figure(figsize=(7, 4))
for k, name in enumerate(["E-plane E_theta", "H-plane E_phi"]):
    comp = r.E_theta[0][:, k] if k == 0 else r.E_phi[0][:, k]
    m = np.abs(theta) <= 90
    plt.plot(theta[m], np.rad2deg(np.unwrap(np.angle(comp[m]))), lw=2, label=name)
plt.xlabel("theta (deg)"); plt.ylabel("phase (deg)"); plt.grid(alpha=.3); plt.legend()
plt.title("Far-field phase (flat = stable phase center)")
plt.tight_layout(); plt.savefig(os.path.join(out, "phase.png"), dpi=130); plt.close()

hp = lambda col: np.ptp(theta[G_pat[:, col] >= G_pat[:, col].max() - 3])
summary = (f"Resonance: {f_res/1e9:.3f} GHz, S11 = {s11_db[i]:.1f} dB\n"
           f"Zin at resonance: {zin[i].real:.1f} {zin[i].imag:+.1f}j ohm\n"
           f"-10 dB bandwidth: {bw_txt}\n"
           f"Directivity: {10*np.log10(Dmax):.2f} dBi\n"
           f"Radiation efficiency: {100*eff:.0f} %\n"
           f"Realized gain: {10*np.log10(G):.2f} dBi\n"
           f"3 dB beamwidth: E-plane {hp(0):.0f} deg, H-plane {hp(1):.0f} deg\n"
           f"Geometry (mm): patch {patch_L} x {patch_W}, inset {inset}, gap {gap}, "
           f"feed {feed_w}, board {sub_L} x {sub_W}, substrate er={sub_er} tand={sub_tand} h={sub_h}\n")
open(os.path.join(out, "summary.txt"), "w").write(summary)
print(summary)
