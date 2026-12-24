"""The free voice: Microsoft Edge neural voices through the edge-tts package (pip install edge-tts). No account or key.
Used by voice.py when there is no ElevenLabs key. Returns word timings in the same shape voice.py builds from
ElevenLabs' character timestamps: [{"w": "Poof", "s": 0.05, "e": 0.4, "p": "."}, ...] (p: the punctuation after it).
Numbers are spoken as the service reads them, so write them out in the script ("one point three seconds").
"""
import asyncio, re, time

TOKEN = re.compile(r"[\w'’]+")


def _run(text, voice, rate, pitch):
    import edge_tts

    async def go():
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary')
        audio, bounds = bytearray(), []
        async for ch in com.stream():
            if ch['type'] == 'audio':
                audio += ch['data']
            elif ch['type'] == 'WordBoundary':
                bounds.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
        return bytes(audio), bounds

    return asyncio.run(go())


def synth(text, out_mp3, voice='en-US-GuyNeural', rate='+0%', pitch='+0Hz', tries=6):
    last = None
    for k in range(tries):
        try:
            audio, bounds = _run(text, voice, rate, pitch)
            if audio and bounds:
                break
        except Exception as e:  # the service drops connections now and then: wait and retry
            last = e
            time.sleep(2 + 2 * k)
    else:
        raise SystemExit(f'The free voice failed after {tries} tries: {last}')
    out_mp3.write_bytes(audio)
    # the service reports words; take the punctuation that follows each from the script itself
    script = [(m.group(0), m.end()) for m in TOKEN.finditer(text)]
    words = []
    si = 0
    for s, e, w in bounds:
        parts = TOKEN.findall(w)
        if not parts:
            continue
        for part in parts:
            if si >= len(script):
                break
            end = script[si][1]
            nxt = script[si + 1] if si + 1 < len(script) else None
            tail = text[end: (text.find(nxt[0], end) if nxt else len(text))]
            words.append({'w': script[si][0], 's': round(s, 3), 'e': round(e, 3), 'p': ''.join(c for c in tail if c.strip())})
            si += 1
    if si != len(script):
        raise SystemExit(f'Word timings do not line up with the script ({si} of {len(script)} words): rewrite numbers and symbols as words.')
    return words
