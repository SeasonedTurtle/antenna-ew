# Roadmap

Receive-only RF sensing system built piece by piece: antennas, a direction-finding and beam-steering array, a filtered front end, a drone platform, and a radar testbed for RCS. Jamming is simulation only.

| Phase | Build | Done when |
|---|---|---|
| 0 (done) | openEMS model of the 5.8 GHz patch (FR4 and Rogers) | Tuned to 5.8 GHz, results in `patch-5g8/` |
| 1 (next) | KiCad layout, 3 patch-length variants, edge SMA, NanoVNA | Measured S11 dip within 2% of 5.8 GHz, overlaid on simulation |
| 2 | 2 antennas + Pluto SDR, phase interferometry in Python | Bearing error < 5 deg to own Wi-Fi AP across +/-60 deg |
| 3 | 4 elements, coherent receive, MUSIC, digital beamforming | Two emitters resolved; steered beam matches prediction |
| 4 | LNA, switched SMD filter bank, FPGA channelizer on the Pluto | Out-of-band signal rejected; NF matches Friis cascade |
| 5 | Brushless quad with the array mounted | Stable flight; bearings from the air match ground truth |
| 6 | TI 60 GHz radar, turntable, corner-reflector calibration | Measured drone RCS overlaid on physical-optics prediction |
| 7 | Broadcast-tower bearings + IMU in an EKF | Track within a few hundred meters of phone GPS |
| 8 | MATLAB jamming / burn-through study (no transmission) | Report using the measured drone RCS |
| Stretch | ML classifiers, NV-diamond magnetometer | Accuracy on held-out data; ODMR dips shift with a magnet |
