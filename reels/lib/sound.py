"""Sound from online libraries (Mixkit: free license for commercial video use, no attribution).
Files are downloaded into a cache at post time and not redistributed in the repo (the Mixkit license
does not allow sharing the files on their own). Every cue is listed in reels/SONIDO.md."""
import os, subprocess, urllib.request, wave
import numpy as np
SR = 44100
CACHE = os.environ.get("REELS_SOUND_CACHE", "/tmp/reels_sound_cache")
SFX = lambda i: f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3"
MUSIC = lambda i: f"https://assets.mixkit.co/music/{i}/{i}.mp3"

def fetch(url):
    os.makedirs(CACHE, exist_ok=True); fn = os.path.join(CACHE, url.split("/")[-1])
    if not os.path.exists(fn):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        open(fn, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return fn

def load(url, start=0.0, dur=None):
    """Decode to stereo float32 at 44.1 kHz."""
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", fetch(url)]
    if dur: cmd += ["-t", str(dur)]
    raw = subprocess.run(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def db(x): return 10 ** (x / 20)

class Mix:
    def __init__(self, dur): self.y = np.zeros((int(dur * SR), 2), np.float32); self.dur = dur
    def add(self, clip, at, gain_db=0.0, fade_out=0.0, max_len=None, pan=0.0):
        c = clip.copy()
        if max_len: c = c[: int(max_len * SR)]
        if fade_out: n = min(len(c), int(fade_out * SR)); c[-n:] *= np.linspace(1, 0, n)[:, None]
        c *= db(gain_db); c[:, 0] *= min(1, 1 - pan); c[:, 1] *= min(1, 1 + pan)
        i = int(at * SR); j = min(len(self.y), i + len(c))
        if i < len(self.y): self.y[i:j] += c[: j - i]
    def duck(self, t0, t1, gain_db=-8, ramp=0.15):
        """Lower everything already mixed between t0 and t1 (used to sit the music under a hit)."""
        g = np.ones(len(self.y), np.float32); i0, i1, r = int(t0 * SR), int(t1 * SR), int(ramp * SR)
        lo = db(gain_db); g[i0:i1] = lo
        g[max(0, i0 - r):i0] = np.linspace(1, lo, i0 - max(0, i0 - r)); g[i1:i1 + r] = np.linspace(lo, 1, len(g[i1:i1 + r]))
        self.y *= g[:, None]
    def write(self, path, peak_db=-1.0, lufs=-14.0):
        y = self.y.copy(); f = int(0.4 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
        y = y / max(1e-6, np.abs(y).max()) * db(peak_db)                 # clean peak normalise, no saturation
        tmp = path + ".raw.wav"
        with wave.open(tmp, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
        # broadcast-style loudness normalisation (Instagram plays around -14 LUFS), true peak under -1.5 dBTP
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", str(SR), path], check=True)
        os.remove(tmp)

def best_window(url, dur, search=(4, 50), bpm=124):
    """Start time (on a beat onset) of the loudest stretch of `dur` seconds — skips quiet intros."""
    y = load(url).mean(axis=1); hop = 512; n = len(y) // hop
    e = np.sqrt(np.add.reduceat(y[: n * hop] ** 2, np.arange(0, n * hop, hop)) / hop)
    fps = SR / hop; w = int(dur * fps); best, bt = -1, search[0]
    for s in range(int(search[0] * fps), min(int(search[1] * fps), n - w)):
        v = e[s:s + w].mean()
        if v > best: best, bt = v, s
    on = np.maximum(0, np.diff(e)); s = int(bt); k = s + int(np.argmax(on[s:s + int(fps * 60 / bpm)]))
    return k / fps
