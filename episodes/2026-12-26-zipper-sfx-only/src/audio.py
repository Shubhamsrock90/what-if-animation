"""Synthesises every sound in the episode from scratch (numpy + scipy). No samples, no voice, no music.

Event times come from motion.py, so each tooth click lands on the frame where that tooth drops into its
socket. Writes:
  build/sfx_raw.wav      unmastered stereo mix, 48 kHz float
  build/sfx_events.json  every event with time, kind and gain (used by cue-sheet.md)
Mastering to -14 LUFS / -1 dBTP is done by master() at the bottom (ffmpeg ebur128 measurement + a
4x-oversampled true-peak limiter written here).

python audio.py BUILD_DIR
"""
import json, os, subprocess, sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M  # noqa: E402

SR = 48000
N = int(M.DUR * SR)
rng = np.random.default_rng(20261226)
EVENTS = []


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def place(mix, snd, t, gain=1.0, pan=0.0):
    """Add mono `snd` at time t (s) with equal-power pan (-1 left .. +1 right)."""
    i = int(round(t * SR))
    if i >= N: return
    a = (pan + 1) * np.pi / 4
    g = np.array([np.cos(a), np.sin(a)]) * gain
    j = min(N, i + len(snd)); seg = snd[: j - max(i, 0)]
    if i < 0: seg = snd[-i: j - i]; i = 0
    mix[i:i + len(seg)] += seg[:, None] * g[None, :]


def click(f0, decay=0.012, body=0.0, seed=0):
    """Short resonant tooth click: noise transient + two damped partials (+ optional low body)."""
    r = np.random.default_rng(seed)
    n = int(0.06 * SR); tt = np.arange(n) / SR
    tr = r.standard_normal(n) * np.exp(-tt / 0.0012)
    tr = hp(tr, 1500)
    f = f0 * (1 + r.uniform(-0.04, 0.04))
    s = (np.sin(2 * np.pi * f * tt) * np.exp(-tt / decay)
         + 0.5 * np.sin(2 * np.pi * f * 1.73 * tt + 1.1) * np.exp(-tt / (decay * 0.6)))
    if body:
        s += body * np.sin(2 * np.pi * 420 * tt) * np.exp(-tt / 0.02)
    out = 0.55 * tr + s
    return out / np.max(np.abs(out))


def thud(f_hi=110, f_lo=48, dur=0.45, seed=0):
    """Lock tug thud: pitch-dropping sine + low noise thump."""
    r = np.random.default_rng(seed)
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f_lo + (f_hi - f_lo) * np.exp(-tt / 0.05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt / 0.14)
    nz = lp(r.standard_normal(n), 380) * np.exp(-tt / 0.03) * 0.8
    out = s + nz
    out[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return out / np.max(np.abs(out))


def swish(dur, lo, hi, attack=0.3, seed=0):
    """Fabric settle / air move: band-limited noise with a soft envelope."""
    r = np.random.default_rng(seed)
    n = int(dur * SR); tt = np.linspace(0, 1, n)
    x = bp(r.standard_normal(n), lo, hi)
    e = np.where(tt < attack, np.sin(np.pi / 2 * tt / attack) ** 2, np.cos(np.pi / 2 * (tt - attack) / (1 - attack)) ** 2)
    out = x * e
    return out / (np.max(np.abs(out)) + 1e-9)


def zip_rasp(mix, t0, t1, gain, pan_fn=None, bright=1.0, seed=1):
    """Continuous zip rasp while the slider moves: noise amplitude-modulated at the tooth-pass rate
    (2 teeth per unit of slider travel), bright band scaled with speed."""
    i0, i1 = int(t0 * SR), int(t1 * SR)
    n = i1 - i0
    ts = (np.arange(n) + i0) / SR
    s = np.array([M.slider_s(t) for t in ts[::48]])
    s = np.interp(np.arange(n), np.arange(0, n, 48)[: len(s)], s)
    v = np.abs(np.gradient(s) * SR)
    phase = 2 * np.pi * 2 * s                 # tooth-pass phase
    am = (0.5 + 0.5 * np.cos(phase)) ** 6     # sharp grains per tooth
    r = np.random.default_rng(seed)
    nz = r.standard_normal(n)
    hi = bp(nz, 2200 * bright, 7500, 2)
    mid = bp(nz, 700, 2200, 2)
    lvl = np.clip(v / 5.0, 0, 1.3) ** 0.7
    x = (hi * (0.35 + 0.65 * am) + 0.45 * mid * am) * lvl
    fade = int(0.02 * SR)
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    pan = 0.0 if pan_fn is None else pan_fn
    a = (pan + 1) * np.pi / 4
    mix[i0:i1, 0] += x * gain * np.cos(a); mix[i0:i1, 1] += x * gain * np.sin(a)
    EVENTS.append({'t': round(t0, 3), 't_end': round(t1, 3), 'kind': 'zip_rasp', 'gain': gain,
                   'note': 'filtered-noise rasp, grains at tooth-pass rate'})


def slider_scrape(mix, t0, t1, gain, seed=2):
    """Low metal-on-tape scrape/creak under the rasp: slow-modulated resonant noise."""
    i0, i1 = int(t0 * SR), int(t1 * SR); n = i1 - i0
    r = np.random.default_rng(seed)
    x = bp(r.standard_normal(n), 180, 900, 2)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(3 + 2 * r.random(n)) / SR)
    tt = np.linspace(0, 1, n)
    e = np.minimum(1, np.minimum(tt / 0.08, (1 - tt) / 0.12))
    x = x * lfo * np.clip(e, 0, 1)
    x /= np.max(np.abs(x)) + 1e-9
    mix[i0:i1] += x[:, None] * gain * 0.7
    EVENTS.append({'t': round(t0, 3), 't_end': round(t1, 3), 'kind': 'slider_scrape', 'gain': gain,
                   'note': 'low resonant scrape of slider body on tape'})


def creak(dur, f0=38, seed=3):
    """Stick-slip creak for the pull test: pulse train with jittered, rising-falling rate into resonators."""
    r = np.random.default_rng(seed)
    n = int(dur * SR); x = np.zeros(n)
    t = 0.0
    while t < dur:
        k = t / dur
        rate = f0 * (0.6 + 0.9 * np.sin(np.pi * k)) * (1 + 0.25 * r.standard_normal())
        i = int(t * SR)
        if i < n: x[i] = r.uniform(0.5, 1.0)
        t += 1 / max(8, rate)
    y = np.zeros(n)
    for fc, q, g in ((310, 12, 1.0), (640, 10, 0.6), (1180, 8, 0.35)):
        b, a = signal.iirpeak(fc, q, fs=SR)
        y += g * signal.lfilter(b, a, x)
    tt = np.linspace(0, 1, n)
    y *= np.sin(np.pi * np.clip(tt, 0, 1)) ** 0.6
    return y / (np.max(np.abs(y)) + 1e-9)


def room_tone(mix, gain):
    """Very quiet studio air so there are no dead-silent gaps."""
    x = lp(rng.standard_normal((N, 2)).T, 900).T
    x /= np.max(np.abs(x))
    mix += x * gain


def tooth_pan(e):
    return -0.35 if e['side'] == 'L' else 0.35


def build():
    mix = np.zeros((N, 2))
    room_tone(mix, 0.004)

    # ---- motion beds
    zip_rasp(mix, 0.25, 6.0, 0.30, seed=11)                 # hook + wide
    zip_rasp(mix, 6.0, 10.0, 0.20, seed=12)                 # cutaway, slow
    zip_rasp(mix, 10.0, 14.0, 0.11, bright=0.8, seed=13)    # slow-mo: rasp ducked under the clicks
    zip_rasp(mix, 17.0, 21.0, 0.30, pan_fn=0.0, seed=14)    # reverse
    slider_scrape(mix, 0.3, 6.0, 0.10, seed=21)
    slider_scrape(mix, 6.0, 14.0, 0.07, seed=22)
    slider_scrape(mix, 17.0, 21.0, 0.10, seed=23)

    # ---- tooth clicks (from the motion model)
    for k, e in enumerate(M.tooth_events()):
        t = e['t']; b = M.beat(t)
        if b == 'slowmo':
            snd = click(2300, decay=0.03, body=0.6, seed=k); g = 0.55
            # slow-mo: add a soft "seat" tick 90 ms later for the bounce/settle
            place(mix, click(3400, decay=0.008, seed=k + 999), t + 0.09, 0.14, tooth_pan(e))
        elif b in ('hook',):
            snd = click(3100, decay=0.014, body=0.35, seed=k); g = 0.42
        elif b == 'cutaway':
            snd = click(2900, decay=0.016, body=0.3, seed=k); g = 0.34
        elif b == 'wide':
            snd = click(3600, decay=0.007, seed=k); g = 0.16
        else:  # reverse unlocks: drier, higher
            snd = click(4200, decay=0.006, seed=k); g = 0.16
        place(mix, snd, t, g, tooth_pan(e))
        EVENTS.append({'t': round(t, 3), 'kind': 'tooth_' + e['kind'], 'side': e['side'], 'y': e['y'], 'gain': g})

    # reverse: each tooth hitting the wedge tip gets a metallic tick
    for k, e in enumerate(M.wedge_events()):
        place(mix, click(1900, decay=0.02, body=0.5, seed=500 + k), e['t'], 0.30, -tooth_pan(e) * 0.6)
        EVENTS.append({'t': round(e['t'], 3), 'kind': 'wedge_split', 'side': e['side'], 'y': e['y'], 'gain': 0.30})

    # ---- accents
    def ev(t, kind, snd, g, pan=0.0, note=''):
        place(mix, snd, t, g, pan)
        EVENTS.append({'t': round(t, 3), 'kind': kind, 'gain': g, 'note': note})

    ev(0.05, 'fabric_settle', swish(0.9, 250, 2500, 0.4, seed=31), 0.10, 0, 'soft cloth air as the loop starts')
    ev(3.0, 'pullback_whoosh', swish(1.3, 300, 3000, 0.45, seed=32), 0.16, 0, 'air move under the camera pull-back')
    ev(6.0, 'cut_tick', click(1500, decay=0.03, body=0.8, seed=33), 0.22, 0, 'cut to cutaway')
    ev(6.35, 'xray_shimmer', swish(1.0, 4000, 11000, 0.5, seed=34), 0.10, 0, 'slider shell turns see-through')
    ev(10.0, 'cut_tick', click(1500, decay=0.03, body=0.8, seed=35), 0.18, 0, 'cut to slow-mo close-up')
    ev(14.0, 'slider_park_clack', click(900, decay=0.05, body=1.0, seed=36), 0.30, 0, 'slider stops; cut to pull test')
    # pull test: two tugs (thuds) on the strain peaks, creak through the hold, fabric settle on release
    ev(14.78, 'lock_tug_thud', thud(115, 46, seed=41), 0.85, -0.15, 'first sideways tug: teeth take the load')
    ev(15.70, 'lock_tug_thud', thud(105, 42, seed=42), 0.95, 0.15, 'second, harder tug')
    for tt, dur, seed in ((14.45, 0.75, 51), (15.35, 1.15, 52)):
        ev(tt, 'pull_creak', creak(dur, seed=seed), 0.32, 0.0, 'stick-slip creak while the seam strains')
    ev(14.40, 'fabric_stretch', swish(0.6, 150, 1400, 0.7, seed=43), 0.22, 0, 'cloth pulled taut')
    ev(15.30, 'fabric_stretch', swish(0.55, 150, 1400, 0.7, seed=44), 0.22, 0, 'cloth pulled taut again')
    ev(16.40, 'fabric_settle', swish(0.7, 200, 1800, 0.25, seed=45), 0.24, 0, 'tension released, fabric settles')
    ev(17.0, 'cut_tick', click(1500, decay=0.03, body=0.8, seed=46), 0.18, 0, 'cut to reverse')
    ev(17.05, 'xray_shimmer', swish(0.6, 4000, 11000, 0.5, seed=47), 0.08, 0, 'x-ray on')
    # comparison: OPEN / CLOSED split
    ev(21.0, 'split_whoosh', swish(0.5, 500, 5000, 0.3, seed=61), 0.20, 0, 'split-screen slides in')
    ev(21.42, 'split_clack', click(1700, decay=0.03, body=0.9, seed=62), 0.30, 0, 'divider lands')
    zip_burst = swish(0.45, 2500, 8000, 0.15, seed=63)
    ev(21.62, 'open_rasp', zip_burst, 0.16, -0.2, 'short rasp under OPEN label')
    ev(22.22, 'closed_click', click(3000, decay=0.02, body=0.5, seed=64), 0.32, 0.2, 'tooth lock under CLOSED label')
    ev(22.30, 'closed_click', click(2800, decay=0.02, body=0.5, seed=65), 0.26, -0.2, 'second lock')
    ev(22.90, 'split_whoosh', swish(0.8, 400, 4000, 0.4, seed=66), 0.18, 0, 'OPEN panel expands to full frame')
    ev(23.40, 'fabric_settle', swish(0.6, 200, 1500, 0.3, seed=67), 0.12, 0, 'soft settle into the loop seam')
    return mix


def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]
    I = float(tail.split('I:')[1].split('LUFS')[0])
    TP = float(tail.split('Peak:')[1].split('dBFS')[0])
    return I, TP, tail


def true_peak_limit(x, ceiling_db=-1.6, look=0.004, release=0.06):
    """Lookahead limiter on the 4x-oversampled envelope so inter-sample peaks stay under the ceiling."""
    c = 10 ** (ceiling_db / 20)
    up = signal.resample_poly(x, 4, 1, axis=0)
    env = np.max(np.abs(up), axis=1).reshape(-1, 4).max(axis=1)[: len(x)]
    g = np.minimum(1.0, c / np.maximum(env, 1e-9))
    la = int(look * SR)
    gmin = np.array([g[max(0, i - la): i + la + 1].min() for i in range(0, len(g), 1)]) if len(g) < 0 else None
    # fast windowed minimum (lookahead) via scipy
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    gmin = minimum_filter1d(g, size=2 * la + 1)
    rel = int(release * SR)
    gs = uniform_filter1d(gmin, size=la)          # smooth attack
    out = np.empty_like(gs); cur = 1.0; a = np.exp(-1 / rel)
    for i in range(len(gs)):            # release follower (numba-free, ~1.1M samples, fine)
        cur = gs[i] if gs[i] < cur else gs[i] + (cur - gs[i]) * a
        out[i] = cur
    out = np.minimum(out, gmin)
    return x * out[:, None]


def aac_check(wav, build_dir):
    """Encode exactly as the final mux does (AAC 192k) and measure what the listener will get."""
    m4a = os.path.join(build_dir, 'sfx_check.m4a')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', m4a], check=True)
    return measure(m4a)[:2]


def master(mix, build_dir):
    """Gain to -14 LUFS, true-peak limit, then verify after AAC encoding; tighten the ceiling until the
    encoded file is <= -1.2 dBTP and within 0.3 LU of -14."""
    mix = lp(mix.T, 15000, 4).T                     # nothing useful above 15 kHz; tames AAC overshoot
    raw = os.path.join(build_dir, 'sfx_raw.wav')
    wavfile.write(raw, SR, mix.astype(np.float32))
    I, TP, _ = measure(raw)
    ceiling = -1.6
    gain_db = -14.0 - I
    p = os.path.join(build_dir, 'sfx_master.wav')
    for it in range(8):
        y = true_peak_limit(mix * 10 ** (gain_db / 20), ceiling)
        wavfile.write(p, SR, y.astype(np.float32))
        I2, TP2, _ = measure(p)
        Ia, TPa = aac_check(p, build_dir)
        print(f'iter {it}: ceiling {ceiling:.2f} gain {gain_db:+.2f} dB -> wav I={I2:.2f} TP={TP2:.2f} | aac I={Ia:.2f} TP={TPa:.2f}')
        ok_tp = TPa <= -1.2; ok_i = abs(Ia + 14) <= 0.3
        if ok_tp and ok_i:
            break
        if not ok_tp:
            ceiling -= (TPa + 1.2) + 0.3
        gain_db += (-14.0 - Ia)
    print(f'raw I={I:.2f} LUFS TP={TP:.2f}  -> master (after AAC) I={Ia:.2f} LUFS TP={TPa:.2f} dBTP, limiter ceiling {ceiling:.2f}')
    json.dump({'raw_I': I, 'raw_TP': TP, 'wav_I': I2, 'wav_TP': TP2, 'aac_I': Ia, 'aac_TP': TPa, 'ceiling_dbtp': ceiling,
               'gain_db': gain_db}, open(os.path.join(build_dir, 'master.json'), 'w'), indent=1)
    return p


if __name__ == '__main__':
    bd = sys.argv[1]; os.makedirs(bd, exist_ok=True)
    mix = build()
    p = master(mix, bd)
    EVENTS.sort(key=lambda e: e['t'])
    json.dump(EVENTS, open(os.path.join(bd, 'sfx_events.json'), 'w'), indent=1)
    print('events', len(EVENTS), '->', p)
