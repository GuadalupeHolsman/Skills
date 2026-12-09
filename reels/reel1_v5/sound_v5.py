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
# Each feed video has its own sound, like a real TikTok/Reels feed: a snippet of a different Mixkit song
# (start second in the track) plus foley from the vidIQ library where the clip shows something audible.
TRACKS = [(138, 46.7), (34, 43.0), (128, 47.7), (132, 54.4), (146, 42.7), (623, 55.6), (489, 67.9), (875, 65.9),
          (400, 58.3), (127, 54.5), (50, 20.0), (738, 26.5), (130, 67.8), (676, 30.0), (147, 20.0), (31, 77.5)]
OMELETTE = (32, 38.3)                                            # the song the label cuts off
FOLEY = {1494: [("splash", 0.1, -8), ("bark", 0.3, -9)], 46874: [("ooh", 0.05, -12)], 51314: [("bounce", 0.05, -8)],
         45867: [("bark", 0.1, -10)], 50667: [("bark", 0.15, -12)], 39968: [("ooh", 0.05, -14)]}


def slot_audio(i):
    """feed slot -> (Mixkit music id, start s, foley list): every video its own song snippet."""
    clip = FEED["slots"][i]["clip"]
    mid, ss = OMELETTE if clip == 42910 else TRACKS[i % len(TRACKS)]
    return mid, ss + 3.1 * (i // len(TRACKS)), FOLEY.get(clip, [])


def lowpass(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x, axis=0).astype(np.float32)


def fade(c, a=0.03, r=0.06):
    c = c.copy(); na, nr = min(len(c), int(a * SR)), min(len(c), int(r * SR))
    c[:na] *= np.linspace(0, 1, na)[:, None]; c[len(c) - nr:] *= np.linspace(1, 0, nr)[:, None]
    return c


def feed_audio():
    """The feed's own sound. It changes on every swipe (when the next video is on screen) and is cut dead
    by the WARNING label at T["OMG"]. After it, the feed keeps moving behind the label, heard muffled."""
    fa, pre = Mix(DUR), Mix(DUR)
    sw = FEED["swipes"]
    starts = [0.0] + [w["t0"] + w["d"] * 0.5 for w in sw]          # a video "owns" the sound once it is half in
    ends = starts[1:] + [T["DROP"]]
    for i, (t0, t1) in enumerate(zip(starts, ends)):
        mid, ss, foley = slot_audio(i)
        after = t0 >= T["OMG"]
        if not after: t1 = min(t1 + 0.3, T["OMG"])                    # before the warning: each song bleeds into the next one (noise)
        if t1 - t0 < 0.05: continue
        c = load(MUSIC(mid), ss, t1 - t0 + 0.06)
        for name, off, g in foley:
            f = lib(name)[: max(0, int((t1 - t0 - off) * SR))]
            n = int(off * SR); c[n:n + len(f)] += f[: len(c) - n] * 10 ** (g / 20)
        if after:
            c = lowpass(c, 650)
            fa.add(fade(c, 0.02, 0.06), t0, -13)
        else:
            pre.add(fade(c, 0.01 if i else 0.0, 0.004 if t1 >= T["OMG"] - 1e-6 else 0.25), t0, 0)
    # loud and crushed like a phone speaker at full volume: drive + soft clip, then cut dead at the warning
    y = np.tanh(2.2 * pre.y) / np.tanh(2.2)
    fa.y += y * 10 ** (-4 / 20)
    return fa


def effects():
    fx = Mix(DUR)
    swish, low, pop, pop2 = lib("swish"), lib("whoosh_low"), lib("pop"), lib("pop2")
    click, soft, ding = lib("click"), lib("softclick"), lib("ding")
    fx.y += feed_audio().y
    fx.duck(T["SLAM"] - 0.15, T["SLAM"] + 0.6, -9, 0.05)            # the feed dips under "WARNINGS"
    for i, w in enumerate(FEED["swipes"]):                        # the flick itself
        fx.add(swish if i % 2 == 0 else low, w["t0"] + w["d"] * 0.3, -4 if w["t0"] < T["OMG"] else -10)
    # every caption line pops in with a short "pop" (alternating two takes so it does not sound looped)
    G2 = T["G2"]
    lines = [T["L1"], T["L2"], T["SLAM"] + .55, T["KEY"] + .3, T["KEY"] + .3 + G2, T["NEAR"] + .4, T["NEAR"] + .4 + G2,
             T["DROP"] + .5, T["DROP"] + .5 + G2, T["CALM"] + .15, T["CALM"] + .5]
    for i, t in enumerate(lines):
        fx.add(pop if i % 2 == 0 else pop2, t, -9 if t < T["CALM"] else -13)
    # "WARNINGS" slams in: the feed ducks under it
    fx.add(low, T["SLAM"] - 0.42, -6)
    fx.add(lib("reveal"), T["SLAM"] - 0.13, -3)
    fx.add(load(SFX(772)), T["SLAM"] - 0.13, -8, max_len=1.0, fade_out=.4)
    # THE WARNING LABEL lands on the phone: feed sound cut dead + heavy hit
    fx.add(low, T["OMG"] - 0.32, -6)
    fx.add(lib("explo"), T["OMG"] - 0.01, 0, max_len=1.8, fade_out=.8)
    fx.add(lib("cine"), T["OMG"] - 0.01, -6, max_len=2.2, fade_out=1.2)
    fx.add(load(SFX(1530)), T["OMG"], -10, max_len=.6, fade_out=.3)
    # the key enters from below, its sheen sweeps
    fx.add(low, T["KEY"] - 0.05, -5)
    fx.add(load(SFX(1489)), T["KEY"] + 0.4, -11, max_len=1.2, fade_out=.5)
    # riser into the scan (ends on it)
    fx.add(load(SFX(790)), T["DROP"] - 2.6, -9, max_len=2.58, fade_out=.05)
    # scan: confirmation + impact; the limit screen opens
    fx.add(ding, T["DROP"] - 0.01, -4)
    fx.add(lib("cine"), T["DROP"] - 0.01, -5, max_len=3.0, fade_out=1.5)
    fx.add(load(SFX(772)), T["DROP"] - 0.02, -9, max_len=1.0, fade_out=.5)
    fx.add(lib("tear", 0.0, 0.9), T["RIP"] - 0.08, -7, fade_out=.3)  # the label is torn off
    fx.add(swish, T["RIP"] + 0.05, -10)
    fx.add(low, T["DROP"] + 0.9, -12)                               # the key drops away
    # the counter 0 -> 45 (ease-out over 1.5 s): a soft tick every 5 minutes
    c0 = T["DROP"] + 0.55
    for v in range(5, 46, 5):
        k = 1 - (1 - (v - 0.5) / 45) ** (1 / 3)                      # invert eo: when round(45*eo) reaches v
        fx.add(soft, c0 + 1.5 * k, -6)
    # "Set limit" tapped -> "Limit set"
    tp = T["DROP"] + 2.45
    fx.add(click, tp, -6); fx.add(ding, tp + 0.08, -8)
    # calm: the screen dims, the phone turns off, the logo
    fx.add(low, T["CALM"], -14)
    fx.add(click, T["END"] - 0.1, -10)
    fx.add(load(SFX(2633)), T["END"] + 0.5, -15, max_len=2.3, fade_out=.6)
    return fx


def write(mix, path):
    wav = path.replace(".m4a", ".wav"); mix.write(wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "alimiter=limit=0.7:level=false", "-c:a", "aac", "-b:a", "256k", path], check=True)
    os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    mus = track_music(int(sys.argv[2])) if len(sys.argv) > 2 else music()   # optional: Mixkit music id
    mus.duck(0, T["OMG"], -60, 1.2)   # the feed videos carry their own songs: the music only comes in after the warning
    fx = effects()
    full = Mix(DUR); full.y = mus.y + fx.y
    write(full, os.path.join(out, "mix.m4a")); write(fx, os.path.join(out, "sfx.m4a"))
    print("wrote", out)
