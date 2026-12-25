"""Dusk Facts: Why does this sea otter keep a rock under her arm?

Procedural pixel-art renderer (no browser needed). Every frame is drawn on a 360x640 art grid with
aliased polygons, a fixed Bayer dither and seeded, surface-fixed fur marks, then enlarged exactly 3x with
nearest-neighbour sampling. Captions, counter and end card are drawn after the enlargement so type stays sharp.
Palette sampled from the kit's art/Otter-Dusk.png. Time source is frame / 30 everywhere.

usage: python render.py stills t1 t2 ...       -> out/stills/*.png
       python render.py video start end out.mp4 -> silent H.264 segment of frames [start, end)
"""
import math, os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from timing import FPS, FRAMES, H1, H2, H3, words

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 360, 640
S = 3
FONT = os.path.join(HERE, "fonts", "Anton-Regular.ttf")
FONT2 = os.path.join(HERE, "fonts", "SpaceMono-Bold.ttf")
WORDS = words()

def hx(s):
    s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- palette (from Otter-Dusk.png)
C = {k: hx(v) for k, v in dict(
    fur_d="2a1a1c", fur="3e2824", fur_m="5a3a30", fur_l="7a5040", rim_o="e08848", rim_o2="ffb868",
    rim_b="4a8ad8", rim_b2="7cc4f0",
    head="9a7462", head_l="b89480", face="cdb49a", face_l="e2cfb6", muzzle="eadbc4", nose="141014",
    nose_l="5a5060", eye="120c10", glint="fff1c9", mouth="3a1c1c", whisk="f4ead8", inner="1a0e0e",
    ear="6a4a3e", paw="241616", paw_l="4a302c",
    rock="3a3a42", rock_d="26262e", rock_l="5a5a66", rock_h="8a8a98", stripe="f6f2e8",
    clam="efe0c4", clam_d="c98d55", clam_r="a86a3a", clam_s="fff6e2", meat="f2a07a", meat_d="c86a5a",
    kelp="8a7a22", kelp_d="5a5418", kelp_l="b8a838",
    ink="0a0a1a", ivory="fff1c9", gold="ffbf32", panel="141030",
).items()}

SKY = [hx(c) for c in ["ffd070", "ffb050", "f88848", "e0604e", "b8486a", "8a3a7a", "623072", "44266a", "301e5a", "1e1844"]]
SKY_D = [0, 6, 14, 26, 44, 70, 105, 150, 210, 300]
SEA = [hx(c) for c in ["d07a6a", "9a5478", "6a3e7a", "463270", "322a62", "242454", "1a1c46", "121638"]]
SEA_D = [0, 8, 22, 45, 80, 130, 200, 320]
UW = [hx(c) for c in ["4a5a9a", "3c4a8a", "323e78", "2a3268", "22285a", "1c204c", "161a40"]]
SAND = [hx(c) for c in ["9a7e7a", "7e6670", "645266", "4a3e58"]]

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
BAY = np.tile(BAYER, (H // 4, W // 4))

def ramp_img(dist, stops, cols):
    """dist: HxW float; piecewise ramp with ordered dither between neighbouring colours."""
    stops = np.array(stops, float); cols = np.array(cols, np.uint8)
    v = np.interp(dist, stops, np.arange(len(stops)))
    i = np.floor(v).astype(int); f = v - i
    i = np.clip(i + (f > BAY).astype(int), 0, len(cols) - 1)
    return cols[i]

# ---------------------------------------------------------------- easing / keyframes
def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def sm5(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def iv(t, a, b):
    return sm5((t - a) / (b - a)) if b > a else float(t >= a)
def lerp(a, b, u):
    if isinstance(a, tuple): return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u
def kf(t, keys, ease=sm5):
    """keys: [(time, value), ...] sorted; eased hold-to-hold interpolation."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1: return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]

def rng(seed):
    return np.random.default_rng(seed)

# ---------------------------------------------------------------- drawing context
def ic(col):
    return tuple(int(round(v)) for v in col)

class Ctx:
    def __init__(self, img, cam):
        self.img = img; self.d = ImageDraw.Draw(img)
        self.cx, self.cy, self.z = cam
        self.M = np.eye(3)  # local -> world
    def scr(self, pts):
        p = np.asarray(pts, float).reshape(-1, 2)
        p = p @ self.M[:2, :2].T + self.M[:2, 2]
        p = (p - [self.cx, self.cy]) * self.z + [W / 2, H / 2]
        return p
    def push(self, x, y, ang=0.0, sc=1.0):
        c, s = math.cos(ang), math.sin(ang)
        A = np.array([[c * sc, -s * sc, x], [s * sc, c * sc, y], [0, 0, 1]])
        old = self.M; self.M = old @ A; return old
    def pop(self, old): self.M = old
    def scale(self):
        return self.z * math.sqrt(abs(np.linalg.det(self.M[:2, :2])))
    def poly(self, pts, col):
        p = self.scr(pts)
        if len(p) >= 3: self.d.polygon([tuple(np.round(q)) for q in p], fill=ic(col))
    def ell(self, x, y, rx, ry, col, ang=0.0, n=None):
        n = n or max(14, min(64, int((rx + ry) * self.scale() * 0.5)))
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        c, s = math.cos(ang), math.sin(ang)
        ex, ey = rx * np.cos(a), ry * np.sin(a)
        self.poly(np.stack([x + ex * c - ey * s, y + ex * s + ey * c], 1), col)
    def rimmed(self, x, y, rx, ry, col, ang=0.0, rim=3, ro=None, rb=None):
        """dusk rim light: blue crescent screen-left, honey crescent screen-right."""
        self.ell(x - rim, y, rx, ry, rb or C["rim_b"], ang)
        self.ell(x + rim, y - 1, rx, ry, ro or C["rim_o"], ang)
        self.ell(x, y, rx, ry, col, ang)
    def line(self, pts, col, w=1.0):
        p = self.scr(pts)
        ww = max(1, int(round(w * self.scale())))
        self.d.line([tuple(np.round(q)) for q in p], fill=ic(col), width=ww)
    def capsule(self, a, b, r, col):
        a = np.array(a, float); b = np.array(b, float); v = b - a; L = np.hypot(*v) + 1e-6
        nrm = np.array([-v[1], v[0]]) / L * r
        self.poly([a + nrm, b + nrm, b - nrm, a - nrm], col)
        self.ell(a[0], a[1], r, r, col); self.ell(b[0], b[1], r, r, col)
    def dot(self, x, y, col, size=1):
        p = self.scr([(x, y)])[0]; k = max(1, int(round(size * self.scale())))
        X, Y = int(round(p[0])), int(round(p[1]))
        self.d.rectangle([X, Y, X + k - 1, Y + k - 1], fill=ic(col))

# ---------------------------------------------------------------- seeded surface detail
def strokes_in_ellipse(seed, n, rx, ry, lmin, lmax, ang_mu, ang_sd, cols):
    r = rng(seed); out = []
    while len(out) < n:
        x, y = r.uniform(-rx, rx), r.uniform(-ry, ry)
        if (x / rx) ** 2 + (y / ry) ** 2 > 0.9: continue
        a = r.normal(ang_mu, ang_sd) + 0.25 * x / rx
        L = r.uniform(lmin, lmax)
        out.append((x, y, x + L * math.cos(a), y + L * math.sin(a), cols[r.integers(len(cols))]))
    return out

BODY_RX, BODY_RY = 118, 175
BODY_STROKES = strokes_in_ellipse(11, 230, BODY_RX - 6, BODY_RY - 8, 6, 14, math.pi / 2, 0.35,
                                  [C["fur_d"], C["fur_m"], C["fur_d"], C["fur_l"]])
HEAD_STROKES = strokes_in_ellipse(12, 120, 76, 62, 3, 7, -math.pi / 2, 0.6,
                                  [C["head_l"], C["fur_m"], C["head_l"], C["face"]])
FACE_FLECKS = strokes_in_ellipse(13, 50, 56, 40, 2, 4, math.pi / 2, 0.8, [C["face_l"], C["head_l"]])
ROCK_SPECK = [(x, y) for x, y in rng(14).uniform(-1, 1, (60, 2)) if x * x + y * y < 0.8]
r_ = rng(15)
WATER_DASH = [(r_.uniform(-60, 420), r_.uniform(2, 330), r_.uniform(4, 22), r_.uniform(0, 6.28)) for _ in range(170)]
KELP = [(-20, 230, 1.0), (330, 205, 0.8), (370, 300, 1.2), (20, 360, 0.9)]

# ---------------------------------------------------------------- backgrounds
YY = np.arange(H)[:, None] * np.ones((1, W))
XX = np.ones((H, 1)) * np.arange(W)[None, :]

def surface_bg(t, cam):
    cx, cy, z = cam
    bz = 0.45 + 0.55 * z
    hor = (165 - cy) * bz + H / 2
    d = hor - YY
    sky = ramp_img(np.maximum(d, 0), SKY_D, SKY)
    # sun glow screen-right near horizon
    sunx = W / 2 + (300 - cx) * bz * 0.5
    glow = np.exp(-(((XX - sunx) / 70) ** 2 + (d / 26) ** 2))
    sky = ramp_img(np.maximum(d, 0) - 16 * glow, SKY_D, SKY)
    sea = ramp_img(np.maximum(-d, 0) * (1.0 / max(bz, 0.3)) ** 0.2, SEA_D, SEA)
    img = np.where((d > 0)[..., None], sky, sea).astype(np.uint8)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    # distant headland, left; cliffs catch honey light on their right faces
    def P(x, y):
        return (W / 2 + (x - cx) * bz * 0.6, hor + (y - 165) * bz * 0.6)
    hl = [(-200, 165), (-200, 70), (-140, 60), (-90, 78), (-40, 92), (10, 120), (60, 140), (120, 152), (200, 160), (260, 165)]
    dr.polygon([P(*p) for p in hl], fill=hx("2a1a40"))
    lit = [(-90, 78), (-40, 92), (10, 120), (20, 140), (-30, 130), (-70, 110)]
    dr.polygon([P(*p) for p in lit], fill=hx("6a3a4a"))
    for x0 in (-170, -150, -128, -110):  # cypress silhouettes
        bx, by = P(x0, 66)
        k = bz * 0.6
        dr.polygon([(bx - 6 * k, by), (bx, by - 22 * k), (bx + 6 * k, by)], fill=hx("1a1030"))
    rx_, ry_ = P(250, 165)
    dr.ellipse([rx_ - 10 * bz, ry_ - 6 * bz, rx_ + 10 * bz, ry_ + 1], fill=hx("221838"))
    # water glints: fixed in water space, drift slowly; sun column on the right is honey
    for (x, dep, L, ph) in WATER_DASH:
        sy = hor + dep ** 1.25 * 0.55 * bz
        if sy < hor + 1 or sy > H: continue
        sx = W / 2 + (x - cx) * bz + 6 * math.sin(t * 0.6 + ph)
        sx = (sx + 60) % (W + 120) - 60
        near_sun = abs(sx - sunx) < 55
        col = C["rim_o2"] if near_sun and dep < 120 else (hx("d8789a") if dep < 60 else hx("5a5aa8") if dep < 180 else hx("3a3a88"))
        Lp = L * (0.5 + bz * 0.5) * (0.7 + 0.3 * math.sin(t * 1.3 + ph))
        dr.line([(round(sx), round(sy)), (round(sx + Lp), round(sy))], fill=col, width=1 if dep < 150 else 2)
    return im

def kelp_surface(cx_, t, cam, front=False):
    cx, cy, z = cam
    for i, (kx, ky, k) in enumerate(KELP):
        if front != (i % 2 == 1): continue
        sway = 4 * math.sin(t * 0.8 + i)
        pts = []
        for j in range(9):
            u = j / 8
            pts.append((kx + (u - 0.5) * 90 * k + sway * u, ky + 10 * math.sin(u * 6 + t * 0.9 + i) * k))
        top = [(x, y - 5 * k) for x, y in pts]; bot = [(x, y + 5 * k) for x, y in pts][::-1]
        cx_.poly(top + bot, C["kelp_d"])
        cx_.poly([(x, y - 3 * k) for x, y in pts] + [(x, y + 2 * k) for x, y in pts][::-1], C["kelp"])
        cx_.line([(x, y - 3 * k) for x, y in pts[2:7]], C["kelp_l"], 1)

def water_front(cx_, t, wl, rough=1.0):
    """front swell over the otter's lower body; wl = world y of water line."""
    xs = np.linspace(-300, 660, 70)
    top = [(x, wl + 5 * math.sin(x * 0.035 + t * 1.6) * rough + 3 * math.sin(x * 0.09 - t * 2.1)) for x in xs]
    cx_.poly(top + [(660, wl + 600), (-300, wl + 600)], SEA[3])
    cx_.poly([(x, y + 7) for x, y in top] + [(660, wl + 600), (-300, wl + 600)], SEA[4])
    cx_.poly([(x, y + 40) for x, y in top] + [(660, wl + 600), (-300, wl + 600)], SEA[5])
    for i in range(0, len(top) - 3, 3):
        x, y = top[i]
        col = C["rim_o2"] if x > 230 else hx("d8789a") if x > 60 else C["rim_b2"]
        cx_.line([top[i], top[i + 2]], col, 1)
    r = rng(int(t * 2) + 77)

# ---------------------------------------------------------------- props
def draw_rock(cx_, x, y, ang, sc, glint=0.0, stripe_vis=1.0):
    old = cx_.push(x, y, ang, sc)
    rx, ry = 46, 21
    cx_.ell(0, 4, rx + 2, ry, C["rock_d"])
    cx_.ell(0, 0, rx, ry, C["rock"])
    cx_.ell(-4, -6, rx - 10, ry - 9, C["rock_l"])
    cx_.ell(-12, -10, 14, 4, C["rock_h"])
    for (u, v) in ROCK_SPECK:
        cx_.dot(u * rx * 0.85, v * ry * 0.8, C["rock_d"] if u > 0 else C["rock_h"])
    # the white quartz stripe: diagonal, fixed in rock space
    if stripe_vis > 0:
        for i in range(60):
            s = i / 59
            px, py = lerp(-26, 30, s), lerp(18, -17, s) + 3 * math.sin(s * 3)
            if (px / rx) ** 2 + (py / ry) ** 2 < 0.96:
                cx_.ell(px, py, 2.6, 2.0, C["stripe"], n=8)
        if glint > 0:  # light runs along the stripe
            s = glint
            px, py = lerp(-26, 30, s), lerp(18, -17, s) + 3 * math.sin(s * 3)
            cx_.ell(px, py, 5, 4, C["glint"], n=10)
            cx_.line([(px - 9, py), (px + 9, py)], C["glint"], 1)
            cx_.line([(px, py - 8), (px, py + 8)], C["glint"], 1)
    cx_.pop(old)

def clam_shape(open_=0.0):
    a = np.linspace(-1, 1, 21)
    # heart/fan shell: hinge at top, rounded margin at bottom
    top = [(-30, -4), (-22, -24), (-6, -30), (0, -26), (6, -30), (22, -24), (30, -4)]
    bot = [(28 * math.sin(u * 1.35) / math.sin(1.35), 4 + 32 * math.cos(u * 1.1) ** 1.2) for u in a[::-1]]
    return top + bot

def draw_clam(cx_, x, y, ang, sc, crack=0.0, open_=0.0, meat=False):
    old = cx_.push(x, y, ang, sc)
    if open_ <= 0:
        pts = clam_shape()
        cx_.poly([(px + 2, py + 3) for px, py in pts], C["clam_r"])
        cx_.poly(pts, C["clam"])
        for k in range(-4, 5):  # radial ribs
            u = k / 4.6
            cx_.line([(u * 6, -24), (u * 27, 30 - abs(u) * 8)], C["clam_d"], 1.4)
        for j, yy in enumerate((0, 12, 24)):  # growth bands
            cx_.line([(-24 + j * 2, yy), (-8, yy + 3), (8, yy + 3), (24 - j * 2, yy)], C["clam_r"], 1)
        cx_.ell(-10, -16, 6, 3, C["clam_s"])
        if crack > 0:  # forked hairline from the margin upward
            L = crack
            path = [(2, 34), (-3, 26), (3, 18), (-2, 10), (4, 2)]
            n = max(2, int(1 + L * (len(path) - 1)))
            cx_.line(path[:n], hx("2a1810"), 1.0 + 1.2 * L)
            if L > 0.6:
                cx_.line([(-3, 26), (-12, 20)], hx("2a1810"), 1)
                cx_.line([(3, 18), (12, 13)], hx("2a1810"), 1)
    else:
        # two halves rotate apart around the hinge (0,-28)
        for side in (-1, 1):
            o2 = cx_.push(0, -28, side * open_ * 0.9, 1.0)
            o3 = cx_.push(side * open_ * 10, 0, 0, 1.0)
            pts = [(px, py + 28) for px, py in clam_shape() if side * px >= -2]
            pts = [(max(px, -2) if side > 0 else min(px, 2), py) for px, py in pts]
            cx_.poly(pts, C["clam"])
            if meat:
                cx_.ell(side * 10, 28 + 18, 12, 10, C["meat"])
                cx_.ell(side * 8, 28 + 14, 6, 4, hx("ffc8a0"))
            for k in range(1, 4):
                u = side * k / 4.6
                cx_.line([(u * 6, 4), (u * 27, 58 - abs(u) * 8)], C["clam_d"], 1.4)
            cx_.pop(o3); cx_.pop(o2)
    cx_.pop(old)

def paw(cx_, x, y, ang=0.0, open_=0.0):
    cx_.ell(x, y + 2, 21, 17, C["fur_d"], ang)
    cx_.ell(x, y, 20, 15, C["paw"], ang)
    cx_.ell(x - 5, y - 6, 8, 4, C["paw_l"], ang)
    for k in (-1, 0, 1):  # toe creases
        c, s = math.cos(ang), math.sin(ang)
        bx, by = x + (k * 7) * c - (9 + open_ * 3) * s, y + (k * 7) * s + (9 + open_ * 3) * c
        cx_.line([(bx, by - 5), (bx, by)], C["fur_d"], 1)
        cx_.dot(bx - 2, by - 8, C["rim_o"])

# ---------------------------------------------------------------- the floating otter (front view, on her back)
SH_L, SH_R = (-66, -92), (66, -92)
POCKET = (-86, -40)       # loose fold under her right foreleg (screen left)

def otter_front(cx_, t, st):
    ox, oy = st["pos"]
    bob = 3 * math.sin(t * 1.25) + 1.5 * math.sin(t * 0.71)
    old = cx_.push(ox, oy + bob, st.get("tilt", 0.0) + 0.02 * math.sin(t * 0.9), st.get("scale", 1.0))
    # body
    cx_.rimmed(0, 30, BODY_RX, BODY_RY, C["fur"], rim=4)
    cx_.ell(10, 70, BODY_RX - 30, BODY_RY - 70, C["fur_d"])
    cx_.ell(0, -40, BODY_RX - 22, 70, C["fur_m"])   # lit chest
    for x0, y0, x1, y1, col in BODY_STROKES:
        if y0 < 120:
            cx_.line([(x0, y0 + 30), (x1, y1 + 30)], col, 1)
    for x0, y0, x1, y1, col in BODY_STROKES[::7]:  # rim fur on the honey side
        if x0 > 60 and y0 < 80: cx_.line([(x0 + 40, y0 + 30), (x1 + 44, y1 + 30)], C["rim_o"], 1)
        if x0 < -70 and y0 < 80: cx_.line([(x0 - 30, y0 + 30), (x1 - 33, y1 + 30)], C["rim_b"], 1)
    # pocket fold: interior shows when fold opens
    fo = st.get("fold", 0.0)
    px, py = POCKET
    if fo > 0.02:
        cx_.ell(px + 4, py + 8, 30, 12 + 22 * fo, C["inner"], 0.35)
        cx_.ell(px + 6, py + 12 + 4 * fo, 24, 8 + 15 * fo, hx("2e1a16"), 0.35)
    rk = st.get("rock")
    if rk and rk["where"] == "pocket" and fo > 0.3:
        draw_rock(cx_, px + 4, py - 2 + 4 * fo, 0.35, 0.55, glint=rk.get("glint", 0))
    # the fold flap itself (loose skin), pulled down as it opens
    fd = 40 * fo
    cx_.ell(px + 2, py - 6 + fd, 38, 15, C["fur_m"], 0.35)
    cx_.line([(px - 30, py - 16 + fd), (px - 6, py + 2 + fd), (px + 30, py + 8 + fd)], C["fur_l"], 1.4)
    if st.get("pocket_glow", 0) > 0:
        g = st["pocket_glow"]
        cx_.line([(px - 32, py - 16 + fd), (px - 6, py + 2 + fd), (px + 32, py + 8 + fd)],
                 lerp(C["fur_l"], C["gold"], g), 2.0)
    if rk and rk["where"] == "behind":   # rock sliding into the pocket: drawn before the arm, after the flap -> occluded by flap edge
        pass
    # head
    hy = st.get("head_y", -205)
    cx_.rimmed(0, hy, 84, 70, C["head"], rim=4)
    cx_.ell(-56, hy - 52, 13, 12, C["ear"]); cx_.ell(56, hy - 52, 13, 12, C["ear"])
    cx_.ell(-56, hy - 52, 7, 6, C["fur_d"]); cx_.ell(56, hy - 52, 7, 6, C["fur_d"])
    for x0, y0, x1, y1, col in HEAD_STROKES:
        cx_.line([(x0, y0 + hy), (x1, y1 + hy)], col, 1)
    cx_.ell(0, hy + 22, 62, 46, C["face"])
    for x0, y0, x1, y1, col in FACE_FLECKS:
        cx_.line([(x0, y0 + hy + 22), (x1, y1 + hy + 22)], col, 1)
    cx_.ell(-15, hy + 42, 21, 16, C["muzzle"]); cx_.ell(15, hy + 42, 21, 16, C["muzzle"])
    # mouth (opens to eat)
    mo = st.get("mouth", 0.0)
    if mo > 0.05:
        cx_.ell(0, hy + 56, 12, 4 + 8 * mo, C["mouth"])
        cx_.ell(0, hy + 60 + 2 * mo, 7, 2 + 3 * mo, hx("c06a6a"))
        cx_.line([(-6, hy + 52), (6, hy + 52)], hx("f0e8d8"), 1.2)  # tidy cream teeth
    else:
        cx_.line([(-10, hy + 54), (-4, hy + 57), (0, hy + 54), (4, hy + 57), (10, hy + 54)], C["mouth"], 1)
    # nose
    cx_.poly([(-15, hy + 26), (15, hy + 26), (10, hy + 38), (0, hy + 42), (-10, hy + 38)], C["nose"])
    cx_.ell(-4, hy + 29, 5, 2, C["nose_l"])
    # eyes
    happy = st.get("happy", 0.0)
    blink = 1.0 if (t % 4.3) < 0.12 else 0.0
    for ex in (-36, 36):
        if happy > 0.5:
            cx_.line([(ex - 9, hy + 2), (ex, hy - 6), (ex + 9, hy + 2)], C["eye"], 2.4)
        elif blink:
            cx_.line([(ex - 9, hy), (ex + 9, hy)], C["eye"], 2.2)
        else:
            cx_.ell(ex, hy - 2, 10, 10, C["eye"])
            cx_.ell(ex + 3, hy - 6, 3, 3, C["glint"])
            cx_.dot(ex - 4, hy + 2, hx("5a3a30"), 2)
    # whiskers, settling after the body
    wsw = 1.5 * math.sin(t * 1.25 - 0.6)
    for side in (-1, 1):
        for k in range(4):
            y0 = hy + 38 + k * 4
            cx_.line([(side * 22, y0), (side * (62 + k * 6), y0 - 6 + k * 7 + wsw), (side * (88 + k * 6), y0 - 2 + k * 11 + wsw * 1.6)],
                     C["rim_b2"] if side < 0 else C["whisk"], 1)
    # held props + arms
    clam = st.get("clam")
    pL, pR = st["pawL"], st["pawR"]
    # arms
    for sh, p in ((SH_L, pL), (SH_R, pR)):
        cx_.capsule(sh, p[:2], 24, C["rim_b"] if sh[0] < 0 else C["rim_o"])
        cx_.capsule((sh[0] + (2 if sh[0] < 0 else -2), sh[1]), p[:2], 22, C["fur"])
        mid = ((sh[0] + p[0]) / 2, (sh[1] + p[1]) / 2)
        cx_.line([(sh[0], sh[1] - 10), (mid[0], mid[1] - 10)], C["fur_l"], 1)
    if rk and rk["where"] == "chest":
        draw_rock(cx_, *rk["xy"], rk.get("ang", 0.0), rk.get("sc", 1.0), rk.get("glint", 0))
    if rk and rk["where"] == "paw":
        draw_rock(cx_, *rk["xy"], rk.get("ang", 0.0), rk.get("sc", 1.0), rk.get("glint", 0))
    if clam:
        draw_clam(cx_, *clam["xy"], clam.get("ang", 0.0), clam.get("sc", 1.0), clam.get("crack", 0), clam.get("open", 0), clam.get("meat", False))
    paw(cx_, pL[0], pL[1], pL[2] if len(pL) > 2 else 0.2, st.get("open", 0))
    paw(cx_, pR[0], pR[1], pR[2] if len(pR) > 2 else -0.2, st.get("open", 0))
    if rk and rk["where"] == "tuck":
        # rock moving into the fold: draw it, then the fold edge + arm over it
        draw_rock(cx_, *rk["xy"], rk.get("ang", 0.0), rk.get("sc", 1.0), rk.get("glint", 0))
        u = rk.get("cover", 0.0)
        cx_.ell(px - 6 + 30 * (1 - u), py - 2, 30 + 16 * u, 18 + 6 * u, C["fur_m"], 0.35)
        cx_.line([(px - 36, py - 14), (px - 6, py + 6), (px + 26 + 10 * (1 - u), py + 12)], C["fur_l"], 1.4)
        cx_.capsule(SH_L, pL[:2], 22, C["fur"])
        paw(cx_, pL[0], pL[1], 0.2)
    cx_.pop(old)
    return bob

# ---------------------------------------------------------------- underwater otter (side view)
SIDE_STROKES = strokes_in_ellipse(21, 90, 80, 26, 5, 10, 3.0, 0.2, [C["fur_d"], C["fur_m"], C["fur_l"]])

def otter_side(cx_, t, x, y, ang, pawA, pawB, clam_held=False):
    old = cx_.push(x, y, ang, 1.0)
    # hind feet scull
    for k, ph in ((-1, 0), (1, 1.6)):
        a = 0.5 * math.sin(t * 7 + ph)
        o2 = cx_.push(-100, k * 10, math.pi + a * k, 1.0)
        cx_.poly([(0, -6), (34, -16), (40, 0), (34, 16), (0, 6)], C["paw"])
        cx_.line([(6, 0), (36, -10)], C["paw_l"], 1); cx_.line([(6, 0), (36, 10)], C["paw_l"], 1)
        cx_.pop(o2)
    cx_.ell(-112, 2, 40, 9, C["fur_d"], 0.05 * math.sin(t * 7))
    cx_.rimmed(0, 0, 88, 30, C["fur"], rim=3, ro=hx("8a6a8a"), rb=C["rim_b"])
    cx_.ell(10, -8, 70, 14, C["fur_m"])
    for x0, y0, x1, y1, col in SIDE_STROKES:
        cx_.line([(x0, y0), (x1, y1)], col, 1)
    cx_.ell(44, 22, 14, 7, C["fur_m"])  # hidden stone makes a small bulge under the arm
    # head
    cx_.rimmed(96, -4, 30, 26, C["head"], rim=2, ro=hx("8a7aa0"))
    cx_.ell(108, 4, 22, 16, C["face"])
    cx_.ell(124, 4, 9, 7, C["muzzle"])
    cx_.ell(131, -1, 5, 4, C["nose"])
    cx_.ell(104, -10, 5, 5, C["eye"]); cx_.dot(105, -13, C["glint"], 2)
    cx_.ell(84, -26, 6, 6, C["ear"])
    for k in range(3):
        cx_.line([(124, 6 + k * 2), (150, 2 + k * 6)], C["whisk"], 1)
    cx_.pop(old)
    # forelegs in world space
    c, s = math.cos(ang), math.sin(ang)
    sh = (x + 58 * c - 18 * s, y + 58 * s + 18 * c)
    for p in (pawA, pawB):
        cx_.capsule(sh, p, 11, C["fur"])
        cx_.ell(p[0], p[1], 11, 9, C["paw"])
        cx_.dot(p[0] - 3, p[1] - 4, C["paw_l"], 2)
    if clam_held:
        mx, my = (pawA[0] + pawB[0]) / 2, (pawA[1] + pawB[1]) / 2
        draw_clam(cx_, mx, my, ang * 0.5, 0.42)
        cx_.ell(pawA[0], pawA[1], 11, 9, C["paw"]); cx_.ell(pawB[0], pawB[1], 11, 9, C["paw"])

# ---------------------------------------------------------------- particles (seeded, frozen origins)
def burst(cx_, t, t0, x, y, n, seed, spread, life, col, up=-60, grav=90, size=2, slow=1.0):
    if t < t0 or t > t0 + life * 1.4: return
    r = rng(seed)
    for i in range(n):
        vx = r.normal(0, spread); vy = up + r.normal(0, spread * 0.6)
        lt = (t - t0) * slow
        if lt > life * r.uniform(0.6, 1.0): continue
        cx_.dot(x + vx * lt, y + vy * lt + 0.5 * grav * lt * lt, col, size)

def bubbles(cx_, t, x, y, t0, t1, seed, n=14):
    r = rng(seed)
    for i in range(n):
        st = r.uniform(t0, t1)
        if t < st: continue
        lt = t - st
        bx = x + r.normal(0, 8) + 4 * math.sin(lt * 5 + i)
        by = y - lt * r.uniform(60, 110)
        if by < -40: continue
        rr = r.uniform(1.5, 4)
        cx_.ell(bx, by, rr, rr, hx("9ab8f0"), n=10)
        cx_.dot(bx - rr * 0.4, by - rr * 0.4, hx("e8f4ff"))

# ---------------------------------------------------------------- shot logic
def state_surface(t):
    """Floating-otter pose across all surface shots (global time t)."""
    st = dict(pos=(180, 380), fold=0.0, mouth=0.0, happy=0.0, open=0.0)
    rest_L, rest_R = (-48, -40, 0.4), (48, -40, -0.4)
    rk = None; clam = None
    if t < 6.95:
        # hold rock up in both paws, then tuck it under her right foreleg (screen left)
        hold = (0, -72)
        st["pawL"] = kf(t, [(0, (-40, -66, 0.6)), (2.1, (-40, -66, 0.6)), (2.55, (-74, -112, 1.2)), (3.3, (-74, -112, 1.2)),
                            (3.8, (-40, -66, 0.6)), (5.1, (-62, -98, 1.0)), (5.9, (-96, -102, 1.3)), (6.3, (-44, -40, 0.4))])
        st["pawR"] = kf(t, [(0, (40, -66, -0.6)), (5.15, (40, -66, -0.6)), (5.95, (-52, -38, -1.2)), (6.35, rest_R)])
        st["fold"] = kf(t, [(0, 0.0), (2.1, 0.0), (2.55, 0.35), (3.3, 0.35), (3.8, 0.0)])
        if t < 5.15:
            rk = dict(where="paw", xy=hold, ang=-0.08 + 0.04 * math.sin(t * 1.7), sc=1.0,
                      glint=iv(t, 4.35, 5.0) if t < 5.0 else 0)
        else:
            u = iv(t, 5.15, 6.2)
            xy = (lerp(0, POCKET[0] + 10, u), lerp(-72, POCKET[1] + 6, u))
            rk = dict(where="tuck", xy=xy, ang=lerp(-0.08, 0.5, u), sc=lerp(1.0, 0.55, u),
                      cover=iv(t, 5.55, 6.2))
            if t > 6.22: rk = dict(where="pocket")
        st["open"] = iv(t, 6.3, 6.6)
    elif t < 12.7:
        # pocket close-up then paws free
        st["pawL"] = kf(t, [(6.95, rest_L), (7.4, rest_L), (7.95, (-120, -150, 1.6)), (10.4, (-120, -150, 1.6)),
                            (10.9, rest_L), (11.4, (-70, -90, 0.2)), (12.7, (-70, -90, 0.2))])
        st["pawR"] = kf(t, [(6.95, rest_R), (11.2, rest_R), (11.6, (70, -90, -0.2)), (12.7, (70, -90, -0.2))])
        if t > 11.4:  # free paws wiggle
            w = math.sin((t - 11.4) * 9) * 6
            st["pawL"] = (st["pawL"][0] - w, st["pawL"][1] + abs(w) * 0.4, 0.2 + w * 0.03)
            st["pawR"] = (st["pawR"][0] + w, st["pawR"][1] + abs(w) * 0.4, -0.2 - w * 0.03)
        st["fold"] = kf(t, [(6.95, 0), (7.85, 0), (8.35, 1.0), (9.95, 1.0), (10.2, 0.8), (10.4, 1.0), (10.9, 0.0)])
        st["pocket_glow"] = iv(t, 8.1, 8.4) * (1 - iv(t, 10.6, 10.9)) * (0.6 + 0.4 * math.sin(t * 5))
        rk = dict(where="pocket", glint=iv(t, 8.4, 9.4) if t < 9.4 else 0)
        st["open"] = iv(t, 11.4, 11.7)
    elif t < 22.2:
        # surfacing with clam, floats on her back, rock out, onto chest
        rise = iv(t, 16.0, 16.7)
        st["pos"] = (180, lerp(560, 380, rise))
        st["head_y"] = kf(t, [(16.0, -205), (16.9, -205), (17.5, -196)])
        st["pawL"] = kf(t, [(16.0, (-24, -60, 0.6)), (19.0, (-24, -60, 0.6)), (19.5, (-34, -86, 0.6)), (22.2, (-34, -86, 0.6))])
        st["pawR"] = kf(t, [(16.0, (24, -60, -0.6)), (17.6, (24, -60, -0.6)), (18.15, (-80, -46, -1.3)), (18.35, (-80, -46, -1.3)),
                            (18.85, (34, -40, -0.6)), (19.25, (30, -6, -0.4)), (19.6, (60, -14, -0.4)), (22.2, (60, -14, -0.4))])
        st["fold"] = kf(t, [(16, 0), (18.0, 0), (18.25, 0.5), (18.6, 0.2), (18.9, 0)])
        cl_xy = kf(t, [(16.0, (0, -78)), (19.0, (0, -78)), (19.5, (-14, -104)), (22.2, (-14, -104))])
        clam = dict(xy=cl_xy, ang=kf(t, [(19.0, 0.0), (19.5, -0.3)]), sc=0.9)
        if t < 18.3: rk = dict(where="pocket")
        elif t < 19.25:
            u = iv(t, 18.3, 18.85)
            xy = (lerp(POCKET[0] + 10, 34, u), lerp(POCKET[1] + 6, -48, u))
            rk = dict(where="paw" if u > 0.25 else "tuck", xy=xy, ang=lerp(0.5, 0.0, u), sc=lerp(0.55, 0.95, u), cover=1 - iv(t, 18.3, 18.55))
        else:
            u = iv(t, 19.25, 19.6)
            drop = 3 * math.sin(min(1, max(0, (t - 19.6) / 0.35)) * math.pi)
            rk = dict(where="chest", xy=(lerp(34, 6, u), lerp(-40, 4, u) + drop), ang=0.0, sc=1.0,
                      glint=iv(t, 20.9, 21.9) if 20.9 < t < 21.9 else 0)
    elif t < 29.9:
        # strikes
        chest = (6, 4)
        rk = dict(where="chest", xy=chest, ang=0.0, sc=1.0)
        top = -46  # clam y when touching (local)
        def swing(t):
            keys = [(22.2, -104), (22.5, -104), (23.7, -150), (24.1, -150), (H1, top), (H1 + 0.45, -140), (25.25, -140),
                    (H2, top), (H2 + 0.45, -140), (26.3, -140), (27.3, -168), (H3, top)]
            if t < 24.1: return kf(t, keys[:4])
            # fast accelerating down-strokes (ease-in), eased rebounds
            def seg(a, b, ya, yb, ease):
                return ya + (yb - ya) * ease(min(1, max(0, (t - a) / (b - a))))
            ein = lambda x: x * x * x
            if t < H1: return seg(24.1, H1, -150, top, ein)
            if t < 25.25: return kf(t, [(H1, top), (H1 + 0.45, -140), (25.25, -140)])
            if t < H2: return seg(25.25, H2, -140, top, ein)
            if t < 27.2: return kf(t, [(H2, top), (H2 + 0.45, -140), (26.3, -140), (27.2, -172)])
            # slow-motion third down-stroke: 0.7 s for a move that took 0.2 s
            if t < H3: return seg(27.2, H3, -172, top, lambda x: x * x)
            return top + 4 * math.sin(min(1, (t - H3) / 0.3) * math.pi) * (1 - iv(t, H3, H3 + 0.5))
        cy_ = swing(t)
        shake = 1.2 * math.sin(t * 40) if 26.3 < t < 27.2 else 0
        crack = 0.0 if t < H2 else (0.35 + 0.3 * iv(t, H2, H2 + 0.1)) if t < H3 else 0.65 + 0.35 * iv(t, H3, H3 + 0.15)
        opn = iv(t, H3 + 0.15, H3 + 0.85) * 0.75
        if t < 28.9:
            cxy = (6 + shake, cy_ - 36)
            clam = dict(xy=cxy, ang=0.0, sc=1.0, crack=crack, open=opn, meat=opn > 0.05)
            st["pawL"] = (cxy[0] - 32, cxy[1] + 4, 0.9)
            st["pawR"] = (cxy[0] + 32, cxy[1] + 4, -0.9)
        else:
            u = iv(t, 28.9, 29.5)
            cxy = (lerp(6, 0, u), lerp(top - 36, -150, u))
            clam = dict(xy=cxy, ang=0.0, sc=lerp(1.0, 0.8, u), open=0.75, meat=t < 29.6)
            st["pawL"] = (cxy[0] - 30, cxy[1] + 4, 0.9)
            st["pawR"] = (cxy[0] + 30, cxy[1] + 4, -0.9)
            st["mouth"] = 0.5 + 0.5 * math.sin((t - 29.4) * 9) if t > 29.4 else 0
            st["happy"] = 1.0 if t > 29.5 else 0
        st["hit_t"] = t
        st["head_y"] = -196
    elif t < 37.5:
        # fact: still eating, happy
        st["head_y"] = -196
        chew = math.sin((t - 29.9) * 8)
        st["mouth"] = max(0, chew) * 0.7 if t < 35.5 else 0
        st["happy"] = 1.0
        st["pawL"] = (-30, -150, 0.9); st["pawR"] = (30, -150, -0.9)
        clam = dict(xy=(0, -148), sc=0.8, open=0.75, meat=t < 31.0)
        rk = dict(where="chest", xy=(6, 4), ang=0, sc=1.0, glint=iv(t, 35.3, 36.1) if 35.3 < t < 36.1 else 0)
        if t > 33.0:  # shell halves let go
            clam = None
            st["pawL"] = kf(t, [(33.0, (-30, -150, 0.9)), (33.6, rest_L)])
            st["pawR"] = kf(t, [(33.0, (30, -150, -0.9)), (33.6, rest_R)])
    elif t < 40.6:
        st["head_y"] = -196
        st["happy"] = 1.0 if t < 37.9 else 0
        st["pawL"] = kf(t, [(37.5, rest_L), (38.7, rest_L), (39.15, (-74, -112, 1.2)), (39.95, (-74, -112, 1.2)), (40.3, rest_L)])
        st["pawR"] = kf(t, [(37.5, rest_R), (37.9, (20, 0, -0.4)), (38.3, (14, -18, -0.4)), (39.6, (-52, -38, -1.2)), (40.3, rest_R)])
        st["fold"] = kf(t, [(38.7, 0), (39.15, 0.35), (39.95, 0.35), (40.3, 0)])
        if t < 38.2:
            rk = dict(where="chest", xy=(6, 4), ang=0, sc=1.0, glint=iv(t, 37.9, 38.2))
        elif t < 40.08:
            u = iv(t, 38.3, 40.0)
            xy = (lerp(6, POCKET[0] + 10, u), lerp(-12, POCKET[1] + 6, u) - 30 * math.sin(u * math.pi))
            rk = dict(where="tuck", xy=xy, ang=lerp(0, 0.5, u), sc=lerp(1.0, 0.55, u), cover=iv(t, 39.6, 40.05))
        else:
            rk = dict(where="pocket")
        st["pos"] = (180 + 30 * iv(t, 40.1, 40.6), 380)
    else:
        # end: drifting away on her back
        u = (t - 40.6) / 5.0
        st["pos"] = (210 + 40 * u, 380 - 10 * u)
        st["tilt"] = -0.05 + 0.03 * math.sin(t * 0.6)
        st["head_y"] = -198
        st["pawL"] = (-34, -60, 0.5); st["pawR"] = (34, -60, -0.5)
        st["happy"] = 0.0
        rk = dict(where="pocket")
    st["rock"] = rk; st["clam"] = clam
    return st

def cam_for(t):
    if t < 3.2:   return (180, kf(t, [(0, 292), (3.2, 300)]), kf(t, [(0, 1.25), (3.2, 1.35)]))
    if t < 6.95:  return (kf(t, [(3.2, 180), (5.0, 168), (6.4, 140)]), kf(t, [(3.2, 300), (5.0, 310), (6.4, 330)]), kf(t, [(3.2, 1.35), (5.0, 1.6), (6.4, 1.75)]))
    if t < 11.0:  return (kf(t, [(6.95, 112), (8.2, 100), (11.0, 104)]), kf(t, [(6.95, 320), (8.2, 300), (11.0, 304)]), kf(t, [(6.95, 2.05), (8.2, 2.35), (11.0, 2.3)]))
    if t < 12.7:  return (180, kf(t, [(11.0, 300), (12.7, 290)]), kf(t, [(11.0, 1.15), (12.7, 1.2)]))
    if t < 16.0:  return (180, 320, 1.0)  # underwater (own world)
    if t < 22.2:  return (180, kf(t, [(16.0, 300), (19.3, 320), (22.2, 350)]), kf(t, [(16.0, 1.15), (19.3, 1.3), (22.2, 1.55)]))
    if t < 29.9:
        if t < 28.9: return (186, 330, kf(t, [(22.2, 1.75), (26.5, 1.85), (H3, 2.05), (28.8, 2.0)]))
        return (180, kf(t, [(28.9, 330), (29.9, 250)]), kf(t, [(28.9, 2.0), (29.9, 1.45)]))
    if t < 37.5:  return (180, 182, 0.62)
    if t < 40.6:  return (kf(t, [(37.5, 170), (40.6, 175)]), kf(t, [(37.5, 330), (40.6, 320)]), kf(t, [(37.5, 1.45), (40.6, 1.35)]))
    return (kf(t, [(40.6, 200), (45.6, 215)]), kf(t, [(40.6, 260), (45.6, 250)]), kf(t, [(40.6, 0.85), (45.6, 0.8)]))

# ---------------------------------------------------------------- underwater shot 12.7 .. 16.0
SEAFLOOR = 548
def underwater(t):
    cam = (kf(t, [(12.7, 180), (13.4, 205), (15.15, 205), (16.0, 195)]), kf(t, [(12.7, 300), (13.4, 440), (15.15, 440), (16.0, 260)]),
           kf(t, [(12.7, 1.0), (13.4, 1.4), (15.15, 1.4), (16.0, 1.05)]))
    WYY = (YY - H / 2) / cam[2] + cam[1]; WXX = (XX - W / 2) / cam[2] + cam[0]
    d = np.clip(WYY, 0, None)
    img = ramp_img(d * 0.012 * 90 / 6, [0, 15, 30, 45, 60, 75, 90], UW)
    # light shafts from upper right (fixed, slow drift, dithered)
    shaft = np.zeros((H, W))
    for k, (x0, wdt) in enumerate([(250, 26), (300, 14), (180, 18), (90, 10)]):
        xx = x0 + (WYY * -0.45) + 6 * math.sin(t * 0.5 + k)
        shaft += np.clip(1 - np.abs(WXX - xx) / wdt, 0, 1) * np.clip(1 - WYY / 520, 0, 1) * 0.6
    sh = ramp_img(np.clip(d * 0.15 - shaft * 22, 0, 90), [0, 15, 30, 45, 60, 75, 90], UW)
    img = np.where((shaft > 0.12)[..., None], sh, img)
    floor = WYY > SEAFLOOR + 6 * np.sin(WXX * 0.03) + 3 * np.sin(WXX * 0.11)
    sand = ramp_img((WYY - SEAFLOOR) * 1.0 + 4 * np.sin(WXX * 0.2), [0, 8, 30, 90], SAND)
    img = np.where(floor[..., None], sand, img).astype(np.uint8)
    im = Image.fromarray(img)
    cx_ = Ctx(im, cam)
    # surface shimmer
    for i in range(0, W, 6):
        y = 22 + 3 * math.sin(i * 0.07 + t * 2)
        cx_.line([(i, y), (i + 4, y)], hx("8ab0e8"), 1)
    # kelp stalks
    for k, kx in enumerate((40, 300, 330)):
        pts = [(kx + 14 * math.sin(j * 0.5 + t * 0.9 + k) * (j / 10), SEAFLOOR + 10 - j * 52) for j in range(11)]
        cx_.line(pts, C["kelp_d"], 5); cx_.line(pts, C["kelp"], 2)
        for j in range(2, 10, 2):
            x, y = pts[j]
            cx_.ell(x + 10, y, 12, 4, C["kelp"], 0.5 + 0.2 * math.sin(t + j))
    # pebbles
    r = rng(31)
    for i in range(26):
        x = r.uniform(0, W); y = SEAFLOOR + r.uniform(8, 90)
        cx_.ell(x, y, r.uniform(2, 5), r.uniform(1, 3), SAND[r.integers(2, 4)])
    # the clam, emerging as sand is cleared
    clam_xy = (238, SEAFLOOR + 6)
    dug = iv(t, 13.4, 14.7)
    grabbed = t > 15.0
    if not grabbed:
        draw_clam(cx_, clam_xy[0], clam_xy[1], 0.2, 0.42)
        # sand mound covering clam, shrinking
        cx_.ell(clam_xy[0], clam_xy[1] + 6 - 10 * dug, 26, 16 * (1 - dug) + 1, SAND[1])
        cx_.ell(clam_xy[0] - 4, clam_xy[1] + 2 - 10 * dug, 18, 8 * (1 - dug), SAND[0])
    # otter path
    if t < 13.35:
        u = iv(t, 12.7, 13.35)
        x, y, ang = lerp(150, 175, u), lerp(140, 470, u), lerp(1.2, 0.55, u)
    elif t < 15.15:
        x, y, ang = 175 + 2 * math.sin(t * 3), 470 + 3 * math.sin(t * 2.3), 0.55
    else:
        u = iv(t, 15.15, 16.0)
        x, y, ang = lerp(175, 210, u), lerp(470, 80, u), lerp(0.55, -1.25, u)
    c, s = math.cos(ang), math.sin(ang)
    head = (x + 120 * c, y + 120 * s)
    if t < 15.0:
        ph = (t - 13.35) * 2 * math.pi / 0.5
        k = iv(t, 13.25, 13.45)
        pa = (lerp(head[0], 222 + 12 * math.sin(ph), k), lerp(head[1] + 20, SEAFLOOR - 2 + 4 * math.cos(ph), k))
        pb = (lerp(head[0] - 10, 252 - 12 * math.sin(ph), k), lerp(head[1] + 24, SEAFLOOR - 2 - 4 * math.cos(ph), k))
        if t > 14.55:  # slow-mo close on the clam (0.55x)
            g = iv(t, 14.55, 15.0)
            pa = lerp(pa, (clam_xy[0] - 12, clam_xy[1] - 4), g); pb = lerp(pb, (clam_xy[0] + 12, clam_xy[1] - 4), g)
        held = False
    else:
        mx, my = head[0] - 38 * c + 20 * -s, head[1] - 38 * s + 20 * c
        if t < 15.15: mx, my = clam_xy[0], clam_xy[1] - 4
        pa = (mx - 10, my); pb = (mx + 10, my); held = True
    otter_side(cx_, t, x, y, ang, pa, pb, clam_held=held)
    # sand puffs at each rake (seeded, origins frozen)
    for k, t0 in enumerate((13.5, 14.0, 14.5)):
        burst(cx_, t, t0, 236 + (k - 1) * 10, SEAFLOOR - 2, 26, 40 + k, 26, 1.1, SAND[0], up=-40, grav=40, size=2)
        burst(cx_, t, t0, 236 + (k - 1) * 10, SEAFLOOR - 2, 14, 50 + k, 40, 0.8, SAND[1], up=-55, grav=60, size=1)
    bubbles(cx_, t, x - 40, y - 30, 12.7, 13.4, 61, 12)
    bubbles(cx_, t, x, y - 10, 15.2, 16.0, 62, 16)
    if t < 12.85:  # entry splash fade (white foam at top)
        burst(cx_, t, 12.7, 150, 60, 30, 63, 50, 0.4, hx("cfe0ff"), up=40, grav=0, size=2)
    return im

# ---------------------------------------------------------------- teeth / tally graphic (art grid, screen space)
def tooth(d, x, y, s, chipped, col):
    pts = [(x - 9 * s, y - 10 * s), (x - 4 * s, y - 12 * s), (x, y - 10 * s), (x + 4 * s, y - 12 * s), (x + 9 * s, y - 10 * s),
           (x + 10 * s, y + 2 * s), (x + 6 * s, y + 14 * s), (x + 3 * s, y + 14 * s), (x, y + 4 * s), (x - 3 * s, y + 14 * s),
           (x - 6 * s, y + 14 * s), (x - 10 * s, y + 2 * s)]
    if chipped:
        pts[1:4] = [(x - 3 * s, y - 4 * s), (x + 1 * s, y - 7 * s), (x + 4 * s, y - 3 * s)]
    d.polygon([(round(a), round(b)) for a, b in pts], fill=ic(col))
    d.line([(round(x - 6 * s), round(y - 7 * s)), (round(x - 6 * s), round(y - 1 * s))], fill=hx("ffffff"), width=max(1, int(s)))
    if chipped:
        d.line([(round(x + 2 * s), round(y - 3 * s)), (round(x - 1 * s), round(y + 3 * s)), (round(x + 2 * s), round(y + 7 * s))],
               fill=hx("4a3a3a"), width=max(1, int(s * 0.8)))

def fact_panel(im, t, texts):
    d = ImageDraw.Draw(im)
    a = iv(t, 29.95, 30.3)
    if a <= 0: return
    y0 = int(lerp(-200, 30, a))
    d.rectangle([14, y0, 345, y0 + 238], fill=C["panel"])
    d.rectangle([14, y0, 345, y0 + 238], outline=hx("7563bd"), width=2)
    d.rectangle([17, y0 + 3, 342, y0 + 235], outline=hx("33215c"), width=1)
    # tally: 196 otters as a 14x14 grid filling with the spoken number
    n = int(round(196 * iv(t, 30.55, 31.75)))
    for i in range(196):
        r_, c_ = divmod(i, 14)
        x = 30 + c_ * 9; y = y0 + 40 + r_ * 9
        col = C["head_l"] if i < n else hx("2a2450")
        d.rectangle([x, y, x + 6, y + 6], fill=col)
        if i < n: d.point((x + 1, y + 1), fill=C["face_l"])
    texts.append(("count", f"{n}", 30 * 3 + 63 * 3, (y0 + 18) * 3, 66, C["gold"]))
    texts.append(("lbl", "SEA OTTERS STUDIED", 30 * 3 + 63 * 3, (y0 + 180) * 3, 46, C["ivory"]))
    # teeth comparison (right side)
    b = iv(t, 32.5, 32.9)
    if b > 0:
        jitter = 0
        tooth(d, 205, y0 + 92, 2.2, True, lerp(C["panel"], hx("b8a890"), b))
        glow = 0.5 + 0.5 * math.sin(t * 6) if t > 33.6 else 0
        tooth(d, 290, y0 + 92, 2.2, False, lerp(C["panel"], lerp(hx("f6f0e0"), hx("ffffff"), glow), b))
        if t > 33.6:
            for k in range(4):
                ang = t * 2 + k * math.pi / 2
                sx, sy = 290 + 30 * math.cos(ang), y0 + 80 + 26 * math.sin(ang)
                d.line([(sx - 3, sy), (sx + 3, sy)], fill=C["gold"]); d.line([(sx, sy - 3), (sx, sy + 3)], fill=C["gold"])
        # a tiny striped rock under the tool-user tooth
        rx, ry = 290, y0 + 140
        d.ellipse([rx - 18, ry - 7, rx + 18, ry + 7], fill=C["rock"])
        d.line([(rx - 9, ry + 5), (rx + 10, ry - 5)], fill=C["stripe"], width=2)
        if 35.3 < t < 36.3:
            gx = lerp(rx - 9, rx + 10, iv(t, 35.3, 36.2)); gy = lerp(ry + 5, ry - 5, iv(t, 35.3, 36.2))
            d.rectangle([gx - 1, gy - 1, gx + 1, gy + 1], fill=C["glint"])
        texts.append(("lbl", "NO TOOL", 205 * 3, (y0 + 140) * 3, 48, hx("b8a890")))
        texts.append(("lbl", "TOOL USERS", 290 * 3, (y0 + 162) * 3, 48, C["gold"]))
        texts.append(("lbl", "LESS TOOTH DAMAGE", 248 * 3, (y0 + 194) * 3, 50, C["ivory"]))
    texts.append(("src", "Law et al., Science 2024", 180 * 3, (y0 + 222) * 3, 34, hx("9a90c8")))

# ---------------------------------------------------------------- compose one frame
_font_cache = {}
def font(path, size):
    k = (path, size)
    if k not in _font_cache: _font_cache[k] = ImageFont.truetype(path, size)
    return _font_cache[k]

def text_c(d, s, x, y, size, col, stroke=None, path=FONT, anchor="mm"):
    f = font(path, size)
    st = stroke if stroke is not None else max(3, size // 11)
    d.text((x, y), s, font=f, fill=col, anchor=anchor, stroke_width=st, stroke_fill=C["ink"])

def frame_image(f):
    t = f / FPS
    texts = []
    if 12.7 <= t < 16.0:
        im = underwater(t)
    else:
        cam = cam_for(t)
        im = surface_bg(t, cam)
        cx_ = Ctx(im, cam)
        kelp_surface(cx_, t, cam, front=False)
        st = state_surface(t)
        otter_front(cx_, t, st)
        wl = 380 + 72
        water_front(cx_, t, wl if t >= 16.7 or t < 16.0 else lerp(560, 380, iv(t, 16.0, 16.7)) + 72)
        kelp_surface(cx_, t, cam, front=True)
        # floating shell halves after the meal
        if 33.0 < t < 40.6:
            u = (t - 33.0)
            for side in (-1, 1):
                draw_clam(cx_, 180 + side * (50 + 14 * u), 456 + 2 * math.sin(t * 1.5 + side), side * 0.9 + 0.1 * math.sin(t), 0.45 * (1 + 0.0), open_=0.0)
        # droplet off the stripe at the start (falls on frame 1)
        if t < 0.55:
            y = 380 - 72 + 18 + 220 * (t ** 2)
            cx_.ell(205, y, 2.5, 3.5, hx("cfe8ff")); cx_.dot(204, y - 2, C["glint"])
        if 0.45 < t < 1.4: burst(cx_, t, 0.45, 205, 452, 10, 70, 18, 0.6, hx("cfe8ff"), up=-40, grav=160)
        # surfacing splash
        burst(cx_, t, 16.05, 180, 450, 40, 71, 60, 1.0, hx("cfe0ff"), up=-110, grav=220, size=2)
        burst(cx_, t, 16.05, 180, 450, 20, 72, 90, 0.8, C["rim_o2"], up=-80, grav=220, size=1)
        # strike spray (behind-the-shell droplets); slow on the 3rd
        if 22.2 <= t < 29.9:
            for k, (h, slow) in enumerate(((H1, 1.0), (H2, 1.0), (H3, 0.4))):
                burst(cx_, t, h, 186, 380 - 46 + 2, 14 if k < 2 else 26, 80 + k, 34, 0.5 / slow, hx("d8ecff"), up=-70, grav=260, size=1, slow=slow)
            if t >= H3:
                burst(cx_, t, H3, 186, 380 - 46, 10, 90, 20, 1.2, C["clam_s"], up=-40, grav=120, size=2, slow=0.4)
        if 29.9 <= t < 37.5:
            fact_panel(im, t, texts)
    big = im.resize((W * S, H * S), Image.NEAREST)
    d = ImageDraw.Draw(big)
    # slow-motion flash on the decisive 3rd hit (one-frame soft lift)
    if abs(t - H3) < 0.5 / FPS:
        big = Image.blend(big, Image.new("RGB", big.size, C["glint"]), 0.25); d = ImageDraw.Draw(big)
    for kind, s, x, y, size, col in texts:
        text_c(d, s, x, y, size, col, path=FONT if kind != "src" else FONT2, stroke=2 if kind == "src" else None)
    # strike counter 1 2 3
    if H1 - 0.01 <= t < 29.0:
        n = 3 if t >= H3 else 2 if t >= H2 else 1
        th = [H1, H2, H3][n - 1]
        pop = 1.0 + 0.35 * (1 - iv(t, th, th + 0.25))
        d.rounded_rectangle([250, 40, 830, 290], radius=36, fill=C["panel"], outline=hx("7563bd"), width=6)
        for i in range(3):
            x = 540 + (i - 1) * 190
            lit = i + 1 <= n
            if not lit:
                text_c(d, str(i + 1), x, 165, 130, hx("3a3260"), stroke=6)
            else:
                size = int(170 * (pop if i + 1 == n else 1.0))
                text_c(d, str(i + 1), x, 165, size, C["gold"] if i + 1 == n else C["ivory"], stroke=10)
    # end card
    if t >= 42.35:
        a = iv(t, 42.35, 42.65)
        size = int(lerp(120, 290, a) + 10 * math.sin(t * 3) * a)
        text_c(d, "2 or 3?", 540, 420, size, C["gold"], stroke=16)
        if a > 0.5: text_c(d, "COMMENT BELOW", 540, 640, 64, C["ivory"], stroke=7)
    # word-by-word caption (after enlargement), safe band ~76% height
    cw = None
    for w in WORDS:
        if w["start"] <= t < w["show_until"]: cw = w
    if cw:
        s = cw["word"].upper().strip(".,!")
        if s.endswith("?") is False: s = s.strip("?")
        rise = 10 * (1 - iv(t, cw["start"], cw["start"] + 0.1))
        size = 132 if len(s) <= 8 else 112
        text_c(d, s, 540, 1470 + rise, size, C["gold"] if cw["gold"] else C["ivory"], stroke=11)
    return big

# ---------------------------------------------------------------- entry points
def main():
    mode = sys.argv[1]
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "out", "stills"), exist_ok=True)
        for a in sys.argv[2:]:
            f = int(round(float(a) * FPS))
            frame_image(f).save(os.path.join(HERE, "out", "stills", f"t{float(a):05.2f}.png"))
            print("still", a)
    elif mode == "video":
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = os.path.join(HERE, "..", ".bin", "ffmpeg")
        p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                              "-pix_fmt", "yuv420p", "-g", "60", out], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(frame_image(f).tobytes())
        p.stdin.close(); p.wait()
        print("segment", a, b, "done", p.returncode)

if __name__ == "__main__":
    main()
