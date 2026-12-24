"""Free sound fallback: clips made with numpy when there is no ElevenLabs key (used by sfx.py for clips that are not in the
library). Each recipe returns mono float samples at 44.1 kHz. Nothing here is a model: it is filtered noise, sines and
envelopes, so it is simple but clean. Recipes are keyed by the clip's name in episode.json "sound.clips".

Add a recipe with @recipe("name") returning a numpy array for `secs` seconds.
"""
import numpy as np

SR = 44100
RECIPES = {}


def recipe(name):
    def deco(fn):
        RECIPES[name] = fn
        return fn
    return deco


def _rng(name):
    return np.random.default_rng(abs(hash(name)) % (2 ** 32) if False else sum(map(ord, name)))


def _lp(x, hz):
    """One-pole low-pass (twice, for a steeper skirt)."""
    a = np.exp(-2 * np.pi * hz / SR)
    for _ in range(2):
        y = np.empty_like(x)
        acc = 0.0
        for i, v in enumerate(x):
            acc = a * acc + (1 - a) * v
            y[i] = acc
        x = y
    return x


def _lp_fast(x, hz):
    """Moving-average low-pass: fast enough for long clips (the cut-off is approximate)."""
    n = max(1, int(SR / (2 * hz)))
    k = np.ones(n) / n
    for _ in range(2):
        x = np.convolve(x, k, mode='same')
    return x


def _fade(x, a=0.05, b=0.05):
    n = len(x)
    na, nb = int(a * SR), int(b * SR)
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nb:
        x[-nb:] *= np.linspace(1, 0, nb)
    return x


@recipe('night_air')
def night_air(secs, rng):
    n = int(secs * SR)
    t = np.arange(n) / SR
    wind = _lp_fast(rng.standard_normal(n), 380) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 7.3 + 1.1))
    wind /= np.abs(wind).max() + 1e-9
    out = wind * 0.9
    # crickets: bursts of a 4.6 kHz tone, pulsed about 14 times a second, in slow phrases
    for f0, rate, ph in [(4600, 13.0, 0.0), (5100, 11.0, 2.1)]:
        gate = (np.sin(2 * np.pi * t / 2.4 + ph) > 0.2).astype(float)
        pulse = (np.sin(2 * np.pi * rate * t) > 0.55).astype(float)
        tone = np.sin(2 * np.pi * f0 * t) * pulse * gate
        out += _lp_fast(tone, 7000) * 0.07
    return _fade(out, 0.4, 0.4)


@recipe('waves')
def waves(secs, rng):
    n = int(secs * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    body = _lp_fast(noise, 900)
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 5.6 - 1.2)
    swell = swell ** 2.2
    hiss = (noise - _lp_fast(noise, 2500)) * 0.25
    out = (body * 1.1 + hiss * swell) * (0.25 + 0.75 * swell)
    return _fade(out / (np.abs(out).max() + 1e-9), 0.5, 0.5)


@recipe('rumble')
def rumble(secs, rng):
    n = int(secs * SR)
    t = np.arange(n) / SR
    base = np.sin(2 * np.pi * 38 * t) + 0.6 * np.sin(2 * np.pi * 57 * t + 1) + 0.5 * _lp_fast(rng.standard_normal(n), 120) * 6
    env = np.minimum(1, t / 0.4) * np.exp(-t / (secs * 0.9))
    return _fade(base * env, 0.02, 0.2)


@recipe('fire')
def fire(secs, rng):
    n = int(secs * SR)
    noise = rng.standard_normal(n)
    bed = _lp_fast(noise, 1400) * 0.5
    out = bed.copy()
    for _ in range(int(secs * 9)):
        i = int(rng.random() * (n - 800))
        ln = int(rng.uniform(60, 500))
        env = np.exp(-np.arange(ln) / (ln * 0.2))
        out[i:i + ln] += rng.standard_normal(ln) * env * rng.uniform(0.3, 1.0)
    return _fade(out / (np.abs(out).max() + 1e-9), 0.3, 0.3)


def _bell(freq, secs, amp=1.0):
    t = np.arange(int(secs * SR)) / SR
    env = np.exp(-t / 1.1) * np.minimum(1, t / 0.004)
    return amp * env * (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t / 0.3) + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t / 0.12))


@recipe('music_moon')
def music_moon(secs, rng):
    """A slow, hushed night bed: a low pad that breathes through four chords (Am, F, C, G), a soft bell on the first beat
    of each bar, and a high shimmer. About 60 bpm. It resolves on a major chord at the end."""
    n = int(secs * SR)
    t = np.arange(n) / SR
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    bar = 4.0
    out = np.zeros(n)
    for k in range(int(np.ceil(secs / bar)) + 1):
        a, b = int(k * bar * SR), min(n, int((k + 1) * bar * SR + 1.5 * SR))
        if a >= n:
            break
        ch = chords[k % 4]
        if secs - k * bar < bar * 1.2:
            ch = [196.0, 246.94, 392.0]  # last chord: open, major, lifted
        tt = np.arange(b - a) / SR
        env = np.minimum(1, tt / 1.6) * np.exp(-np.maximum(0, tt - bar) / 0.9)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.004 * tt) for f in ch) / len(ch)
        pad += 0.5 * np.sin(2 * np.pi * ch[0] / 2 * tt)
        out[a:b] += pad * env
        for j, f in enumerate([ch[2] * 2, ch[1] * 2, ch[2] * 2, ch[0] * 4][:2]):
            s = a + int((0.0 + j * 2.0) * SR)
            bl = _bell(f, 2.6, 0.22)
            e = min(n, s + len(bl))
            if s < n:
                out[s:e] += bl[: e - s]
    shimmer = _lp_fast(rng.standard_normal(n), 5000) - _lp_fast(rng.standard_normal(n), 2500)
    out += shimmer * 0.5 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 9))
    return _fade(out / (np.abs(out).max() + 1e-9), 1.0, 1.5)


@recipe('music_float')
def music_float(secs, rng):
    """A light, floaty bed for a playful episode: soft plucked arpeggios over a slow pad, 96 bpm, C major pentatonic. The
    arpeggio thins out and rises as the episode goes on, and the last bar is one open chord."""
    n = int(secs * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60 / 96
    scale = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 784.0]
    chords = [(130.81, [0, 2, 4]), (110.0, [0, 2, 5]), (87.31, [1, 3, 5]), (98.0, [0, 3, 6])]
    bars = int(secs / (beat * 4)) + 1
    for b in range(bars):
        root, idx = chords[b % 4]
        a = int(b * beat * 4 * SR)
        last = (secs - b * beat * 4) < beat * 4 * 1.5
        ln = int(min(n - a, (beat * 4 + 1.2) * SR))
        if ln <= 0:
            break
        tt = np.arange(ln) / SR
        env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - beat * 4) / 0.7)
        pad = np.sin(2 * np.pi * root * tt) + 0.5 * np.sin(2 * np.pi * root * 2.005 * tt) + 0.3 * np.sin(2 * np.pi * root * 3 * tt)
        out[a:a + ln] += pad * env * 0.5
        steps = 8
        for k in range(steps):
            if last and k > 0:
                break
            note = scale[(idx[k % 3] + (k // 3) * 2 + (b // 4)) % len(scale)]
            s0 = a + int(k * beat * 0.5 * SR)
            pl = int(0.7 * SR)
            if s0 + pl >= n:
                break
            tp = np.arange(pl) / SR
            pluck = np.exp(-tp / 0.18) * (np.sin(2 * np.pi * note * tp) + 0.4 * np.sin(2 * np.pi * note * 2 * tp) * np.exp(-tp / 0.08))
            out[s0:s0 + pl] += pluck * (0.55 if k % 2 == 0 else 0.35)
    return _fade(out / (np.abs(out).max() + 1e-9), 0.8, 1.6)


def render(name, secs):
    if name not in RECIPES:
        raise KeyError(name)
    return RECIPES[name](secs, np.random.default_rng(sum(map(ord, name))))
