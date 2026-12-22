"""Re-record only the opening line ("Stare at this dot.") in the same voice/model/tempo as the take."""
import base64, json, os, subprocess, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from takes import words_of
name, voice, text = sys.argv[1], sys.argv[2], sys.argv[3]
TEMPO = float(os.environ.get("TEMPO", "1.18"))
d_out = os.path.join(here, f"vo_{name}")
body = {"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                             data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req))
raw = os.path.join(d_out, "hook_raw.mp3")
open(raw, "wb").write(base64.b64decode(d["audio_base64"]))
ws = words_of(d["alignment"])
for w in ws:
    w["s"] /= TEMPO; w["e"] /= TEMPO
t0 = max(0, ws[0]["s"] - 0.06); t1 = ws[-1]["e"] + 0.3
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                f"rubberband=tempo={TEMPO}:transients=crisp,atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse",
                os.path.join(d_out, "hook.mp3")], check=True)
json.dump([{"w": x["w"], "s": x["s"] - t0, "e": x["e"] - t0} for x in ws], open(os.path.join(d_out, "hook.json"), "w"))
print(" ".join(f"{x['w']}@{x['s'] - t0:.2f}" for x in ws), "end", round(ws[-1]["e"] - t0, 2))
