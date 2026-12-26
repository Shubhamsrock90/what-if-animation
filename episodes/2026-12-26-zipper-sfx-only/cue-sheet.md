# Cue sheet: How a zipper works (SFX only)

All times in seconds from the first frame (30 fps, frame = round(t*30)). Text cues are burned in by
`src/composite.py`; every sound is synthesised by `src/audio.py` from the same motion model
(`src/motion.py`) that drives the render, so tooth clicks are placed at the computed lock moment of each tooth.

## Text cues

| # | in | out | frames | words | text |
|---|---|---|---|---|---|
| 1 | 0.30 | 2.85 | 9-86 | 4 | Two rows. One path. |
| 2 | 3.45 | 5.85 | 104-176 | 5 | The slider does the work |
| 3 | 6.45 | 9.85 | 194-296 | 4 | Channels squeeze teeth together |
| 4 | 10.30 | 13.85 | 309-416 | 4 | Each tooth locks in |
| 5 | 14.30 | 16.85 | 429-506 | 5 | Locked teeth share the load |
| 6 | 17.30 | 20.85 | 519-626 | 5 | Reverse: the wedge splits them |
| 7 | 21.50 | 23.45 | 645-704 | 3 | Open. Closed. Repeat. |

## SFX events

Gain is linear, before mastering. Mastered as a whole by +9.40 dB gain and a 4x-oversampled true-peak limiter (ceiling -2.60 dBTP).

"sync" for tooth events: the tooth's lift above its socket (model units; tooth thickness 0.45) at the
nearest video frame. Lock = 0 means fully seated. For wedge events: tooth distance from the wedge tip.

| t (s) | frame | beat | event | detail | gain | sync |
|---|---|---|---|---|---|---|
| 0.050 | 2 | hook | fabric_settle | soft cloth air as the loop starts | 0.10 |  |
| 0.250 | 8 | hook | zip_rasp | until 6.00 s; filtered-noise rasp, grains at tooth-pass rate | 0.30 |  |
| 0.300 | 9 | hook | slider_scrape | until 6.00 s; low resonant scrape of slider body on tape | 0.10 |  |
| 0.731 | 22 | hook | tooth_lock | right row tooth y=-18.5 | 0.42 | lift 0.005, delta -0.006 |
| 0.907 | 27 | hook | tooth_lock | left row tooth y=-18.0 | 0.42 | lift 0.001, delta +0.022 |
| 1.054 | 32 | hook | tooth_lock | right row tooth y=-17.5 | 0.42 | lift 0.029, delta -0.045 |
| 1.185 | 36 | hook | tooth_lock | left row tooth y=-17.0 | 0.42 | lift 0.034, delta -0.059 |
| 1.305 | 39 | hook | tooth_lock | right row tooth y=-16.5 | 0.42 | lift 0.001, delta +0.024 |
| 1.418 | 43 | hook | tooth_lock | left row tooth y=-16.0 | 0.42 | lift 0.035, delta -0.070 |
| 1.525 | 46 | hook | tooth_lock | right row tooth y=-15.5 | 0.42 | lift 0.027, delta -0.039 |
| 1.628 | 49 | hook | tooth_lock | left row tooth y=-15.0 | 0.42 | lift 0.020, delta -0.027 |
| 1.727 | 52 | hook | tooth_lock | right row tooth y=-14.5 | 0.42 | lift 0.022, delta -0.030 |
| 1.825 | 55 | hook | tooth_lock | left row tooth y=-14.0 | 0.42 | lift 0.030, delta -0.046 |
| 1.920 | 58 | hook | tooth_lock | right row tooth y=-13.5 | 0.42 | lift 0.036, delta -0.072 |
| 2.014 | 60 | hook | tooth_lock | left row tooth y=-13.0 | 0.42 | lift 0.008, delta +0.073 |
| 2.106 | 63 | hook | tooth_lock | right row tooth y=-12.5 | 0.42 | lift 0.002, delta +0.035 |
| 2.199 | 66 | hook | tooth_lock | left row tooth y=-12.0 | 0.42 | lift 0.005, delta -0.006 |
| 2.291 | 69 | hook | tooth_lock | right row tooth y=-11.5 | 0.42 | lift 0.031, delta -0.048 |
| 2.384 | 72 | hook | tooth_lock | left row tooth y=-11.0 | 0.42 | lift 0.035, delta -0.089 |
| 2.477 | 74 | hook | tooth_lock | right row tooth y=-10.5 | 0.42 | lift 0.004, delta +0.053 |
| 2.571 | 77 | hook | tooth_lock | left row tooth y=-10.0 | 0.42 | lift 0.001, delta +0.021 |
| 2.666 | 80 | hook | tooth_lock | right row tooth y=-9.5 | 0.42 | lift 0.001, delta -0.002 |
| 2.764 | 83 | hook | tooth_lock | left row tooth y=-9.0 | 0.42 | lift 0.011, delta -0.014 |
| 2.864 | 86 | hook | tooth_lock | right row tooth y=-8.5 | 0.42 | lift 0.010, delta -0.012 |
| 2.968 | 89 | hook | tooth_lock | left row tooth y=-8.0 | 0.42 | lift 0.000, delta +0.007 |
| 3.000 | 90 | wide | pullback_whoosh | air move under the camera pull-back | 0.16 |  |
| 3.073 | 92 | wide | tooth_lock | right row tooth y=-7.5 | 0.16 | lift 0.002, delta +0.032 |
| 3.173 | 95 | wide | tooth_lock | left row tooth y=-7.0 | 0.16 | lift 0.002, delta +0.032 |
| 3.268 | 98 | wide | tooth_lock | right row tooth y=-6.5 | 0.16 | lift 0.000, delta +0.006 |
| 3.359 | 101 | wide | tooth_lock | left row tooth y=-6.0 | 0.16 | lift 0.029, delta -0.044 |
| 3.447 | 103 | wide | tooth_lock | right row tooth y=-5.5 | 0.16 | lift 0.009, delta +0.077 |
| 3.532 | 106 | wide | tooth_lock | left row tooth y=-5.0 | 0.16 | lift 0.005, delta -0.006 |
| 3.616 | 108 | wide | tooth_lock | right row tooth y=-4.5 | 0.16 | lift 0.014, delta +0.096 |
| 3.698 | 111 | wide | tooth_lock | left row tooth y=-4.0 | 0.16 | lift 0.010, delta -0.012 |
| 3.779 | 113 | wide | tooth_lock | right row tooth y=-3.5 | 0.16 | lift 0.008, delta +0.075 |
| 3.859 | 116 | wide | tooth_lock | left row tooth y=-3.0 | 0.16 | lift 0.032, delta -0.051 |
| 3.938 | 118 | wide | tooth_lock | right row tooth y=-2.5 | 0.16 | lift 0.001, delta +0.027 |
| 4.016 | 120 | wide | tooth_lock | left row tooth y=-2.0 | 0.16 | lift 0.015, delta +0.103 |
| 4.094 | 123 | wide | tooth_lock | right row tooth y=-1.5 | 0.16 | lift 0.025, delta -0.035 |
| 4.173 | 125 | wide | tooth_lock | left row tooth y=-1.0 | 0.16 | lift 0.002, delta +0.039 |
| 4.251 | 128 | wide | tooth_lock | right row tooth y=-0.5 | 0.16 | lift 0.033, delta -0.099 |
| 4.330 | 130 | wide | tooth_lock | left row tooth y=+0.0 | 0.16 | lift 0.018, delta -0.023 |
| 4.409 | 132 | wide | tooth_lock | right row tooth y=+0.5 | 0.16 | lift 0.005, delta +0.057 |
| 4.489 | 135 | wide | tooth_lock | left row tooth y=+1.0 | 0.16 | lift 0.035, delta -0.068 |
| 4.570 | 137 | wide | tooth_lock | right row tooth y=+1.5 | 0.16 | lift 0.001, delta +0.022 |
| 4.653 | 140 | wide | tooth_lock | left row tooth y=+2.0 | 0.16 | lift 0.036, delta -0.084 |
| 4.737 | 142 | wide | tooth_lock | right row tooth y=+2.5 | 0.16 | lift 0.001, delta +0.020 |
| 4.823 | 145 | wide | tooth_lock | left row tooth y=+3.0 | 0.16 | lift 0.034, delta -0.059 |
| 4.912 | 147 | wide | tooth_lock | right row tooth y=+3.5 | 0.16 | lift 0.007, delta +0.066 |
| 5.004 | 150 | wide | tooth_lock | left row tooth y=+4.0 | 0.16 | lift 0.001, delta +0.021 |
| 5.100 | 153 | wide | tooth_lock | right row tooth y=+4.5 | 0.16 | lift 0.000, delta -0.000 |
| 5.201 | 156 | wide | tooth_lock | left row tooth y=+5.0 | 0.16 | lift 0.000, delta +0.006 |
| 5.309 | 159 | wide | tooth_lock | right row tooth y=+5.5 | 0.16 | lift 0.003, delta +0.041 |
| 5.427 | 163 | wide | tooth_lock | left row tooth y=+6.0 | 0.16 | lift 0.021, delta -0.027 |
| 5.558 | 167 | wide | tooth_lock | right row tooth y=+6.5 | 0.16 | lift 0.023, delta -0.032 |
| 5.712 | 171 | wide | tooth_lock | left row tooth y=+7.0 | 0.16 | lift 0.002, delta +0.034 |
| 5.915 | 177 | wide | tooth_lock | right row tooth y=+7.5 | 0.16 | lift 0.001, delta +0.030 |
| 6.000 | 180 | cutaway | zip_rasp | until 10.00 s; filtered-noise rasp, grains at tooth-pass rate | 0.20 |  |
| 6.000 | 180 | cutaway | slider_scrape | until 14.00 s; low resonant scrape of slider body on tape | 0.07 |  |
| 6.000 | 180 | cutaway | cut_tick | cut to cutaway | 0.22 |  |
| 6.237 | 187 | cutaway | tooth_lock | left row tooth y=+8.0 | 0.34 | lift 0.000, delta +0.005 |
| 6.350 | 190 | cutaway | xray_shimmer | slider shell turns see-through | 0.10 |  |
| 6.618 | 199 | cutaway | tooth_lock | right row tooth y=+8.5 | 0.34 | lift 0.015, delta -0.019 |
| 7.066 | 212 | cutaway | tooth_lock | left row tooth y=+9.0 | 0.34 | lift 0.000, delta -0.000 |
| 7.607 | 228 | cutaway | tooth_lock | right row tooth y=+9.5 | 0.34 | lift 0.000, delta +0.006 |
| 8.265 | 248 | cutaway | tooth_lock | left row tooth y=+10.0 | 0.34 | lift 0.001, delta -0.001 |
| 9.026 | 271 | cutaway | tooth_lock | right row tooth y=+10.5 | 0.34 | lift 0.004, delta -0.005 |
| 9.789 | 294 | cutaway | tooth_lock | left row tooth y=+11.0 | 0.34 | lift 0.007, delta -0.008 |
| 10.000 | 300 | slowmo | zip_rasp | until 14.00 s; filtered-noise rasp, grains at tooth-pass rate | 0.11 |  |
| 10.000 | 300 | slowmo | cut_tick | cut to slow-mo close-up | 0.18 |  |
| 10.455 | 314 | slowmo | tooth_lock | right row tooth y=+11.5 | 0.55 | lift 0.008, delta -0.010 |
| 11.059 | 332 | slowmo | tooth_lock | left row tooth y=+12.0 | 0.55 | lift 0.006, delta -0.007 |
| 11.662 | 350 | slowmo | tooth_lock | right row tooth y=+12.5 | 0.55 | lift 0.003, delta -0.004 |
| 12.326 | 370 | slowmo | tooth_lock | left row tooth y=+13.0 | 0.55 | lift 0.004, delta -0.005 |
| 13.243 | 397 | slowmo | tooth_lock | right row tooth y=+13.5 | 0.55 | lift 0.000, delta +0.004 |
| 14.000 | 420 | pull | slider_park_clack | slider stops; cut to pull test | 0.30 |  |
| 14.400 | 432 | pull | fabric_stretch | cloth pulled taut | 0.22 |  |
| 14.450 | 434 | pull | pull_creak | stick-slip creak while the seam strains | 0.32 |  |
| 14.780 | 443 | pull | lock_tug_thud | first sideways tug: teeth take the load | 0.85 |  |
| 15.300 | 459 | pull | fabric_stretch | cloth pulled taut again | 0.22 |  |
| 15.350 | 460 | pull | pull_creak | stick-slip creak while the seam strains | 0.32 |  |
| 15.700 | 471 | pull | lock_tug_thud | second, harder tug | 0.95 |  |
| 16.400 | 492 | pull | fabric_settle | tension released, fabric settles | 0.24 |  |
| 17.000 | 510 | reverse | zip_rasp | until 21.00 s; filtered-noise rasp, grains at tooth-pass rate | 0.30 |  |
| 17.000 | 510 | reverse | slider_scrape | until 21.00 s; low resonant scrape of slider body on tape | 0.10 |  |
| 17.000 | 510 | reverse | cut_tick | cut to reverse | 0.18 |  |
| 17.050 | 512 | reverse | xray_shimmer | x-ray on | 0.08 |  |
| 17.137 | 514 | reverse | wedge_split | right row tooth y=+15.5 meets wedge | 0.30 | -0.005 from tip |
| 17.176 | 515 | reverse | tooth_unlock | right row tooth y=+13.5 | 0.16 | lift 0.010, delta -0.012 |
| 17.508 | 525 | reverse | wedge_split | left row tooth y=+15.0 meets wedge | 0.30 | -0.011 from tip |
| 17.542 | 526 | reverse | tooth_unlock | left row tooth y=+13.0 | 0.16 | lift 0.011, delta -0.013 |
| 17.832 | 535 | reverse | wedge_split | right row tooth y=+14.5 meets wedge | 0.30 | +0.002 from tip |
| 17.862 | 536 | reverse | tooth_unlock | right row tooth y=+12.5 | 0.16 | lift 0.000, delta +0.007 |
| 18.119 | 544 | reverse | wedge_split | left row tooth y=+14.0 meets wedge | 0.30 | +0.026 from tip |
| 18.146 | 544 | reverse | tooth_unlock | left row tooth y=+12.0 | 0.16 | lift 0.018, delta -0.024 |
| 18.379 | 551 | reverse | wedge_split | right row tooth y=+13.5 meets wedge | 0.30 | -0.024 from tip |
| 18.404 | 552 | reverse | tooth_unlock | right row tooth y=+11.5 | 0.16 | lift 0.006, delta -0.007 |
| 18.617 | 559 | reverse | wedge_split | left row tooth y=+13.0 meets wedge | 0.30 | +0.036 from tip |
| 18.640 | 559 | reverse | tooth_unlock | left row tooth y=+11.0 | 0.16 | lift 0.012, delta -0.014 |
| 18.838 | 565 | reverse | wedge_split | right row tooth y=+12.5 meets wedge | 0.30 | -0.011 from tip |
| 18.859 | 566 | reverse | tooth_unlock | right row tooth y=+10.5 | 0.16 | lift 0.000, delta +0.017 |
| 19.045 | 571 | reverse | wedge_split | left row tooth y=+12.0 meets wedge | 0.30 | -0.029 from tip |
| 19.065 | 572 | reverse | tooth_unlock | left row tooth y=+10.0 | 0.16 | lift 0.000, delta +0.005 |
| 19.239 | 577 | reverse | wedge_split | right row tooth y=+11.5 meets wedge | 0.30 | -0.016 from tip |
| 19.258 | 578 | reverse | tooth_unlock | right row tooth y=+9.5 | 0.16 | lift 0.001, delta +0.022 |
| 19.424 | 583 | reverse | wedge_split | left row tooth y=+11.0 meets wedge | 0.30 | +0.027 from tip |
| 19.442 | 583 | reverse | tooth_unlock | left row tooth y=+9.0 | 0.16 | lift 0.018, delta -0.023 |
| 19.599 | 588 | reverse | wedge_split | right row tooth y=+10.5 meets wedge | 0.30 | +0.003 from tip |
| 19.616 | 588 | reverse | tooth_unlock | right row tooth y=+8.5 | 0.16 | lift 0.030, delta -0.047 |
| 19.767 | 593 | reverse | wedge_split | left row tooth y=+10.0 meets wedge | 0.30 | +0.000 from tip |
| 19.783 | 593 | reverse | tooth_unlock | left row tooth y=+8.0 | 0.16 | lift 0.031, delta -0.050 |
| 19.927 | 598 | reverse | wedge_split | right row tooth y=+9.5 meets wedge | 0.30 | +0.021 from tip |
| 19.943 | 598 | reverse | tooth_unlock | right row tooth y=+7.5 | 0.16 | lift 0.022, delta -0.029 |
| 20.081 | 602 | reverse | wedge_split | left row tooth y=+9.0 meets wedge | 0.30 | -0.047 from tip |
| 20.096 | 603 | reverse | tooth_unlock | left row tooth y=+7.0 | 0.16 | lift 0.000, delta +0.013 |
| 20.229 | 607 | reverse | wedge_split | right row tooth y=+8.5 meets wedge | 0.30 | +0.014 from tip |
| 20.244 | 607 | reverse | tooth_unlock | right row tooth y=+6.5 | 0.16 | lift 0.025, delta -0.036 |
| 20.372 | 611 | reverse | wedge_split | left row tooth y=+8.0 meets wedge | 0.30 | -0.020 from tip |
| 20.386 | 612 | reverse | tooth_unlock | left row tooth y=+6.0 | 0.16 | lift 0.004, delta +0.048 |
| 20.511 | 615 | reverse | wedge_split | right row tooth y=+7.5 meets wedge | 0.30 | -0.040 from tip |
| 20.524 | 616 | reverse | tooth_unlock | right row tooth y=+5.5 | 0.16 | lift 0.002, delta +0.033 |
| 20.645 | 619 | reverse | wedge_split | left row tooth y=+7.0 meets wedge | 0.30 | -0.044 from tip |
| 20.658 | 620 | reverse | tooth_unlock | left row tooth y=+5.0 | 0.16 | lift 0.002, delta +0.033 |
| 20.775 | 623 | reverse | wedge_split | right row tooth y=+6.5 meets wedge | 0.30 | -0.032 from tip |
| 20.788 | 624 | reverse | tooth_unlock | right row tooth y=+4.5 | 0.16 | lift 0.004, delta +0.048 |
| 20.901 | 627 | reverse | wedge_split | left row tooth y=+6.0 meets wedge | 0.30 | -0.006 from tip |
| 20.914 | 627 | reverse | tooth_unlock | left row tooth y=+4.0 | 0.16 | lift 0.033, delta -0.056 |
| 21.000 | 630 | compare | split_whoosh | split-screen slides in | 0.20 |  |
| 21.420 | 643 | compare | split_clack | divider lands | 0.30 |  |
| 21.620 | 649 | compare | open_rasp | short rasp under OPEN label | 0.16 |  |
| 22.220 | 667 | compare | closed_click | tooth lock under CLOSED label | 0.32 |  |
| 22.300 | 669 | compare | closed_click | second lock | 0.26 |  |
| 22.900 | 687 | compare | split_whoosh | OPEN panel expands to full frame | 0.18 |  |
| 23.400 | 702 | compare | fabric_settle | soft settle into the loop seam | 0.12 |  |

Totals: 134 events; 65 tooth locks, 20 tooth unlocks, 20 wedge splits.
