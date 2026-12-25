# Why Does This Sea Otter Keep a Rock Under Her Arm?

Dusk Facts pixel-art vertical short. Private review copy: **not posted or published anywhere.**

| | |
|---|---|
| File | `otter-rock.mp4` (stored here as 6 parts, each ≤ 5,000,000 bytes) |
| Video | H.264, 1080×1920, 30 fps, 1368 frames, yuv420p, faststart |
| Audio | AAC 48 kHz stereo, 192 kb/s, mastered to −15.0 LUFS-I, −1.55 dBTP before AAC |
| Duration | 45.600 s |
| Size | 27,173,062 bytes |

## Reassemble

```bash
cd episodes/otter-rock/video
cat otter-rock.mp4.part01 otter-rock.mp4.part02 otter-rock.mp4.part03 \
    otter-rock.mp4.part04 otter-rock.mp4.part05 otter-rock.mp4.part06 > otter-rock.mp4
sha256sum otter-rock.mp4   # must match the full-file hash below
```

On Windows (cmd): `copy /b otter-rock.mp4.part01+otter-rock.mp4.part02+otter-rock.mp4.part03+otter-rock.mp4.part04+otter-rock.mp4.part05+otter-rock.mp4.part06 otter-rock.mp4`

## SHA-256

```
6b593fc7af40485dd79613e5a5ff20a4ba9466f4f242497bc7797347716f1980  otter-rock.mp4 (full)
d6799c5292f14eef5288f267ec5dae49e40b2a72dd5603b5bd859219ceb91ef9  otter-rock.mp4.part01
20980c0f8a26d8d0c50f0e2aa353738314421d35723da90b2c29070ca970009d  otter-rock.mp4.part02
9c8c4da9cb82eb951e2b8a323d6f6846260d49a7558273c2bff7db5d8248609e  otter-rock.mp4.part03
3103a79dd894b165add8c0087289e8956214ee7bdda2b4eb05e8c1c9263a6d83  otter-rock.mp4.part04
ddbafa1f56372f1796063d9c54ad42509f1cd31c7d39f10e4ec08a51269480dc  otter-rock.mp4.part05
fb012d9a13f7e3a2c3df903777a0f4e3693f607d2671b4d1f67e6e57fc2b8033  otter-rock.mp4.part06
```

## How it was made

- **Picture**: `source/render.py` is a procedural pixel-art renderer (Python, NumPy, Pillow). It follows the
  `duskfacts-pixel-motion` skill: 360×640 art grid, aliased shapes, a fixed 4×4 Bayer dither, and fur, rock speckle
  and stripe marks seeded in each object's local space. Each frame is enlarged exactly 3× with nearest-neighbour
  sampling, and captions and type are drawn after the enlargement. Time is frame/30 everywhere. The palette and
  character come from the otter kit's `art/Otter-Dusk.png`. The art was used as a reference only and is not animated
  directly. The stone's white quartz stripe sits in rock space, so it can be followed through the tuck, the pocket,
  the anvil and the return to the pocket.
- **Voice**: edge-tts `en-US-AndrewNeural` at rate −6% (`source/tts.py`), one clip per line, with word boundaries
  saved in `source/vo/*.json`. `source/timing.py` places the clips (first word at 0.400 s) and writes the
  word-by-word captions to `source/captions.json` and `source/captions.srt`.
- **Sound**: 47 original, locally synthesized effects (`source/sound.json`, built by `source/make_sound.py`) from the
  otter kit's `synth-sfx.mjs`: water and kelp air bed, tuck, sand digging, floating bob, rock on chest, three clam
  knocks, a slow-motion whoosh, the crack on the decisive 3rd hit and a gentle splash. There are no samples and no
  music. Effects were ducked under the voice with the kit's `mix-voice.mjs` (+5 dB effects). Provenance is in
  `source/audio/sfx-provenance.json`.
- **Facts**: loose underarm skin pouches and chest anvils (Monterey Bay Aquarium, Aquarium of the Pacific).
  196 radio-tagged southern sea otters, with tool use linked to less tooth damage (Law et al., *Science* 2024,
  PMID 38753790). The stripe, this otter and the tap count are illustrative.
- `frame-check.png`: readability frames from the final file (hook, tuck, pocket, dig, strikes 1 and 3, fact, return
  to pocket, end card).

## Re-render

```bash
python -m venv .venv && .venv/bin/pip install edge-tts numpy pillow
# needs ffmpeg/ffprobe; render.py looks for ../.bin/ffmpeg relative to its folder: edit the path if yours differs
cd source
python tts.py && python timing.py && python make_sound.py
node <otter-kit>/tools/synth-sfx.mjs sound.json audio/sfx
python render.py stills 1.5 8.8 25.6 33.8 43.5
python render.py video 0 1368 picture.mp4   # or split the range across processes and concat
```
