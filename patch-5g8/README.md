# 5.8 GHz patch antenna (openEMS)

## Simulated result (FR4, 1.6 mm, 40 x 40 mm board)
- Resonance 5.805 GHz, S11 = -36 dB, Zin = 49.9 - 1.5j ohm
- -10 dB bandwidth 5.695-5.925 GHz (230 MHz)
- Directivity 7.0 dBi, radiation efficiency ~58 % (FR4 is lossy), realized gain 4.6 dBi
- 3 dB beamwidth: 80 deg (E-plane), 72 deg (H-plane)

## Final geometry (mm)
| Part | Value |
|---|---|
| Patch length L (along feed) | 10.45 |
| Patch width W | 15.74 |
| Inset depth | 3.2 |
| Notch gap each side of feed | 1.0 |
| 50 ohm feed width | 3.06 |
| Board | 40 x 40, solid ground on the back |

Feed line runs from the board edge to the bottom of the inset notch. An edge-launch SMA goes at the board edge.

## Run it yourself (Linux Mint / Ubuntu)
```
sudo apt install build-essential cmake git libhdf5-dev libvtk9-dev libboost-all-dev \
  libcgal-dev libtinyxml-dev python3-dev python3-venv cython3
git clone --recursive https://github.com/thliebig/openEMS-Project.git
cd openEMS-Project
./update_openEMS.sh ~/opt/openEMS --python
source ~/opt/openEMS/venv/bin/activate
python3 patch_5g8.py
```
Change the design without editing code: `PATCH_L=10.6 INSET=3.4 OUT=test python3 patch_5g8.py`

## Tuning rules of thumb (from the sweep)
- Longer patch -> lower frequency (about 0.35 GHz per mm here).
- Deeper inset -> higher input resistance; 3.2 mm gave the best 50 ohm match.
- Real FR4 permittivity varies (4.2-4.6), so the built board may land 0.1-0.2 GHz off.
  Measure with a NanoVNA and trim, or order a few boards with L = 10.3 / 10.45 / 10.6.
