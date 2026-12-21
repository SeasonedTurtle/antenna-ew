# antenna-ew

Antenna, radar and RCS projects, built step by step toward receive-only direction finding and beam steering.

| Folder | What it is |
|---|---|
| [patch-5g8](patch-5g8/) | 5.8 GHz inset-fed microstrip patch on 1.6 mm FR4, simulated in openEMS (S11, impedance, gain pattern, far-field phase) |
| [pcb](pcb/) | KiCad boards and JLCPCB Gerbers (30 x 30 mm): 3 FR4 tuning variants + RO4350B |
| [vivaldi](vivaldi/) | Antipodal Vivaldi 0.65-6.5 GHz: openEMS model, KiCad board, Gerbers |
| [filters](filters/) | 915 MHz / 1.27 / 2.44 / 5.8 GHz edge-coupled bandpass filters: synthesis, sims, Gerbers |
| [docs](docs/) | Math reference: bandwidth and Q, FR4 vs Rogers, LNA S-parameters, noise, arrays (LaTeX + PDF) |
| [ROADMAP.md](ROADMAP.md) | Phases, deliverables and done-when tests |
