"""Shared timing for the otter episode: voice clip placement, word captions, hits."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
DURATION = 45.6          # seconds
FRAMES = int(round(DURATION * FPS))   # 1368

# clip id -> clip start (s). Each clip's first word sits 0.10 s into it, so b1a's first word is at 0.400 s.
CLIPS = [
    ("b1a", 0.30), ("b1b", 3.20), ("b2", 6.95), ("b3", 12.85),
    ("b4a", 16.10), ("b4b", 19.15), ("b5a", 22.30), ("b5one", 24.25), ("b5two", 25.45),
    ("b6a", 29.70), ("b6b", 35.10), ("b7", 37.60), ("b8", 40.60),
]
H1, H2, H3 = 24.30, 25.50, 27.90   # clam strikes (3rd is the slow-mo crack)

GOLD = {"rock", "stripe", "gone", "pocket", "pouch", "free", "dig", "back", "anvil", "table",
        "one", "two", "196", "teeth", "second", "third", "three"}


def words():
    out = []
    for cid, start in CLIPS:
        d = json.load(open(os.path.join(HERE, "vo", cid + ".json")))
        for w in d["words"]:
            out.append({"word": w["w"], "start": round(start + w["s"], 3),
                        "end": round(start + w["s"] + w["d"], 3), "clip": cid})
    # display window: until next word starts (if close) else a short tail
    for i, w in enumerate(out):
        nxt = out[i + 1]["start"] if i + 1 < len(out) else 99
        w["show_until"] = round(min(nxt, w["end"] + 0.35), 3) if nxt - w["end"] < 0.7 else round(w["end"] + 0.35, 3)
        w["gold"] = w["word"].lower().strip("?.,!") in GOLD
    return out


if __name__ == "__main__":
    ws = words()
    json.dump({"fps": FPS, "duration": DURATION, "frames": FRAMES, "clips": CLIPS,
               "hits": [H1, H2, H3], "words": ws}, open(os.path.join(HERE, "captions.json"), "w"), indent=1)
    # SRT
    def ts(s):
        ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
    with open(os.path.join(HERE, "captions.srt"), "w") as f:
        for i, w in enumerate(ws, 1):
            f.write(f"{i}\n{ts(w['start'])} --> {ts(w['show_until'])}\n{w['word']}\n\n")
    print(len(ws), "words; first", ws[0], "last", ws[-1])
