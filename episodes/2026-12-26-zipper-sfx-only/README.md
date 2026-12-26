# 2026-12-26: How a zipper works (SFX-only test)

This is a 24.0 s vertical explainer with no voice and no music. It uses original synthesized SFX and short text cues.
It is a standalone test. It does not use the What If Remotion/ElevenLabs pipeline elsewhere in this repo, and it is
not published anywhere.

| File | What it is |
|---|---|
| `zipper-sfx-only.mp4` | Final video: 1080x1920, 30 fps, H.264 High + AAC-LC stereo 48 kHz |
| `storyboard.md` | Beat table: time, shot, action, text cue, SFX cue |
| `cue-sheet.md` | Every text cue and every SFX event (134), with frame numbers and a model sync check |
| `contact-sheet.png` | Frames from the final MP4 every 1 s plus the last frame, labelled |
| `ffprobe.txt` | Full `ffprobe -show_format -show_streams` of the final |
| `audio-stats.txt` | ebur128, loudnorm measurement, volumedetect, astats, silencedetect, 0.5 s RMS profile |
| `qa-scan.json` | Black-frame, frozen-frame and loop-seam scan of all 720 decoded frames |
| `sfx_events.json`, `master.json` | Raw event list and mastering numbers from `src/audio.py` |
| `credits.md` | Tools, model, render time, reproduce and reassembly commands |
| `parts/`, `SHA256SUMS.txt` | The MP4 split into 900,000-byte parts, with hashes of the whole file and each part |
| `src/` | All source: `motion.py`, `scene.py`, `audio.py`, `composite.py`, `qa.py`, `cuesheet.py`, `build.sh` |

## QA (measured on the final MP4)

| Check | Result | Evidence |
|---|---|---|
| Duration, resolution, fps | PASS | 24.000 s, 1080x1920, 30/1, 720 frames |
| Codecs | PASS | h264 High yuv420p, aac LC stereo 48 kHz |
| Audio present, no voice or music | PASS | Every source is in `src/audio.py`. Checked by construction in code, not by listening. |
| Loudness about -14 LUFS | PASS | ebur128 I = -14.2 LUFS; ffmpeg loudnorm reads -14.54 |
| True peak at or below -1 dBTP, no clipping | PASS | ebur128 true peak -1.9 dBFS, loudnorm -1.89; sample peak -2.0 dB |
| No silence gap over 1.5 s | PASS | silencedetect at -50 dB/1.5 s finds none; quietest 0.5 s window is -43 dBFS |
| Teeth interlock without overlap | PASS | Seen on the contact sheet and full-res frame 345. The exact clearance is built into the geometry (sockets = opposite head + 0.035). |
| X-ray slider channels visible | PASS | 7-13 s and 18-20 s on the contact sheet |
| Text legible, not clipped | PASS | 80 px bold, 3-5 words, at most 2 lines, inside a 90 px side margin |
| No black or frozen frames | PASS | Minimum mean luma 80/255. Minimum frame-to-frame difference 0.43 (zero frames below 0.05). |
| Loop seam | PASS | Frame 0 vs frame 719: mean abs difference 1.46/255, compared with a median of 5.33 between consecutive frames |
| SFX aligned with visual beats | PASS (model-level) | At each click's nearest frame, the tooth's computed lift is at most 0.036 (thickness 0.45). Verified against the motion model, not by frame-by-frame image analysis. |
| Split reassembly hash | PASS | 19 parts, at most 900,000 bytes each. `cat` reassembly matches sha256 `bbf6f153…ba05`. |
