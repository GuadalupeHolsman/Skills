"""Narration as ONE continuous take (eleven_v3, acted with audio tags), then cut into the lines the edit places.
python3 audio/takes.py <name>=<voice_id> ...  ->  audio/vo_<name>/full.mp3 + <line>.mp3/.json"""
import base64, json, os, re, sys, subprocess, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
SCRIPT = """[mischievously] You have no idea what happens when you stare at this dot. [whispers] Ready? ... Go.
[intense] Stare at this dot.
Keep staring.
[playfully] Still with me?
Almost...
Three. Two. One.
[excited] Thirty seconds. Felt like forever, right? [laughs]
Now imagine thirty minutes.
Take back thirty minutes a day.
Do your thirty. Scan a key. Live now, post later."""
# line id -> (first word, number of words)
LINES = [("hook", 12), ("ready", 1), ("go", 1), ("eyes", 4), ("half", 2), ("still", 3), ("almost", 1),
         ("three", 1), ("two", 1), ("one", 1), ("secs", 2), ("forever", 4), ("imagine", 4), ("take", 6), ("do", 3), ("scan", 7)]

def words_of(al):
    out, cur, intag = [], None, False
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch == "[": intag = True
        if intag:
            if ch == "]": intag = False
            continue
        if ch.isspace() or (ch == "." and cur is None):
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": s, "e": e}
        cur["w"] += ch; cur["e"] = e
    if cur: out.append(cur)
    return [w for w in out if re.search(r"[A-Za-z]", w["w"])]

def main():
  for arg in sys.argv[1:]:
      name, voice = arg.split("=")
      d_out = os.path.join(here, f"vo_{name}"); os.makedirs(d_out, exist_ok=True)
      body = {"text": SCRIPT, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": float(os.environ.get("SPEED", "1.15"))}}
      req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                                   data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
      d = json.load(urllib.request.urlopen(req))
      raw = os.path.join(d_out, "raw.mp3")
      open(raw, "wb").write(base64.b64decode(d["audio_base64"]))
      ws = words_of(d["alignment"])
      # tighter delivery: time-stretch the whole take (pitch kept), and the word timings with it
      TEMPO = float(os.environ.get("TEMPO", "1.0"))
      full = os.path.join(d_out, "full.mp3")
      subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"rubberband=tempo={TEMPO}:transients=crisp", full], check=True)
      for w in ws:
          w["s"] /= TEMPO; w["e"] /= TEMPO
      assert len(ws) == sum(n for _, n in LINES), (len(ws), [w["w"] for w in ws])
      i, segs = 0, []
      for k, n in LINES:
          segs.append((k, ws[i:i + n])); i += n
      for j, (k, w) in enumerate(segs):
          t0 = max(0, w[0]["s"] - 0.06)
          nxt = segs[j + 1][1][0]["s"] if j + 1 < len(segs) else w[-1]["e"] + 1.5
          t1 = min(nxt - 0.06, w[-1]["e"] + (1.0 if k == "forever" else 0.3))
          subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", full,
                          "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse", os.path.join(d_out, f"{k}.mp3")], check=True)
          json.dump([{"w": x["w"], "s": x["s"] - t0, "e": x["e"] - t0} for x in w], open(os.path.join(d_out, f"{k}.json"), "w"))
      print(name, "ok", " | ".join(f"{k}:{w[0]['s']:.1f}" for k, w in segs))


if __name__ == "__main__":
    main()
