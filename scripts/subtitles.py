"""Optional: a sidecar subtitle file from the word timings (for the upload, not burned into the picture: the genre keeps
the frame free of captions).

python <skill>/scripts/subtitles.py <slug>
Reads  src/episodes/<slug>/episode.json (the script's sentences) and words.json
Writes out/<slug>/<slug>.srt: one cue per sentence, split in two lines when long.
"""
import re, sys, textwrap

from wi import load_episode, load_json, ep_dir, out_dir

slug = sys.argv[1]
ep = load_episode(slug)
words = load_json(ep_dir(slug) / 'words.json')


def ts(s):
    ms = int(round(s * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


cues, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r'[.?!]', w.get('p', '')):
        cues.append(cur)
        cur = []
if cur:
    cues.append(cur)
rows = []
for i, c in enumerate(cues, 1):
    text = ' '.join(w['w'] + w.get('p', '') for w in c)
    text = '\n'.join(textwrap.wrap(text, 42))
    end = c[-1]['e'] + 0.15
    rows.append(f'{i}\n{ts(c[0]["s"])} --> {ts(end)}\n{text}\n')
p = out_dir(slug) / f'{slug}.srt'
p.write_text('\n'.join(rows), encoding='utf-8')
print(f'{len(cues)} cues -> {p}')
