"""Writes cue-sheet.md from motion.TEXT_CUES and build/sfx_events.json, with a sync check per tooth event:
at the video frame nearest each click, how high is that tooth above its socket in the motion model?

python cuesheet.py BUILD_DIR EPISODE_DIR
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M  # noqa: E402

bd, ep = sys.argv[1], sys.argv[2]
ev = json.load(open(os.path.join(bd, 'sfx_events.json')))
mj = json.load(open(os.path.join(bd, 'master.json')))

L = ['# Cue sheet: How a zipper works (SFX only)', '',
     'All times in seconds from the first frame (30 fps, frame = round(t*30)). Text cues are burned in by',
     '`src/composite.py`; every sound is synthesised by `src/audio.py` from the same motion model',
     '(`src/motion.py`) that drives the render, so tooth clicks are placed at the computed lock moment of each tooth.', '',
     '## Text cues', '', '| # | in | out | frames | words | text |', '|---|---|---|---|---|---|']
for i, (a, b, t) in enumerate(M.TEXT_CUES, 1):
    L.append(f'| {i} | {a:.2f} | {b:.2f} | {round(a*30)}-{round(b*30)} | {len(t.split())} | {t} |')

L += ['', '## SFX events', '',
      'Gain is linear, before mastering. Mastered as a whole by +%.2f dB gain and a 4x-oversampled true-peak limiter (ceiling %.2f dBTP).' % (mj['gain_db'], mj['ceiling_dbtp']),
      '', '"sync" for tooth events: the tooth\'s lift above its socket (model units; tooth thickness 0.45) at the',
      'nearest video frame. Lock = 0 means fully seated. For wedge events: tooth distance from the wedge tip.', '',
      '| t (s) | frame | beat | event | detail | gain | sync |', '|---|---|---|---|---|---|---|']
for e in ev:
    t = e['t']; f = round(t * 30); b = M.beat(t)
    det = e.get('note', '')
    sync = ''
    if e['kind'].startswith('tooth_'):
        s = M.slider_s(f / 30)
        D = e['y'] - s
        sync = f'lift {float(M.lift(D)):.3f}, delta {D - M.LOCK_D:+.3f}'
        det = f"{'left' if e['side']=='L' else 'right'} row tooth y={e['y']:+.1f}"
    elif e['kind'] == 'wedge_split':
        s = M.slider_s(f / 30)
        sync = f'{(e["y"] - s) - M.WEDGE_START:+.3f} from tip'
        det = f"{'left' if e['side']=='L' else 'right'} row tooth y={e['y']:+.1f} meets wedge"
    elif 't_end' in e:
        det = f"until {e['t_end']:.2f} s; {det}"
    L.append(f"| {t:.3f} | {f} | {b} | {e['kind']} | {det} | {e['gain']:.2f} | {sync} |")

n_lock = sum(1 for e in ev if e['kind'] == 'tooth_lock')
n_unl = sum(1 for e in ev if e['kind'] == 'tooth_unlock')
n_w = sum(1 for e in ev if e['kind'] == 'wedge_split')
L += ['', f'Totals: {len(ev)} events; {n_lock} tooth locks, {n_unl} tooth unlocks, {n_w} wedge splits.', '']
open(os.path.join(ep, 'cue-sheet.md'), 'w').write('\n'.join(L))
print('wrote cue-sheet.md', len(ev), 'events')
