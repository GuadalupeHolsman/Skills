"""Reel 1 v5 · sound design in the style of a product spot.

Music is synthesised here (original, no license): cold low pulses and drone for the hook, a warm swell on
"Good news.", a riser into the drop at 9.4 s and a warm 124 BPM theme after it (D - A - Bm - G).
Hits come from Mixkit (lib/sound.py, listed in reels/SONIDO.md).
    python3 sound_v5.py OUT_DIR      -> OUT_DIR/mix.m4a (full), OUT_DIR/sfx.m4a (effects only, "sin música")
Master: -14 LUFS, true peak -1.5 dBTP.
"""
import os, sys, json
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import sound
from sound import SR, SFX, Mix, load

HERE = os.path.dirname(os.path.abspath(__file__))
DUR, BEAT = 16.5, 60 / 124
BAR = 4 * BEAT
T = dict(SLAM=1.6, OMG=103 / 30, GOOD=4.15, KEY=5.2, NEAR=7.3, DROP=9.4, RIP=9.9, CALM=12.0, END=14.0)
rng = np.random.default_rng(3)


def hz(n): return 440 * 2 ** ((n - 69) / 12)
def n_(k): return int(k * SR)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x, axis=0)
def st(x, w=0.0):
    """mono -> stereo with a tiny Haas width."""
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


# ---------------------------------------------------------------- instruments
def sub(vol=0.9, f0=130, f1=42, dec=0.42):
    t = np.arange(n_(dec * 1.6)) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.035)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec * 2.2)
    click = hp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t / 0.004) * 0.25
    return st(np.tanh((y + click) * 1.4) * vol)
def kick(vol=0.8): return sub(vol, 150, 48, 0.28)
def boom(vol=1.0):
    y = sub(vol, 90, 32, 1.6)[:, 0]
    nz = lp(rng.normal(0, 1, len(y)), 900) * np.exp(-np.arange(len(y)) / (0.25 * SR)) * 0.5
    return reverb(st(y + nz), 3.0, 0.3)
def clap(vol=0.25):
    t = np.arange(n_(0.25)) / SR; e = sum(np.exp(-np.clip(t - d, 0, None) / 0.03) * (t >= d) for d in (0, .011, .022))
    return reverb(st(bp(rng.normal(0, 1, len(t)), 900, 5000) * e * vol, 0.012), 1.0, 0.3)
def hat(vol=0.07):
    t = np.arange(n_(0.08)) / SR; return st(hp(rng.normal(0, 1, len(t)), 7000) * np.exp(-t / 0.018) * vol)
def swish(d=0.28, vol=0.18, up=True):
    n = n_(d); t = np.linspace(0, 1, n); y = rng.normal(0, 1, n)
    out = np.zeros(n); seg = 512
    for i in range(0, n, seg):                               # sweeping band-pass = air moving past the glass
        k = t[i] if up else 1 - t[i]; c = 600 + 5000 * k
        out[i:i + seg] = bp(y[max(0, i - 2048):i + seg], c * .6, min(c * 1.6, 20000))[-len(y[i:i + seg]):]
    return st(out * np.sin(np.pi * t) ** 1.5 * vol, 0.008)
def tick(vol=0.12):
    t = np.arange(n_(0.03)) / SR; return st(np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.004) * vol)
def saw(f, n, det=0.0):
    t = np.arange(n) / SR; ph = (f * (1 + det) * t) % 1; return 2 * ph - 1
def pad(notes, dur, vol=0.12, cut=1800, a=0.6, r=0.8, warm=True):
    n = n_(dur); y = np.zeros(n)
    for m in notes:
        for d in (-0.006, 0, 0.0055): y += saw(hz(m), n, d) * (1 if warm else .8)
    y = lp(y / (3 * len(notes)), cut, 2) * env(n, a, r) * vol
    return reverb(st(y, 0.012), 2.5, 0.35)
def drone(dur, vol=0.1):
    n = n_(dur); t = np.arange(n) / SR
    y = sum(saw(hz(m), n, d) for m in (38, 45) for d in (-0.004, 0.004)) / 4
    y = lp(y, 380 + 220 * np.sin(2 * np.pi * 0.35 * t).mean(), 2) * env(n, 0.8, 0.05) * vol
    shimmer = np.sin(2 * np.pi * hz(81) * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / BEAT / 2)) * 0.012
    return st(y + shimmer * env(n, 1.0, 0.05), 0.01)
def pluck(m, vol=0.14, dec=0.35):
    n = n_(dec * 2.2); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(2 * np.pi * hz(m) * 2 * t) + 0.12 * np.sin(2 * np.pi * hz(m) * 3 * t))
    return st(y * np.exp(-t / dec) * env(n, 0.003, 0.05) * vol)
def bass(m, dur, vol=0.32):
    n = n_(dur); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * hz(m) * t) + 0.25 * lp(saw(hz(m), n), 500)
    return st(y * env(n, 0.01, 0.12) * vol)
def bell(m, vol=0.1):
    n = n_(1.8); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t / (0.9 / k)) for k, a in ((1, 1), (2.76, .3), (5.4, .12)))
    return reverb(st(y * vol), 2.0, 0.4)
def riser(dur, vol=0.35):
    n = n_(dur); t = np.linspace(0, 1, n); y = rng.normal(0, 1, n); out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        c = 300 + 9000 * t[i] ** 2; out[i:i + seg] = bp(y[max(0, i - 4096):i + seg], c * .7, min(c * 1.4, 20000))[-len(y[i:i + seg]):]
    tone = sum(saw(hz(62) * (1 + 1.0 * t ** 2.2), n, d) for d in (-.01, .01)) / 2
    return reverb(st((out * 0.8 + lp(tone, 2500) * 0.35) * t ** 2.4 * vol, 0.01), 1.5, 0.25)


# ---------------------------------------------------------------- score
def build():
    mus, fx = Mix(DUR), Mix(DUR)
    feed = json.loads(open(os.path.join(HERE, "reel", "feed.js")).read().split("=", 1)[1].rstrip(";\n"))
    # HOOK (cold): drone + a low pulse on every beat, stops dead at "Oh my god."
    mus.add(drone(T["OMG"] + 0.02, 0.16), 0)
    for k in range(int(T["OMG"] / BEAT) + 1):
        if k * BEAT < T["OMG"] - 0.05: mus.add(sub(0.55 if k % 2 else 0.75), k * BEAT)
    # feed gestures: air swish on release, soft tick when the clip lands
    for w in feed["swipes"]:
        fx.add(swish(min(.32, w["d"] * .8), 0.16), w["t0"] + w["d"] * .25); fx.add(tick(0.08), w["t0"] + w["d"])
    for t0, d, a in feed["peeks"]: fx.add(swish(0.2, 0.08), t0 + .05); fx.add(swish(0.22, 0.06, up=False), t0 + d * .5)
    # LABEL SLAM 1.6
    fx.add(swish(0.3, 0.25), T["SLAM"] - 0.3)
    fx.add(boom(0.9), T["SLAM"]); fx.add(load(SFX(772)), T["SLAM"] - 0.02, -4, max_len=1.2, fade_out=.4)
    fx.add(load(SFX(1530)), T["SLAM"], -10, max_len=.6, fade_out=.3)
    # "OH MY GOD." 3.43: everything cuts, one dry click
    fx.add(load(SFX(2364)), T["OMG"], -6, max_len=.5)
    # "GOOD NEWS." 4.15: warm swell + bell
    fx.add(swish(0.4, 0.12), T["GOOD"] - 0.25)
    mus.add(pad([62, 66, 69, 76], T["DROP"] - T["GOOD"] - 0.12, 0.09, 1200, a=0.35, r=0.3), T["GOOD"])
    for i, m in enumerate((74, 78, 81)): mus.add(bell(m, 0.06), T["GOOD"] + 0.06 + i * BEAT / 2)
    # KEY enters 5.2: pulses come back, warmer, building
    fx.add(swish(0.6, 0.14), T["KEY"] + 0.1)
    for k in range(int((T["DROP"] - T["KEY"]) / BEAT) + 1):
        t = T["KEY"] + 0.02 + k * BEAT
        if t < T["DROP"] - 0.2: mus.add(sub(0.35 + 0.35 * (t - T["KEY"]) / 4.2, 120, 45, .35), t)
    # riser into the drop, with a breath of silence right before it
    mus.add(riser(T["DROP"] - T["NEAR"] - 0.1, 0.32), T["NEAR"])
    fx.add(load(SFX(790)), T["DROP"] - 2.0, -12, max_len=1.92, fade_out=.1)
    mus.duck(T["DROP"] - 0.14, T["DROP"] - 0.01, -30, 0.02)
    # DROP 9.4: scan, impact, ring, rip
    fx.add(boom(1.0), T["DROP"]); fx.add(load(SFX(772)), T["DROP"] - 0.02, -3, max_len=1.4, fade_out=.5)
    fx.add(load(SFX(2344)), T["DROP"] + 0.02, -9, max_len=1.6, fade_out=.5)
    fx.add(load(SFX(3102)), T["RIP"] - 0.05, -8, max_len=.7, fade_out=.25)
    fx.add(swish(0.45, 0.2), T["RIP"])
    # THEME after the drop: D - A - Bm - G, 124 BPM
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
    # CALM 12: theme thins out (handled by duck), END 14: sparkle + logo pop
    mus.duck(T["CALM"], T["END"], -4, 0.4)
    fx.add(load(SFX(2633)), T["END"] - 0.15, -10, max_len=2.3, fade_out=.6)
    fx.add(load(SFX(2364)), 14.1, -10, max_len=.4)
    fx.add(bell(86, 0.07), 14.1)
    # duck the music under each big hit
    for t0 in (T["SLAM"], T["DROP"]): mus.duck(t0, t0 + 0.25, -7, 0.1)
    return mus, fx


def write(mix, path):
    wav = path.replace(".m4a", ".wav"); mix.write(wav)
    os.system(f"ffmpeg -loglevel error -y -i {wav} -c:a aac -b:a 256k {path} && rm {wav}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    mus, fx = build()
    full = Mix(DUR); full.y = mus.y + fx.y
    write(full, os.path.join(out, "mix.m4a")); write(fx, os.path.join(out, "sfx.m4a"))
    print("wrote", out)
