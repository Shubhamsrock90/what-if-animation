"""Shared motion model for the zipper episode.

Everything that moves is a pure function of time t (seconds). The Blender render (scene.py), the 2D
composite (composite.py) and the sound synthesis (audio.py) all import this file, so every tooth click
in the soundtrack is computed from the same slider position that drives the picture.

Coordinates: the zipper chain runs along +Y, the fabric lies in the XY plane, +Z faces the camera.
Left row teeth sit at y = k, right row at y = k + 0.5 (pitch 1.0 per row).
s(t) is the Y position of the slider throat (the narrow, closed-side end). The slider body covers
delta = y - s in [0, SLIDER_LEN]; teeth with delta < LOCK_D are locked.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator

FPS = 30
DUR = 24.0
NFRAMES = int(DUR * FPS)  # 720

# ---------------------------------------------------------------- geometry constants
TOOTH_D = 0.30          # how far a tooth tip crosses the centre line
ANCHOR_U = 0.85         # tape inner edge (tooth pivot) distance from centre
TOOTH_OUT = 1.20        # tooth outer end distance from centre
TOOTH_T = 0.45          # tooth thickness (z)
LIFT_H = 0.30           # how far a row lifts (left up, right down) while it passes the other
LOCK_D = -0.35          # delta at which a tooth has fully dropped into its socket
SLIDER_LEN = 4.2
WEDGE_START = 1.6
LEFT_Y = np.arange(-18, 19, 1.0)          # 37 teeth
RIGHT_Y = np.arange(-18.5, 18.0, 1.0)     # 37 teeth
ZIP_TOP = 18.6                            # above this the tapes are not toothed and close up again
SLIT_END = 23.5
SLIT_BOTTOM = -19.3                       # bottom stop


def _ramp_q(x):
    x = np.asarray(x, dtype=float)
    return np.where(x <= 0, 0.0, np.where(x < 0.5, x * x, x - 0.25))


def spread(D):
    """Outward shift of each row (per side) as a function of delta = y - s. C1 smooth."""
    q = _ramp_q(np.asarray(D, dtype=float) - 0.4)
    lin = 0.42 * q
    lin0, A = 1.30, 0.7
    return np.where(lin < lin0, lin, lin0 + A * (1 - np.exp(-(lin - lin0) / A)))


def env(y):
    """Spread envelope along the chain: the slit closes up above the top of the teeth."""
    y = np.asarray(y, dtype=float)
    u = np.clip((y - ZIP_TOP) / (SLIT_END - ZIP_TOP), 0, 1)
    return 1 - u * u * (3 - 2 * u)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def lift(D):
    """Vertical separation magnitude of a tooth (left row +, right row -)."""
    D = np.asarray(D, dtype=float)
    rise = 1 - smooth((D - 1.4) / 0.7)          # 1 for D<1.4, 0 for D>2.1
    drop = smooth((D - LOCK_D) / (0.4 - LOCK_D))  # 0 at LOCK_D, 1 at 0.4
    h = LIFT_H * np.minimum(rise, drop)
    u = LOCK_D - D                               # distance past the lock point
    bounce = np.where(u > 0, 0.05 * np.exp(-u / 0.25) * np.abs(np.sin(u * np.pi / 0.18)), 0.0)
    return h + bounce


def wedge_halfwidth(D):
    return np.maximum(0.0, spread(D) - TOOTH_D - 0.10)


# ---------------------------------------------------------------- slider over time
# (t, s) keys; PCHIP keeps it monotone between keys and C1 smooth.
_S_KEYS = [
    (0.0, -19.0), (0.35, -18.8), (3.0, -7.5),       # macro hook: slider enters, first teeth zip
    (6.0, 8.0),                                      # wide: zips up the panel
    (10.0, 11.5),                                    # cutaway: slow
    (14.0, 14.0),                                    # slow-mo interlock
    (14.0001, 14.0), (17.0, 14.0),                   # pull test: parked
    (17.25, 13.75), (21.0, 4.0),                     # reverse: wedge splits rows
]
_ts = np.array([k[0] for k in _S_KEYS]); _ss = np.array([k[1] for k in _S_KEYS])
_s_interp = PchipInterpolator(_ts, _ss)

S_OPEN = -19.0     # loop / split-screen "open" state (same as t=0)
S_CLOSED = 19.0    # split-screen "closed" state: everything zipped


def slider_s(t):
    t = np.clip(t, 0, 21.0)
    return float(_s_interp(t))


def beat(t):
    if t < 3.0: return 'hook'
    if t < 6.0: return 'wide'
    if t < 10.0: return 'cutaway'
    if t < 14.0: return 'slowmo'
    if t < 17.0: return 'pull'
    if t < 21.0: return 'reverse'
    return 'compare'


def xray(t):
    """0 = opaque slider, 1 = full x-ray."""
    b = beat(t)
    if b == 'cutaway': return float(smooth((t - 6.35) / 0.9))
    if b == 'slowmo': return 0.85
    if b == 'reverse': return float(smooth((t - 17.05) / 0.35))
    return 0.0


def strain(t):
    """Sideways pull on the fabric, 0..~1.15, during the pull test."""
    if not (14.0 <= t < 17.0): return 0.0
    k = [(14.0, 0), (14.35, 0), (14.85, 1.0), (15.25, 0.72), (15.75, 1.15), (16.35, 1.08), (16.85, 0.0), (17.0, 0.0)]
    tt = np.array([a for a, _ in k]); vv = np.array([b for _, b in k])
    v = float(PchipInterpolator(tt, vv)(t))
    if 15.75 < t < 16.35:  # strain tremble while it holds at peak
        v += 0.02 * np.sin(t * 2 * np.pi * 13)
    return max(0.0, v)


def tab_angle(t):
    """Pull-tab angle above the slider, degrees (0 = lying flat pointing down-chain)."""
    b = beat(t)
    if b in ('cutaway', 'slowmo', 'reverse'): return 78.0   # tipped up out of the x-ray view
    if b == 'pull': return 8.0
    return 24.0


# ---------------------------------------------------------------- deformation of row-attached geometry
def fall(u):
    """How much of the row spread reaches fabric at distance u from the centre line."""
    return 0.35 + 0.65 * np.exp(-np.maximum(0, u - 3.2) / 4.0)


def deform(x0, y0, z0, s, eps):
    """Vectorised: rest positions (x0 sign = side) -> displaced positions for slider s and strain eps."""
    x0 = np.asarray(x0, float); y0 = np.asarray(y0, float); z0 = np.asarray(z0, float)
    sg = np.sign(x0); sg[sg == 0] = 1
    u = np.abs(x0)
    sh = spread(y0 - s) * env(y0) * fall(u)
    # only the zipped part feels the pull: weight by how closed the row is there
    closed = 1 - smooth((y0 - s - 0.2) / 1.5)
    pull = eps * (0.035 + 0.13 * np.maximum(0, u - 1.2)) * (0.25 + 0.75 * closed)
    x = x0 + sg * (sh + pull)
    band = smooth((u - 1.6) / 1.2) * (1 - smooth((u - 11) / 3))
    wr = eps * 0.30 * np.sin(2 * np.pi * y0 / 1.9 + 0.35 * u) * band * (0.3 + 0.7 * closed)
    return x, y0.copy(), z0 + wr


def row_shift(y, s):
    return spread(y - s) * env(y)


def row_slope(y, s, h=1e-3):
    return (row_shift(y + h, s) - row_shift(y - h, s)) / (2 * h)


# ---------------------------------------------------------------- camera
def _lerp(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))


# each pose: (location, target, lens_mm, fstop)
P_MACRO = ((0.9, -16.2, 6.4), (0.0, -7.0, 0.1), 32.0, 2.8)


def camera(t, s=None):
    """Returns (loc, target, lens, fstop) for time t."""
    if s is None: s = slider_s(t)
    b = beat(t)
    if b == 'hook':
        k = smooth(t / 3.0)
        loc0, tg0, lens0, f0 = P_MACRO
        loc = _lerp(loc0, (0.7, -14.9, 5.6), k)
        tg = _lerp(tg0, (0.0, -6.4, 0.1), k)
        return loc, tg, lens0, f0
    if b == 'wide':
        k = smooth((t - 3.0) / 1.35)
        a = ((0.7, -14.9, 5.6), (0.0, -6.4, 0.1), 32.0, 2.8)
        w = ((6.5, -31.0, 52.0), (0.0, 0.5, 0.0), 42.0, 11.0)
        loc = _lerp(a[0], w[0], k); tg = _lerp(a[1], w[1], k)
        lens = a[2] + (w[2] - a[2]) * k; fs = a[3] + (w[3] - a[3]) * k
        drift = smooth((t - 4.35) / 1.65) * 1.2
        loc = (loc[0] - 0.6 * drift, loc[1] + drift, loc[2] - drift)
        return loc, tg, lens, fs
    if b == 'cutaway':
        k = (t - 6.0) / 4.0
        tg = (0.0, s + 2.0, 0.25)
        loc = (-1.6 + 1.0 * k, tg[1] - 7.4, 10.8 - 0.8 * k)
        return loc, tg, 40.0, 4.0
    if b == 'slowmo':
        k = (t - 10.0) / 4.0
        tg = (0.0, s - 0.25, 0.1)
        loc = (2.4 - 0.6 * k, tg[1] - 5.0, 3.9 + 0.2 * k)
        return loc, tg, 50.0, 3.2
    if b == 'pull':
        k = (t - 14.0) / 3.0
        e = strain(t)
        shake = 0.02 * e * np.sin(t * 2 * np.pi * 9.0)
        tg = (0.0, 9.2, 0.0)
        loc = (0.6 + shake, 0.4 + 0.5 * k, 15.5 - 0.6 * k)
        return loc, tg, 38.0, 6.0
    if b == 'reverse':
        k = (t - 17.0) / 4.0
        tg = (0.0, s + 2.3, 0.2)
        loc = (2.6 - 0.6 * k, tg[1] + 6.6, 8.4)
        return loc, tg, 40.0, 4.0
    # compare: drift back to exactly the t=0 pose at t=24
    k = smooth((t - 21.0) / 3.0)
    loc0, tg0, lens0, f0 = P_MACRO
    start = ((1.5, -17.0, 7.0), (0.0, -7.4, 0.12))
    return _lerp(start[0], loc0, k), _lerp(start[1], tg0, k), lens0, f0


# ---------------------------------------------------------------- split-screen layout (composite)
def split_top_height(t):
    """Height in px of the top (OPEN) panel during 21-24 s; 1920 = full frame open."""
    if t < 21.0: return None
    if t < 21.45: return 1920 - (1920 - 960) * smooth((t - 21.0) / 0.45)
    if t < 22.9: return 960.0
    return 960 + 960 * smooth((t - 22.9) / 0.75)


# ---------------------------------------------------------------- events for sound + cue sheet
def crossings(level, t0=0.0, t1=21.0, step=1e-4):
    """Times where s(t) - level changes sign within [t0, t1], with direction (+1 forward / -1 reverse)."""
    ts = np.arange(t0, t1, step)
    ss = _s_interp(np.clip(ts, 0, 21.0))
    out = []
    d = ss - level
    idx = np.nonzero(np.sign(d[:-1]) != np.sign(d[1:]))[0]
    for i in idx:
        if d[i] == d[i + 1]: continue
        f = d[i] / (d[i] - d[i + 1])
        out.append((float(ts[i] + f * step), 1 if d[i + 1] > d[i] else -1))
    return out


def tooth_events():
    """Every tooth lock (forward) and unlock (reverse) moment: s = y - LOCK_D."""
    ev = []
    for side, ys in (('L', LEFT_Y), ('R', RIGHT_Y)):
        for y in ys:
            for t, dirn in crossings(y - LOCK_D):
                ev.append({'t': t, 'side': side, 'y': float(y), 'kind': 'lock' if dirn > 0 else 'unlock'})
    ev.sort(key=lambda e: e['t'])
    return ev


def wedge_events():
    """Reverse: each tooth meeting the wedge tip (delta = WEDGE_START)."""
    ev = []
    for side, ys in (('L', LEFT_Y), ('R', RIGHT_Y)):
        for y in ys:
            for t, dirn in crossings(y - WEDGE_START, 17.0, 21.0):
                if dirn < 0:
                    ev.append({'t': t, 'side': side, 'y': float(y), 'kind': 'wedge'})
    ev.sort(key=lambda e: e['t'])
    return ev


def slider_speed(t, h=1e-3):
    return (slider_s(t + h) - slider_s(t - h)) / (2 * h)


# on-screen text cues: (start, end, text)
TEXT_CUES = [
    (0.30, 2.85, 'Two rows. One path.'),
    (3.45, 5.85, 'The slider does the work'),
    (6.45, 9.85, 'Channels squeeze teeth together'),
    (10.30, 13.85, 'Each tooth locks in'),
    (14.30, 16.85, 'Locked teeth share the load'),
    (17.30, 20.85, 'Reverse: the wedge splits them'),
    (21.50, 23.45, 'Open. Closed. Repeat.'),
]
