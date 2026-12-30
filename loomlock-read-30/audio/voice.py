"""One continuous acted take per video (eleven_v3, Matt, expressive, natural speed), plus its word timings.
python3 audio/voice.py <video> ...  ->  audio/<video>/take.mp3 + words.json  [{w, s, e}] in seconds of take.mp3"""
import base64, json, os, re, subprocess, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
VOICE = os.environ.get("VOICE_ID", "PWJZIB053RxeJa0GQo0W")  # Matt (natural, warm)
TEMPO = float(os.environ.get("TEMPO", "1.0"))  # no time-stretch: it made the voice sound robotic

def words_of(al):
    out, cur, intag = [], None, False
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch == "[": intag = True
        if intag:
            if ch == "]": intag = False
            continue
        if ch.isspace() or ch in "—":
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": s, "e": e}
        cur["w"] += ch; cur["e"] = e
    if cur: out.append(cur)
    return [w for w in out if re.search(r"[A-Za-z0-9]", w["w"])]

for name in sys.argv[1:]:
    d = os.path.join(here, name)
    text = open(os.path.join(d, "script.txt")).read().strip()
    body = {"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": float(os.environ.get("STAB", "0.0")), "similarity_boost": 0.75}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req))
    raw = os.path.join(d, "raw.mp3")
    open(raw, "wb").write(base64.b64decode(r["audio_base64"]))
    af = ["-af", f"rubberband=tempo={TEMPO}:transients=crisp"] if TEMPO != 1.0 else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, *af, "-ar", "48000", os.path.join(d, "take.wav")], check=True)
    ws = words_of(r["alignment"])
    for w in ws:
        w["s"] = round(w["s"] / TEMPO, 3); w["e"] = round(w["e"] / TEMPO, 3)
    json.dump(ws, open(os.path.join(d, "words.json"), "w"), indent=0)
    print(name, round(ws[-1]["e"], 2), "s", len(ws), "words")
    print("  ", " ".join(f"{i}:{w['w']}@{w['s']:.2f}" for i, w in enumerate(ws)))
