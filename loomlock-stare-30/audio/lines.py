"""Narration, one ElevenLabs take per line (voice: Chris) -> audio/vo/<id>.mp3 + <id>.json (word timings).
Lines are placed on the timeline by audio/edit.py."""
import base64, json, os, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
VOICE = "iP95p4xoKVk53GoZ742B"  # Chris
LINES = {
    "hook": "You have no idea what happens when you stare at this dot for thirty seconds.",
    "ready": "Ready?",
    "go": "Go.",
    "eyes": "Eyes on the dot.",
    "half": "Halfway there.",
    "still": "Still with me?",
    "almost": "Almost...",
    "three": "Three.",
    "two": "Two.",
    "one": "One.",
    "secs": "Thirty seconds.",
    "forever": "Felt like forever, right?",
    "imagine": "Now imagine thirty minutes.",
    "take": "Take back thirty minutes a day.",
    "do": "Do your thirty.",
    "scan": "Scan a key. Live now, post later.",
}
only = sys.argv[1:] or list(LINES)
for k in only:
    body = {"text": LINES[k], "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))
    open(os.path.join(here, "vo", f"{k}.mp3"), "wb").write(base64.b64decode(d["audio_base64"]))
    al = d["alignment"]
    words, cur = [], None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": s, "e": e}
        cur["w"] += ch; cur["e"] = e
    if cur: words.append(cur)
    json.dump(words, open(os.path.join(here, "vo", f"{k}.json"), "w"))
    print(k, " ".join(f"{w['w']}@{w['s']:.2f}" for w in words), f"end {words[-1]['e']:.2f}")
