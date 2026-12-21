"""Narration: ElevenLabs text-to-speech with timestamps -> vo.mp3, alignment.json, words.json."""
import base64, json, os, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
VOICE = sys.argv[1]
text = open(os.path.join(here, "script.txt")).read().strip()
body = {"text": text, "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True}}
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                             data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req))
open(os.path.join(here, "vo.mp3"), "wb").write(base64.b64decode(d["audio_base64"]))
al = d["alignment"]
json.dump(al, open(os.path.join(here, "alignment.json"), "w"))
words, cur = [], None
for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if ch.isspace():
        if cur: words.append(cur); cur = None
        continue
    if cur is None: cur = {"w": "", "s": s, "e": e}
    cur["w"] += ch; cur["e"] = e
if cur: words.append(cur)
json.dump(words, open(os.path.join(here, "words.json"), "w"), indent=0)
for i, w in enumerate(words): print(i, w["w"], round(w["s"], 2))
print("chars", len(text))
