# What if gravity turned off for one minute?

A 44.7 s **vertical** (1080 x 1920, 9:16, 30 fps) What If episode for Instagram Reels and YouTube Shorts. The premise is the
first spoken line and the title card; then second one (fun), the first fact, ten seconds, sixty seconds, the twist
(gravity comes back) and the closing line.

| | |
|---|---|
| Composition | `GravityOff` (and `GravityOffBoard`) |
| Slug | `gravity-off` |
| Final file | `studio/out/gravity-off/gravity-off-final.mp4` (1080x1920, 30 fps, H.264 + AAC, -14 LUFS) |
| Subtitles | `studio/out/gravity-off/gravity-off.srt` (also burned in, see below) |
| Storyboard | `studio/out/gravity-off/storyboard.jpg` |

## The facts (sources and working in `episode.json` → `science`)

At the equator, with gravity off and ignoring the air, a free body keeps going in a straight line at the ground's
465 m/s while the surface curves away: h = 1/2 w² R t², with w² R = 0.0339 m/s².

- 1 s: 1.7 cm. 10 s: 1.7 m. 60 s: 61 m (about twenty storeys of 3 m).
- Falling 61 m when gravity returns: 124.6 km/h with no air, about 113 km/h with the drag of a belly-down skydiver. Over 100 km/h
  either way.

It is a first-order estimate for a free body: the real atmosphere and the rock would not stay put either, and the effect
shrinks with latitude (cos²). The script says "on the equator" and the narration stays with the three numbers.

## Vertical format: what changed in the engine

- `defineEpisode` takes `width` and `height` (default 1920 x 1080). `Root.tsx` registers the composition at that size;
  the storyboard (`stills.mjs`, `board.py`) follows it (the sheet uses narrower cells and six columns for portrait).
- `camV(cx, cy, zoom)` is the camera for the 1080 x 1920 frame. The 1920 x 1080 sets (Kitchen, Rooftop) work in it at zoom
  1.5 or more; shots can also be drawn natively in 1080 x 1920 (`TallCity`, the stopwatch, the shoe macro).
- `engine/vertical.tsx`: `SAFE` (y 260..1480, x 80..940: the platforms' top bar, bottom caption/sound strip and the action
  buttons on the right), `VTitleCard` (four stacked lines), `VChip` (the GRAVITY OFF clock pill), `VRuler`, `VReadout`,
  `LiquidBall`, `Streaks`.
- `engine/captions.tsx`: burned-in captions, four words at a time, the spoken word in orange, at y 1370 (inside SAFE).
  Turn them off by removing `captions` in `index.tsx`.
- `Schematic` takes `vertical` (taller grid, corner marks at the 1080 x 1920 corners).

## Reproduce

Same steps as the Moon episode, no ElevenLabs key needed (0 credits):

```bash
cd studio && npm install
S=../scripts
python $S/voice.py gravity-off      # free edge-tts voice, word timings
python $S/plan.py  gravity-off
node   $S/stills.mjs gravity-off && python $S/board.py gravity-off
python $S/sfx.py   gravity-off      # library clips + synthesised music_float (scripts/synth.py)
python $S/mixcheck.py gravity-off
python $S/master.py gravity-off     # about 7 minutes at 1080 x 1920
python $S/subtitles.py gravity-off
```

Needs ffmpeg and ffprobe on the PATH, Python 3.9+ with `numpy`, `Pillow` and `edge-tts`.

## Still to improve

- The voice is flatter than an ElevenLabs take, and the free voice differs slightly on every new recording.
- Some effects sit within 3 dB of the voice on the turn ("Then gravity comes back") and the landing, on purpose.
- Mixed by measurement, not by ear. Check the first second on the phone: the title is up from frame 2, the voice starts
  at 0.1 s.
