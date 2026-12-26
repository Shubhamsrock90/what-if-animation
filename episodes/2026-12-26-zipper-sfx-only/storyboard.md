# Storyboard: How a zipper works (SFX only, 24.0 s)

1080x1920, 30 fps, 720 frames. No voice and no music. The on-screen text and the synthesised SFX carry the story.
Contact sheet with real frames from the final MP4: `contact-sheet.png` (one frame every second plus the last frame).

**Design.** The geometry is original and procedural: jigsaw-style hook teeth (a mushroom head on a neck, plus
matching sockets cut into each side) in warm brass, two deep-teal woven tapes, an oatmeal canvas panel with
cream and terracotta stitching, a plum lining showing through the open slit, and a gunmetal slider with a pull tab.
In x-ray beats the slider shell fades to a ghost outline, and its channel walls and wedge glow terracotta.
The light is a soft warm key from upper left, a cool fill, and a warm backlight, with shallow depth of field.

**Motion model** (`src/motion.py`). The slider position `s(t)` drives everything. A tooth's state is a function of
`delta = y - s`:

| delta | tooth state |
|---|---|
| below -0.35 | locked, with a small damped bounce right after it seats |
| -0.35 to 0.4 | left row lifts and right row dips, straight up and down (the "unhook" or "drop in" zone) |
| 0.4 upward | rows spread outward along the channel angle |
| 1.6 upward | the wedge sits between the rows |

The same functions place every click in the soundtrack.

| Time | Shot | Action | Text cue | SFX cue |
|---|---|---|---|---|
| 0.0-3.0 | MACRO HOOK. Low macro looking up the chain, slow push-in. | Two separated tooth rows over the plum lining. The slider enters from the bottom of frame (about 1.5 s), and the first teeth zip together behind it. | **Two rows. One path.** (0.30-2.85) | Soft fabric air at 0.05. Zip rasp starts at 0.25 with grains at the tooth-pass rate. 22 tooth-lock clicks, panned L/R by row. The early ones happen while the slider is still below frame. Low slider scrape. |
| 3.0-6.0 | WIDE CONTEXT. Continuous pull-back from the macro to a top-down view of the whole zipper on the canvas panel, then a slow drift. | The slider runs up the panel at about 4.8 units/s and closes the eye-shaped slit. Bottom stop and top stops visible. | **The slider does the work** (3.45-5.85) | Pull-back whoosh at 3.0. Fast rasp. 31 dense, quiet tooth clicks (about 10/s). |
| 6.0-10.0 | CUTAWAY (cut). Three-quarter view tracking the slider. | The shell fades to x-ray (6.35-7.25). The terracotta channel walls and wedge appear, and the teeth funnel from wide apart, through the converging channels, to meshed. | **Channels squeeze teeth together** (6.45-9.85) | Cut tick at 6.0. X-ray shimmer at 6.35. Slower rasp. 7 tooth-lock clicks with a fuller body. |
| 10.0-14.0 | SLOW-MO INTERLOCK (cut). Extreme close at the throat exit. Shell kept at 85% x-ray. | The slider creeps at 0.6 units/s. Each head drops into the opposite row's sockets one at a time and does a small damped bounce. | **Each tooth locks in** (10.30-13.85) | Rasp ducked. 5 big resonant lock clicks at 10.455, 11.059, 11.662, 12.326 and 13.243, each followed 90 ms later by a soft "seat" tick for the bounce. |
| 14.0-17.0 | PULL TEST (cut). Overhead medium on the zipped section, slider parked. | The canvas is pulled sideways in two tugs (peaks 14.85 and 15.75). Tension wrinkles run across the fabric, the locked teeth take up their clearance and tremble, the seam holds, then it releases. Outward arrows show the force. | **Locked teeth share the load** (14.30-16.85) | Slider park clack at 14.0. Fabric stretch at 14.40 and 15.30. Stick-slip creak at 14.45 and 15.35. Lock-tug thuds at 14.78 and 15.70. Fabric settle at 16.40. |
| 17.0-21.0 | REVERSE WEDGE (cut). Opposite angle, looking down-chain from above the mouth. X-ray on from 17.05. | The slider runs back down at 2.5 units/s. Locked teeth unhook, reach the wedge tip and are pushed apart, one tooth at a time. | **Reverse: the wedge splits them** (17.30-20.85) | Cut tick at 17.0 and x-ray shimmer. Rasp. A dry unlock tick per tooth (20) plus a metallic wedge tick each time a tooth meets the wedge tip (20 wedge ticks). |
| 21.0-24.0 | COMPARISON + LOOP SEAM. The split-screen slides in by 21.45: the OPEN state (top) over the CLOSED state (bottom), both from the opening macro camera. At 22.9 the top panel expands to full frame. | The camera drifts back to the exact t=0 pose. The last frame matches the first (mean absolute pixel difference 1.46/255, compared with a median of 5.3 between consecutive frames). | **Open. Closed. Repeat.** (21.50-23.45, centred on the divider) | Split whoosh at 21.0. Divider clack at 21.42. Open rasp at 21.62. Two closed clicks at 22.22 and 22.30. Expand whoosh at 22.9. Fabric settle at 23.4 into the loop. |
