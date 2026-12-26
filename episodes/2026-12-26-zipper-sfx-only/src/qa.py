"""QA + delivery: ffprobe report, audio stats, contact sheet, black/frozen-frame scan, loop-seam diff,
900 KB split parts with SHA256SUMS and a verified reassembly.

python qa.py FINAL_MP4 EPISODE_DIR
"""
import hashlib, json, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M  # noqa: E402

mp4, ep = sys.argv[1], sys.argv[2]
W, H = 1080, 1920


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout + r.stderr


# ---- ffprobe
probe = run(['ffprobe', '-hide_banner', '-show_format', '-show_streams', mp4])
open(os.path.join(ep, 'ffprobe.txt'), 'w').write(probe)

# ---- audio stats
A = []
A.append('== ebur128 (peak=true) summary ==\n' + run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-']).split('Summary:')[-1])
ln = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'])
A.append('== loudnorm (measurement pass, I=-14 TP=-1 target) ==\n' + ln[ln.rfind('{'):ln.rfind('}') + 1])
vd = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'volumedetect', '-f', 'null', '-'])
A.append('== volumedetect ==\n' + '\n'.join(l for l in vd.splitlines() if 'volumedetect' in l))
ast = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'astats=measure_perchannel=Peak_level+RMS_level+Number_of_samples+Flat_factor+Peak_count+DC_offset', '-f', 'null', '-'])
A.append('== astats ==\n' + '\n'.join(l for l in ast.splitlines() if 'Parsed_astats' in l))
sd = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'silencedetect=noise=-50dB:d=1.5', '-f', 'null', '-'])
sil = [l for l in sd.splitlines() if 'silence_' in l]
A.append('== silencedetect (noise=-50dB, d=1.5s) ==\n' + ('\n'.join(sil) if sil else 'no silent stretch >= 1.5 s below -50 dBFS'))
# short-term loudness profile (0.5 s windows) to show coverage
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32)
win = 24000
prof = [20 * np.log10(np.sqrt(np.mean(x[i:i + win] ** 2)) + 1e-9) for i in range(0, len(x) - win + 1, win)]
A.append('== RMS per 0.5 s window (dBFS, mono fold) ==\n' + ' '.join(f'{v:.0f}' for v in prof) + f'\nquietest window: {min(prof):.1f} dBFS')
open(os.path.join(ep, 'audio-stats.txt'), 'w').write('\n\n'.join(A) + '\n')

# ---- decode all frames at low res for scans
dec = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'scale=270:480', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(dec, np.uint8).reshape(-1, 480, 270, 3).astype(np.float32)
luma = fr.mean(axis=(1, 2, 3))
diffs = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2, 3))
black = [int(i) for i in np.nonzero(luma < 16)[0]]
frozen = [int(i + 1) for i in np.nonzero(diffs < 0.05)[0]]
seam = float(np.abs(fr[0] - fr[-1]).mean())
seam_ref = float(np.median(diffs))
scan = {'frames_decoded': int(len(fr)), 'mean_luma_min': float(luma.min()), 'mean_luma_max': float(luma.max()),
        'black_frames(<16 mean)': black, 'frozen_frames(diff<0.05)': frozen,
        'min_consecutive_diff': float(diffs.min()), 'median_consecutive_diff': seam_ref,
        'loop_seam_diff_frame0_vs_last': seam}
json.dump(scan, open(os.path.join(ep, 'qa-scan.json'), 'w'), indent=1)
print(json.dumps(scan, indent=1))

# ---- contact sheet: every 1 s (and the last frame), labelled
times = [i * 1.0 for i in range(24)] + [(M.NFRAMES - 1) / M.FPS]
cw, ch = 216, 384
cols = 7
rows = (len(times) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (cw + 8) + 8, rows * (ch + 44) + 8), (24, 24, 26))
fnt = ImageFont.truetype('/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf', 22)
d = ImageDraw.Draw(sheet)
for k, t in enumerate(times):
    f = min(M.NFRAMES - 1, int(round(t * M.FPS)))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'select=eq(n\\,{f})', '-vframes', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (W, H), raw).resize((cw, ch), Image.LANCZOS)
    x0 = 8 + (k % cols) * (cw + 8); y0 = 8 + (k // cols) * (ch + 44)
    sheet.paste(im, (x0, y0))
    d.text((x0 + 4, y0 + ch + 6), f'{t:05.2f}s  f{f:03d}  {M.beat(t)}', font=fnt, fill=(240, 230, 210))
sheet.save(os.path.join(ep, 'contact-sheet.png'))

# ---- split parts + hashes + verified reassembly
def sha(b):
    return hashlib.sha256(b).hexdigest()


data = open(mp4, 'rb').read()
PART = 900_000   # 900 kB (decimal), so every part is <= 900 KB under either convention
parts_dir = os.path.join(ep, 'parts'); os.makedirs(parts_dir, exist_ok=True)
for fn in os.listdir(parts_dir):
    if fn.startswith('zipper-sfx-only.mp4.part'):
        os.remove(os.path.join(parts_dir, fn))
lines = [f'{sha(data)}  zipper-sfx-only.mp4']
names = []
for i in range(0, len(data), PART):
    nm = f'zipper-sfx-only.mp4.part{i // PART + 1:03d}'
    chunk = data[i:i + PART]
    open(os.path.join(parts_dir, nm), 'wb').write(chunk)
    lines.append(f'{sha(chunk)}  parts/{nm}')
    names.append(nm)
open(os.path.join(ep, 'SHA256SUMS.txt'), 'w').write('\n'.join(lines) + '\n')
re = b''.join(open(os.path.join(parts_dir, n), 'rb').read() for n in names)
ok = sha(re) == sha(data)
print('parts', len(names), 'max part bytes', max(len(open(os.path.join(parts_dir, n), 'rb').read()) for n in names))
print('reassembly sha256 match:', ok, sha(re))
if not ok:
    raise SystemExit('REASSEMBLY HASH MISMATCH')
