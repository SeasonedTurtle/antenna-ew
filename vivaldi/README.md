# Antipodal Vivaldi, ~0.65-6.5 GHz (FR4 1.6 mm, 150 x 185 mm)

Top: 50-ohm microstrip feed into a fin flaring right. Bottom: ground that tapers into a fin flaring left. Beam leaves the top edge (end-fire). Edge SMA at the bottom centre.

Simulated (openEMS, `ava.py` with `W=150 LA=130 R=0.045 Y0=55`):

| Band | S11 | Max directivity | Efficiency |
|---|---|---|---|
| 915 MHz | -11.2 dB | 2.6 dBi | 73 % |
| 1.27 GHz | -7.9 dB | 4.6 dBi | 76 % |
| 2.44 GHz | -10.8 dB | 7.5 dBi | 74 % |
| 5.8 GHz | -11.7 dB | 6.6 dBi | 71 % |

S11 stays near or below -10 dB from 0.65 to 6.5 GHz (worst about -7.5 dB around 1.2 GHz, a 0.8 dB mismatch loss). Gain is low at 915 MHz because the board is only about half a wavelength wide there. The SMA pads were not in the simulation.

Gerbers: `vivaldi_ava_0p9to6ghz_gerbers.zip`. Board is larger than 100 x 100 mm, so it costs more than JLCPCB's $2 tier.
