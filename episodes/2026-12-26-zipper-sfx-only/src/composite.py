"""2D finishing pass: upscale renders to 1080x1920, OPEN/CLOSED split-screen, text cues, pull arrows,
film grain + vignette, then encode H.264 + AAC with ffmpeg (frames are piped, nothing extra on disk).

python composite.py FRAMES_DIR AUDIO_WAV OUT_MP4 [--only f0:f1 --png DIR]   (--png writes stills instead)
FRAMES_DIR holds main/, open/, closed/ from scene.py.
"""
import argparse, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M  # noqa: E402

W, H = 1080, 1920
FONT_PATH = '/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf'
SAFE_X = 90          # side margin
CUE_Y = 300          # top of cue block (clear of platform top UI, well above bottom UI zone)


def font(size, weight=800):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


FONT = font(80)


def wrap(text, fnt, maxw):
    words = text.split()
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    if d.textlength(text, font=fnt) <= maxw:
        return [text]
    best = None
    for i in range(1, len(words)):   # balanced two-line split
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        w = max(d.textlength(a, font=fnt), d.textlength(b, font=fnt))
        if w <= maxw and (best is None or w < best[0]):
            best = (w, [a, b])
    return best[1] if best else [text]


def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def draw_cue(img, text, alpha, rise, center_y=None):
    lines = wrap(text, FONT, W - 2 * SAFE_X - 60)
    d0 = ImageDraw.Draw(img)
    lh = 98
    widths = [d0.textlength(l, font=FONT) for l in lines]
    bw = int(max(widths)) + 70; bh = lh * len(lines) + 44
    x0 = (W - bw) // 2
    y0 = (CUE_Y if center_y is None else int(center_y - bh / 2)) + int(rise)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=34, fill=(18, 20, 22, int(150 * alpha)))
    for i, (l, w) in enumerate(zip(lines, widths)):
        tx = (W - w) / 2; ty = y0 + 18 + i * lh
        d.text((tx + 3, ty + 4), l, font=FONT, fill=(0, 0, 0, int(140 * alpha)))
        d.text((tx, ty), l, font=FONT, fill=(250, 244, 230, int(255 * alpha)))
    img.alpha_composite(layer)


def draw_arrows(img, k):
    """Pull-test force arrows at both fabric edges, pointing outward."""
    if k <= 0.01: return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    a = int(225 * min(1, k))
    off = 26 * k
    for sd in (-1, 1):
        cx = W / 2 + sd * (330 + off); cy = 1180
        L = 150; t = 30
        x_in = cx - sd * L / 2; x_out = cx + sd * L / 2
        d.rounded_rectangle([min(x_in, x_out - sd * 40), cy - t / 2, max(x_in, x_out - sd * 40), cy + t / 2], radius=12,
                            fill=(250, 244, 230, a))
        d.polygon([(x_out, cy), (x_out - sd * 62, cy - 48), (x_out - sd * 62, cy + 48)], fill=(250, 244, 230, a))
    sh = layer.filter(ImageFilter.GaussianBlur(6))
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(sh.getchannel('A').point(lambda v: v * 0.5))
    img.alpha_composite(shadow); img.alpha_composite(layer)


_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        _VIG = (1 - 0.30 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _VIG


def load(path):
    im = Image.open(path).convert('RGB')
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return im


def frame(fd, f):
    t = f / M.FPS
    hs = M.split_top_height(t)
    if hs is None:
        base = load(os.path.join(fd, 'main', f'{f:04d}.png'))
        div = None
    else:
        hs = int(round(hs))
        op = load(os.path.join(fd, 'open', f'{f:04d}.png'))
        if hs >= H:
            base = op; div = None
        else:
            cl = load(os.path.join(fd, 'closed', f'{f:04d}.png'))
            base = Image.new('RGB', (W, H))
            o = (H - hs) // 2
            base.paste(op.crop((0, o, W, o + hs)), (0, 0))
            hb = H - hs; ob = (H - hb) // 2
            base.paste(cl.crop((0, ob, W, ob + hb)), (0, hs))
            div = hs
    img = base.convert('RGBA')
    if div is not None:
        d = ImageDraw.Draw(img)
        d.rectangle([0, div - 5, W, div + 5], fill=(250, 244, 230, 255))
    draw_arrows(img, M.strain(t) if 14.0 <= t < 17.0 else 0.0)
    for (a, b, text) in M.TEXT_CUES:
        if a <= t < b:   # fades finish inside [a, b), so no cue bleeds across a cut
            fi = smooth((t - a) / 0.22); fo = 1 - smooth((t - (b - 0.22)) / 0.22)
            al = min(fi, fo)
            if al > 0.003:
                cy = None
                if text.startswith('Open.') and div is not None:
                    cy = div
                draw_cue(img, text, al, (1 - fi) * 24, cy)
    # grain + vignette
    arr = np.asarray(img.convert('RGB')).astype(np.float32)
    rng = np.random.default_rng(1000 + f)
    g = rng.normal(0, 1.8, (H // 2, W // 2)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    arr = arr * vignette() + g
    return np.clip(arr, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('frames'); ap.add_argument('audio'); ap.add_argument('out')
    ap.add_argument('--only', default=None); ap.add_argument('--png', default=None)
    a = ap.parse_args()
    f0, f1 = (0, M.NFRAMES) if a.only is None else (int(v) for v in a.only.split(':'))
    if a.png:
        os.makedirs(a.png, exist_ok=True)
        for f in range(f0, f1):
            Image.fromarray(frame(a.frames, f)).save(os.path.join(a.png, f'{f:04d}.png'))
        return
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(M.FPS),
           '-i', '-', '-i', a.audio,
           '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-x264-params', 'keyint=60:min-keyint=30', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
           '-t', f'{M.DUR:.3f}', '-movflags', '+faststart', a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(a.frames, f).tobytes())
        if f % 60 == 0:
            print('frame', f, flush=True)
    p.stdin.close(); p.wait()
    if p.returncode:
        raise SystemExit('ffmpeg failed')


if __name__ == '__main__':
    main()
