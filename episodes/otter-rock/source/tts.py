import asyncio, json, edge_tts, sys
LINES = {
 "b1a": "Why does this sea otter keep a rock under her arm?",
 "b1b": "Watch. The white stripe... tucked away. Gone.",
 "b2": "She has a loose skin pocket under her front leg. A built-in pouch, so her paws stay free.",
 "b3": "Free to dig.",
 "b4a": "She floats on her back... and out comes the rock.",
 "b4b": "Her chest is the table. The rock is the anvil.",
 "b5a": "She swings the clam down.",
 "b5one": "One.",
 "b5two": "Two.",
 "b6a": "In a study of 196 sea otters, tool users had far less tooth damage.",
 "b6b": "The rock does the breaking, not her teeth.",
 "b7": "Done? The rock goes right back in the pocket.",
 "b8": "Which tap cracked it? The second, or the third? Comment two, or three!",
}
async def one(k, t):
    c = edge_tts.Communicate(t, "en-US-AndrewNeural", rate="-6%", boundary="WordBoundary")
    words=[]; audio=bytearray()
    async for ch in c.stream():
        if ch["type"]=="audio": audio+=ch["data"]
        elif ch["type"]=="WordBoundary":
            words.append({"w":ch["text"],"s":ch["offset"]/1e7,"d":ch["duration"]/1e7})
    open(f"vo/{k}.mp3","wb").write(audio)
    json.dump({"text":t,"words":words},open(f"vo/{k}.json","w"),indent=1)
async def main():
    import os
    for k,t in LINES.items():
        if os.path.exists(f"vo/{k}.json"): continue
        for i in range(5):
            try: await one(k,t); break
            except Exception as e: print(k,"retry",e.__class__.__name__); await asyncio.sleep(3)
asyncio.run(main())
