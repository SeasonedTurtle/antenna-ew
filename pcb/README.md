# 5.8 GHz patch PCBs (KiCad 7 + Gerbers)

40 x 40 mm, 2 layers. Top: patch, inset feed, SMA ground pads (2 vias each). Bottom: solid ground.
Top solder mask is fully open (bare copper, as simulated). Bottom mask open at the connector.
Regenerate everything with `python3 gen_patch_pcb.py`, then `kicad-cli pcb export gerbers` / `export drill`.

| Board | Material | Patch L x W (mm) | Inset | Feed | Simulated (with SMA pads) |
|---|---|---|---|---|---|
| patch58_fr4_L10p30 | FR4 1.6 mm | 10.30 x 15.74 | 3.2 | 3.06 | tuning variant, ~+50 MHz |
| patch58_fr4_L10p45 | FR4 1.6 mm | 10.45 x 15.74 | 3.2 | 3.06 | 5.800 GHz, S11 -28 dB, 240 MHz |
| patch58_fr4_L10p60 | FR4 1.6 mm | 10.60 x 15.74 | 3.2 | 3.06 | tuning variant, ~-50 MHz |
| patch58_ro4350b_L11p65 | RO4350B 1.52 mm | 11.65 x 16.94 | 4.3 | 3.34 | 5.805 GHz, S11 -32 dB, 170 MHz |

The Rogers patch was re-tuned (L 11.85 -> 11.65, inset 4.0 -> 4.3) because the connector ground pads detune it more than the FR4 one.

SMA ground pads assume a standard 0.062" edge-launch jack (e.g. Molex 73251-2120, Adafruit 1865): legs about 6.35 mm across, inner gap about 4.3 mm. Check your connector's drawing before ordering.

## JLCPCB order settings
- Upload one `*_gerbers.zip` per design (separate orders combine shipping).
- FR4: 2 layers, 1.6 mm, 1 oz, any color; ENIG if affordable, HASL is fine.
- Rogers: material "Rogers", RO4350B, 1.52 mm.
- Leave "remove order number" so no number is printed on the antenna (or accept it on the bottom).
