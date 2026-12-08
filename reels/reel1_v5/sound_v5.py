"""Reel 1 v5 · sound.

Sound effects are recorded library sounds only: Mixkit (lib/sound.py) and the vidIQ sound-effect library
(WAVs in REELS_VIDIQ_SFX, see reels/SONIDO.md). No effect is synthesised here.
The bed music is still the original 124 BPM sketch (cold pulses and drone for the hook, warm pad on
"Good news.", warm theme D - A - Bm - G after the drop) until it is replaced by an AI-made track.
Times come from reel/timing.js; the feed gestures from reel/feed.js.
    python3 sound_v5.py OUT_DIR [MIXKIT_MUSIC_ID]  -> OUT_DIR/mix.m4a (full), OUT_DIR/sfx.m4a (effects only, "sin música")
Master: -14 LUFS, true peak -1.5 dBTP.
"""
import os, sys, json, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from sound import SR, SFX, MUSIC, Mix, load

HERE = os.path.dirname(os.path.abspath(__file__))
VIDIQ = os.environ.get("REELS_VIDIQ_SFX", "/tmp/reels_vidiq_sfx")
def js(name, var):
    return json.loads(open(os.path.join(HERE, "reel", name)).read().split(var + "=", 1)[1].strip().rstrip(";"))
T = js("timing.js", "window.TIMING")
FEED = js("feed.js", "window.FEED")
DUR, BEAT = T["DUR"], 60 / T["BPM"]
BAR = 4 * BEAT
rng = np.random.default_rng(3)


def lib(name, start=0.0, dur=None):
    """A vidIQ library WAV (whoosh/boom/foley...), decoded to stereo 44.1 kHz."""
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", os.path.join(VIDIQ, name + ".wav")]
    if dur: cmd += ["-t", str(dur)]
    raw = subprocess.run(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


# ---------------------------------------------------------------- bed music (sketch, to be replaced)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def n_(k): return int(k * SR)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x, axis=0)
def st(x, w=0.0):
    d = int(w * SR); r = np.concatenate([np.zeros(d), x])[: len(x)] if d else x
    return np.stack([x, r], 1).astype(np.float32)
def env(n, a, r):
    e = np.ones(n); na = max(1, n_(a)); e[:na] = np.linspace(0, 1, na)
    nr = min(n, n_(r)); e[-nr:] *= np.linspace(1, 0, nr) ** 2; return e
def reverb(x, size=2.2, mix=0.25, seed=1):
    n = n_(size); r = np.random.default_rng(seed)
    ir = r.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / (size * SR / 6.5))[:, None]
    ir = lp(ir, 6000); ir /= np.abs(ir).sum(0) ** 0.5 * 4
    wet = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
    return (x * (1 - mix) + wet * mix * 3).astype(np.float32)
def saw(f, n, det=0.0):
    t = np.arange(n) / SR; ph = (f * (1 + det) * t) % 1; return 2 * ph - 1
def sub(vol=0.9, f0=130, f1=42, dec=0.42):
    t = np.arange(n_(dec * 1.6)) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.035)
    return st(np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec * 2.2) * 1.4) * vol)
def kick(vol=0.8): return sub(vol, 150, 48, 0.28)
def clap(vol=0.25):
    t = np.arange(n_(0.25)) / SR; e = sum(np.exp(-np.clip(t - d, 0, None) / 0.03) * (t >= d) for d in (0, .011, .022))
    return reverb(st(bp(rng.normal(0, 1, len(t)), 900, 5000) * e * vol, 0.012), 1.0, 0.3)
def hat(vol=0.07):
    t = np.arange(n_(0.08)) / SR; return st(hp(rng.normal(0, 1, len(t)), 7000) * np.exp(-t / 0.018) * vol)
def pad(notes, dur, vol=0.12, cut=1800, a=0.6, r=0.8):
    n = n_(dur); y = np.zeros(n)
    for m in notes:
        for d in (-0.006, 0, 0.0055): y += saw(hz(m), n, d)
    return reverb(st(lp(y / (3 * len(notes)), cut, 2) * env(n, a, r) * vol, 0.012), 2.5, 0.35)
def drone(dur, vol=0.1):
    n = n_(dur); y = sum(saw(hz(m), n, d) for m in (38, 45) for d in (-0.004, 0.004)) / 4
    return st(lp(y, 600, 2) * env(n, 0.8, 0.05) * vol, 0.01)
def pluck(m, vol=0.14, dec=0.35):
    n = n_(dec * 2.2); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(2 * np.pi * hz(m) * 2 * t) + 0.12 * np.sin(2 * np.pi * hz(m) * 3 * t)
    return st(y * np.exp(-t / dec) * env(n, 0.003, 0.05) * vol)
def bass(m, dur, vol=0.32):
    n = n_(dur); t = np.arange(n) / SR
    return st((np.sin(2 * np.pi * hz(m) * t) + 0.25 * lp(saw(hz(m), n), 500)) * env(n, 0.01, 0.12) * vol)


def find_drop(url, lo=12.0, hi=19.0):
    """Time (s) in the track where its drop hits: the onset with the biggest jump in loudness between lo and hi."""
    y = load(url).mean(axis=1); hop = 512; n = len(y) // hop; fps = SR / hop
    e = np.sqrt((y[: n * hop].reshape(n, hop) ** 2).mean(1))
    db = 20 * np.log10(e + 1e-6); w = int(fps)                       # 1 s before vs 1 s after
    best, bk = -1e9, int(lo * fps)
    for k in range(int(lo * fps), int(hi * fps)):
        v = db[k:k + w].mean() - db[k - w:k].mean()
        if v > best: best, bk = v, k
    on = np.maximum(0, np.diff(db)); a = max(0, bk - int(.15 * fps))
    return (a + int(np.argmax(on[a:bk + int(.15 * fps)]))) / fps


def track_music(i):
    """A real Mixkit track, cut so that its own drop lands on the scan (T["DROP"])."""
    url = MUSIC(i); d = find_drop(url); start = d - T["DROP"]
    mus = Mix(DUR); mus.add(load(url, start, DUR), 0, fade_out=1.8)
    mus.duck(T["DROP"] - 0.12, T["DROP"] - 0.01, -14, 0.02)         # a short breath right before the drop
    for t0 in (T["SLAM"], T["DROP"]): mus.duck(t0, t0 + 0.25, -5, 0.1)
    print(f"music {i}: drop at {d:.2f}s in the track, starts at {start:.2f}s")
    return mus


def music():
    mus = Mix(DUR)
    # hook (cold): drone + low pulse every beat, stops dead at "Oh my god."
    mus.add(drone(T["OMG"] + 0.02, 0.16), 0)
    k = 0
    while k * BEAT < T["OMG"] - 0.05:
        mus.add(sub(0.55 if k % 2 else 0.75), k * BEAT); k += 1
    # "Good news.": warm pad that stays open until the drop
    mus.add(pad([62, 66, 69, 76], T["DROP"] - T["GOOD"] - 0.12, 0.09, 1200, a=0.5, r=0.3), T["GOOD"])
    # the key enters: pulses come back, building
    k = 0
    while T["KEY"] + k * BEAT < T["DROP"] - 0.2:
        t = T["KEY"] + 0.02 + k * BEAT
        mus.add(sub(0.3 + 0.4 * (t - T["KEY"]) / (T["DROP"] - T["KEY"]), 120, 45, .35), t); k += 1
    mus.duck(T["DROP"] - 0.14, T["DROP"] - 0.01, -30, 0.02)        # a breath of silence before the drop
    # after the drop: D - A - Bm - G
    chords = [(50, [62, 66, 69, 74]), (45, [61, 64, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74])]
    arp = [0, 2, 1, 3, 2, 1, 3, 2]
    t, b = T["DROP"], 0
    while t < DUR:
        root, notes = chords[b % 4]
        mus.add(pad(notes, BAR + 0.3, 0.075, 2200, a=0.08, r=0.4), t)
        for s in range(8): mus.add(pluck(notes[arp[s]] + 12, 0.1, 0.3), t + s * BEAT / 2, pan=(-.3 if s % 2 else .3))
        for s in range(4):
            mus.add(bass(root - 12 + 12 * (s == 3), BEAT * .9, 0.3), t + s * BEAT)
            mus.add(kick(0.7), t + s * BEAT)
            if s % 2: mus.add(clap(0.2), t + s * BEAT)
            mus.add(hat(0.05), t + s * BEAT + BEAT / 2)
        t += BAR; b += 1
    mus.duck(T["CALM"], T["END"], -4, 0.4)                          # the question breathes
    for t0 in (T["SLAM"], T["DROP"]): mus.duck(t0, t0 + 0.25, -7, 0.1)
    return mus


# ---------------------------------------------------------------- effects (recorded only)
def effects():
    fx = Mix(DUR)
    swish, low = lib("swish"), lib("whoosh_low")
    for i, w in enumerate(FEED["swipes"]):                        # air on each flick of the feed
        fx.add(swish if i % 2 == 0 else low, w["t0"] + w["d"] * 0.3, -9)
    for t0, d, a in FEED["peeks"]: fx.add(low, t0 + 0.05, -16)
    # WARNINGS slams in
    fx.add(low, T["SLAM"] - 0.3, -4)
    fx.add(lib("reveal"), T["SLAM"] - 0.01, -2)
    fx.add(load(SFX(772)), T["SLAM"] - 0.02, -6, max_len=1.2, fade_out=.4)
    fx.add(load(SFX(1530)), T["SLAM"], -10, max_len=.6, fade_out=.3)
    # the label lands on the screen and the camera pushes in on it
    fx.add(low, T["OMG"] - 0.3, -8)
    fx.add(load(SFX(1530)), T["OMG"], -10, max_len=.6, fade_out=.3)
    fx.add(load(SFX(1490)), T["GOOD"] - 0.3, -10, max_len=1.0, fade_out=.3)
    fx.add(load(SFX(1489)), T["KEY"] + 0.1, -9, max_len=1.6, fade_out=.5)
    # riser into the drop (ends on it)
    fx.add(load(SFX(790)), T["DROP"] - 2.6, -6, max_len=2.58, fade_out=.05)
    # drop / scan: cinematic impact; the label is torn off
    fx.add(lib("cine"), T["DROP"] - 0.01, -1, max_len=4.0, fade_out=1.5)
    fx.add(load(SFX(772)), T["DROP"] - 0.02, -6, max_len=1.2, fade_out=.5)
    fx.add(lib("tear", 0.0, 0.9), T["RIP"] - 0.08, -6, fade_out=.3)
    fx.add(load(SFX(3102)), T["RIP"] - 0.05, -12, max_len=.7, fade_out=.25)
    fx.add(swish, T["RIP"] + 0.05, -8)
    # end card
    fx.add(load(SFX(2633)), T["END"] - 0.15, -10, max_len=2.3, fade_out=.6)
    return fx


def write(mix, path):
    wav = path.replace(".m4a", ".wav"); mix.write(wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "alimiter=limit=0.7:level=false", "-c:a", "aac", "-b:a", "256k", path], check=True)
    os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    mus = track_music(int(sys.argv[2])) if len(sys.argv) > 2 else music()   # optional: Mixkit music id
    fx = effects()
    full = Mix(DUR); full.y = mus.y + fx.y
    write(full, os.path.join(out, "mix.m4a")); write(fx, os.path.join(out, "sfx.m4a"))
    print("wrote", out)
