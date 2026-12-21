# 5.8 GHz patch PCBs, 30 x 30 mm (KiCad 7 + Gerbers)

2 layers. Top: patch, inset feed, SMA ground pads (2 vias each). Bottom: solid ground.
Top solder mask fully open (bare copper, as simulated). Bottom mask open at the connector.
Regenerate with `python3 gen_patch_pcb.py` (`BOARD=40` for the older 40 mm size), then `kicad-cli pcb export gerbers` / `export drill`.

Simulated in openEMS with the SMA ground pads included (`patch_5g8.py`, `BOARD=30 PADS=1`):

| Board | Material | Patch L x W (mm) | Inset | Feed | Result |
|---|---|---|---|---|---|
| patch58_30mm_fr4_L10p65 | FR4 1.6 mm | 10.65 x 15.74 | 3.2 | 3.06 | 5.880 GHz (tuning variant) |
| patch58_30mm_fr4_L10p80 | FR4 1.6 mm | 10.80 x 15.74 | 3.2 | 3.06 | 5.790 GHz, S11 -30.5 dB, 240 MHz, 4.4 dBi |
| patch58_30mm_fr4_L10p95 | FR4 1.6 mm | 10.95 x 15.74 | 3.2 | 3.06 | 5.760 GHz (tuning variant) |
| patch58_30mm_ro4350b_L11p85 | RO4350B 1.52 mm | 11.85 x 16.94 | 3.6 | 3.34 | 5.810 GHz, S11 -27 dB, 160 MHz, 6.3 dBi |

Shrinking from 40 to 30 mm raised the resonance (fringing fields lose ground under them), so the patches are longer than the 40 mm versions. Cost: about 0.4 dB of directivity. The 40 mm designs are in git history.

SMA ground pads assume a standard 0.062" edge-launch jack (e.g. Molex 73251-2120, Adafruit 1865): legs about 6.35 mm across, inner gap about 4.3 mm. Check your connector's drawing before ordering.

## JLCPCB order settings
- One `*_gerbers.zip` per design; order together to combine shipping.
- FR4: 2 layers, 1.6 mm, 1 oz; ENIG if affordable, HASL is fine.
- Rogers: material "Rogers", RO4350B, 1.52 mm.
