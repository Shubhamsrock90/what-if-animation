# What if the Moon disappeared?

A 46 s What If episode. The premise is the first line, spoken and on the title card ("What if the Moon disappeared?"), then
the Moon goes out, three real facts land (each followed by "That's real."), and the last line turns it into a thing to
look at tonight.

| | |
|---|---|
| Composition | `MoonGone` (and `MoonGoneBoard` for the storyboard) |
| Slug | `moon-disappeared` |
| Final file | `studio/out/moon-disappeared/moon-disappeared-final.mp4` (1920x1080, 30 fps, -14 LUFS) |
| Subtitles | `studio/out/moon-disappeared/moon-disappeared.srt` (sidecar, for the upload) |
| Storyboard | `studio/out/moon-disappeared/storyboard.jpg` |

## The three facts (sources in `episode.json` → `science`)

1. About 1.3 s of light is still on its way: 384,400 km / 299,792 km/s = 1.28 s (NASA, Moon facts).
2. The Moon's tidal pull is 2.21 times the Sun's, so without it the average tide would fall by more than half
   (first-order estimate: local tides also depend on coastlines).
3. Earth's tilt varies by only about 2.4 degrees (22.1 to 24.5) with the Moon; simulations without it find the tilt
   wanders chaotically over millions of years (Laskar and Robutel 1993; Lissauer, Barnes and Chambers 2012).

## Reproduce

Needs the setup in the root `README.md` (Node 18+, ffmpeg and ffprobe on the PATH, Python 3.9+ with `numpy` and
`Pillow`). This episode was made **without an ElevenLabs key**, so it uses the free fallbacks (`pip install edge-tts`):

```bash
cd studio && npm install
S=../scripts
python $S/voice.py moon-disappeared      # no key -> free edge-tts voice (en-US-AndrewNeural) with word timings
python $S/plan.py  moon-disappeared      # cuts on the words -> timeline.json, out/<slug>/shotlist.md
node   $S/stills.mjs moon-disappeared    # storyboard stills
python $S/board.py moon-disappeared      # out/moon-disappeared/storyboard.jpg
python $S/sfx.py   moon-disappeared      # library clips + numpy-synthesised ones (scripts/synth.py), mix levels
python $S/mixcheck.py moon-disappeared   # words the effects crowd
python $S/master.py moon-disappeared     # render (about 5 minutes), master to -14 LUFS
python $S/subtitles.py moon-disappeared  # the .srt
```

- With an `ELEVENLABS_API_KEY` (environment or `.env`), `voice.py` and `sfx.py` use ElevenLabs as before; force the free
  voice with `voice.py <slug> --provider free`. The voice, rate and pitch are in `episode.json` → `voice.free`.
- `public/moon-disappeared/voice_raw.mp3` is the committed take. Re-running `voice.py` reuses it only if
  `out/<slug>/voice_meta.json` exists; delete the take to record a new one (the free voice differs a little each time, and
  `plan.py` re-cuts on the new timings).
- Numbers in the script are spelled out ("one point three seconds") because the free voice returns word timings per
  spoken word.
- The night rooftop is `Rooftop` with `night`, `moon`, `moonlight` and `dim` (added for this episode). The park path, camp,
  beach, hourglass and season shots are drawn in `shots.tsx`.

## Cost

0 ElevenLabs credits. Sound: 18 clips from the shared library plus 5 synthesised (`night_air`, `waves`, `rumble`, `fire`,
`music_moon`). The synthesised clips are plain filtered noise and sines: swap in ElevenLabs clips by running `sfx.py`
with a key after deleting `library/sfx/synth/`.

## What I'd still improve

- The voice is a neural text-to-speech voice, flatter than the ElevenLabs take the skill is tuned for.
- A few effects still sit within 3 dB of the voice (listed by `mixcheck.py`): the Moon's pop on "Poof", and the turn's drone.
- Mixed levels were checked by measurement, not by ear.
