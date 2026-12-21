# Four-band bandpass filter set (FR4 1.6 mm)

Edge-coupled microstrip, 3rd-order 0.5 dB Chebyshev, 12 % design bandwidth (wide on purpose: FR4 tolerance and loss make narrow filters impractical). Synthesis: `synth.py` (Pozar 8.8 + Kirschning-Jansen coupled-line model). Simulation: `filt.py` (openEMS, `F0`, `SCALE`). Boards: `gen_rf_boards.py` (KiCad 7). SMA edge pads at both ports.

| Filter | -3 dB passband | Loss at centre | Rejection of other bands | Board |
|---|---|---|---|---|
| 915 MHz | 0.83-1.00 GHz | 2.2 dB | 32 dB at 1.27 GHz | 186 x 34 mm |
| 1.27 GHz | 1.15-1.39 GHz | 2.2 dB | 29 dB at 915 MHz, 15 dB at 2.44 GHz | 137 x 34 mm |
| 2.44 GHz | 2.24-2.64 GHz | 2.5 dB | 41-51 dB at 0.9/1.27 GHz, 46 dB at 5.8 GHz | 76 x 34 mm |
| 5.8 GHz | 5.37-6.22 GHz | 3.0 dB | 40 dB at 2.44 GHz | 37 x 34 mm |

Known limitation: edge-coupled filters pass again near twice their centre (about -8 dB at 1.83, 2.54, 4.9 GHz). The 1.27 GHz filter's repeat lands near 2.4 GHz. A lowpass after it, or an SMD filter, removes it.

Layout note: where strip widths change, strips are edge-aligned so open ends stay at least the design gap from neighbours (centre-aligned versions nearly short and fail).
