"""v3 narration: Chris on eleven_multilingual_v2, one whole take per video, natural speed, no processing.
python3 audio/v3/voice.py <video> ...  ->  audio/v3/<video>/take.wav + words.json  [{w, s, e}]"""
import base64, json, os, re, subprocess, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
VOICE = "iP95p4xoKVk53GoZ742B"  # Chris (picked by the team from full uncut takes)
SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.08}

def words_of(al):
    out, cur = [], None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace() or ch in "—":
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": s, "e": e}
        cur["w"] += ch; cur["e"] = e
    if cur: out.append(cur)
    return [w for w in out if re.search(r"[A-Za-z0-9]", w["w"])]

for name in sys.argv[1:]:
    d = os.path.join(here, name)
    body = {"text": open(os.path.join(d, "script.txt")).read().strip(), "model_id": "eleven_multilingual_v2", "voice_settings": SETTINGS}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req))
    raw = os.path.join(d, "raw.mp3"); open(raw, "wb").write(base64.b64decode(r["audio_base64"]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "48000", os.path.join(d, "take.wav")], check=True)
    ws = words_of(r["alignment"])
    json.dump(ws, open(os.path.join(d, "words.json"), "w"), indent=0)
    print(name, round(ws[-1]["e"], 2), "s", len(ws), "words")
    print("  ", " ".join(f"{i}:{w['w']}@{w['s']:.2f}" for i, w in enumerate(ws)))
