#!/bin/bash
# Reproduce the episode end to end.
# Needs: Python 3.11 with bpy==4.2.0, numpy, scipy, pillow, shapely; ffmpeg + ffprobe on PATH;
# Noto Sans variable font at /usr/share/fonts/google-noto-vf/NotoSans[wght].ttf.
# On a headless Linux box bpy also needs libGL/libGLX/libOpenGL, libSM, libICE, libXt, libXxf86vm.
#
#   bash src/build.sh WORK_DIR        (WORK_DIR holds frames + intermediate audio, ~0.7 GB)
#
# Rendering is resumable: re-run and finished frames are skipped.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EP="$(dirname "$HERE")"
WORK="${1:-$EP/.work}"
PY="${PYTHON:-python3}"
mkdir -p "$WORK"

# 1. 3D render (Blender 4.2 bpy, Cycles CPU, 720x1280, 10 samples + OpenImageDenoise)
$PY "$HERE/scene.py" --mode main   --frames 0:630   --out "$WORK/frames/main"   --scale 0.6667 --samples 10
$PY "$HERE/scene.py" --mode open   --frames 630:720 --out "$WORK/frames/open"   --scale 0.6667 --samples 10
$PY "$HERE/scene.py" --mode closed --frames 630:711 --out "$WORK/frames/closed" --scale 0.6667 --samples 10

# 2. synthesised SFX, mastered to -14 LUFS with true peak checked after AAC encoding
$PY "$HERE/audio.py" "$WORK/build"

# 3. composite (upscale to 1080x1920, split-screen, text, grain/vignette) + encode
$PY "$HERE/composite.py" "$WORK/frames" "$WORK/build/sfx_master.wav" "$EP/zipper-sfx-only.mp4"

# 4. QA reports, contact sheet, split parts + SHA256SUMS, cue sheet
$PY "$HERE/qa.py" "$EP/zipper-sfx-only.mp4" "$EP"
$PY "$HERE/cuesheet.py" "$WORK/build" "$EP"
cp "$WORK/build/sfx_events.json" "$WORK/build/master.json" "$EP/"
