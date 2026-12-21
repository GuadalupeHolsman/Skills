# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""Soundtrack for the 30-minute challenge.
The narration (audio/vo.mp3 + words.json) is tightened: every pause between words is capped, so the
challenge moves fast. The music bed (audio/bed.mp3, ElevenLabs music, 112 BPM, 4-bar phrases that end
in a ticking stop) runs under it; at "something weird happens" it goes soft and far away, and comes back
for the finish. SFX: a stamp, rule ticks, the key, a clock roll on every "Minute ...", a bell on 30:00.
Writes ../public/mix.wav (-14 LUFS) and ../public/words.json (word times in the final mix)."""
import json, os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
words = json.load(open(os.path.join(here, "words.json")))
vo, _ = librosa.load(os.path.join(here, "vo.mp3"), sr=SR, mono=True)

# ---------------------------------------------------------------- tighten the narration
LEAD = 0.25
CAP = 0.32  # longest pause kept between words
EXTRA = {3: 0.15, 25: 0.1, 69: 0.25, 70: 0.5, 81: 0.3, 96: 0.25}  # a bit of air where the story turns
pieces, out_w, shift, prev = [np.zeros(int(LEAD * SR))], [], LEAD, 0
for i, w in enumerate(words):
    out_w.append({"w": w["w"], "s": round(w["s"] + shift, 3), "e": round(w["e"] + shift, 3)})
    if i + 1 == len(words):
        break
    gap = words[i + 1]["s"] - w["e"]
    keep = min(gap, CAP)
    cut_a = w["e"] + keep / 2
    cut_b = words[i + 1]["s"] - keep / 2
    a, b = int(cut_a * SR), int(cut_b * SR)
    seg = vo[prev:a].copy()
    n = min(len(seg), int(0.004 * SR))
    if n:
        seg[-n:] *= np.linspace(1, 0, n)
    pieces.append(seg)
    pad = EXTRA.get(i, 0.0)
    if pad:
        pieces.append(np.zeros(int(pad * SR)))
    shift += -(cut_b - cut_a) + pad
    prev = b
pieces.append(vo[prev:])
voice = np.concatenate(pieces)
END = out_w[-1]["e"] + 2.6
TOTAL = END
voice = np.pad(voice, (0, max(0, int(TOTAL * SR) - len(voice))))[: int(TOTAL * SR)]
json.dump({"total": round(TOTAL, 3), "words": out_w}, open(os.path.join(root, "public", "words.json"), "w"), indent=0)
t = lambda i: out_w[i]["s"]  # noqa: E731

# ---------------------------------------------------------------- music bed
n = int(TOTAL * SR)
bed_src, _ = librosa.load(os.path.join(here, "bed.mp3"), sr=SR, mono=False)
bed_src = bed_src / np.sqrt(np.mean(bed_src[:, : int(41 * SR)] ** 2)) * 0.06
PHRASE = 4 * 4 * 60 / 112  # 4 bars
first = 0.046
usable = 41.5
bed = np.zeros((2, n))
pos, src = 0.0, first
while pos < TOTAL:  # play the track; past its end, start the last full phrases again
    if src + PHRASE > usable:
        src = first + PHRASE
    seg = bed_src[:, int(src * SR): int((src + PHRASE) * SR)]
    i0 = int(pos * SR)
    i1 = min(n, i0 + seg.shape[1])
    bed[:, i0:i1] += seg[:, : i1 - i0]
    pos += PHRASE
    src += PHRASE
# "something weird happens" -> far away (low-passed, quieter) until "Thirty."
w0, w1 = t(60), t(70)
k0, k1 = int(w0 * SR), int(w1 * SR)
far = np.stack([filt(c[k0:k1], "lowpass", 900) for c in bed])
ramp = np.clip(np.linspace(0, (k1 - k0) / SR / 0.6, k1 - k0), 0, 1)
bed[:, k0:k1] = bed[:, k0:k1] * (1 - ramp) * 1.0 + far * ramp * 0.8
# a beat of silence right before "Thirty." so the bell lands clean
z0, z1 = int((t(70) - 0.35) * SR), int((t(70) + 0.02) * SR)
bed[:, z0:z1] *= np.linspace(1, 0, z1 - z0) ** 2
fo = int(0.9 * SR)
bed[:, -fo:] *= np.linspace(1, 0, fo) ** 2

# ---------------------------------------------------------------- sfx
sfx = Bus(TOTAL + 1, 112)
sfx.add(sub_drop(0.5), 0, 0.35, at=t(3))  # CHALLENGE stamp
sfx.add(reverb(np.stack([clap(True), clap(True)]), 0.2), 0, 0.25, at=t(3))
for i in (4, 6, 8):  # the three rules
    sfx.add(pluck(["A5"], 0.12, 2500), 0, 0.16, at=t(i))
ping = sum(a * np.sin(2 * np.pi * f * tvec(int(0.8 * SR))) * np.exp(-tvec(int(0.8 * SR)) / 0.22) for f, a in [(1318.5, 1), (2637, 0.4)])
sfx.add(reverb(np.stack([ping, ping]), 0.35), 0, 0.2, at=t(23) - 0.05)  # the key scans
def tick(at, g=0.12):
    sfx.add(np.sin(2 * np.pi * 2600 * tvec(int(0.02 * SR))) * np.exp(-tvec(int(0.02 * SR)) / 0.004), 0, g, at=at)
for i in (26, 29, 33, 41, 51, 58, 68):  # "Minute ..." -> the clock rolls forward
    for k in range(7):
        tick(t(i) + k * 0.045, 0.1)
    sfx.add(filt(whoosh(0.3, 800, 5000, peak=0.5), "highpass", 600), 0, 0.12, at=t(i))
for k in range(2):  # "Twice."
    sfx.add(pluck(["E6"], 0.1, 3000), 0, 0.14, at=t(57) + k * 0.28)
bell = sum(a * np.sin(2 * np.pi * f * tvec(int(2.2 * SR))) * np.exp(-tvec(int(2.2 * SR)) / 0.6) for f, a in [(880, 1), (1760, 0.5), (2637, 0.25)])
sfx.add(reverb(np.stack([bell, bell]), 0.4), 0, 0.32, at=t(70))  # 30:00
sfx.add(sub_drop(0.6), 0, 0.3, at=t(70))
for k in range(10):  # confetti pops
    sfx.add(pluck([["C6", "E6", "G6", "C7"][k % 4]], 0.08, 3000), 0, 0.07, pan=0.6 * np.sin(k * 1.7), at=t(70) + 0.15 + k * 0.06)

# ---------------------------------------------------------------- mix
env = env_follow(voice, 0.01, 0.25)
duck = 1 - 0.5 * np.clip(env / (env.max() * 0.3), 0, 1)
mix = bed * duck * 0.6 + np.stack([voice, voice]) * 1.0 + sfx.x[:, :n]
mix = mix / np.abs(mix).max() * 0.9
mix = limit(mix, -1.5)
raw = os.path.join(here, "raw.wav")
sf.write(raw, mix.T, SR)
dst = os.path.join(root, "public", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", dst], check=True)
os.remove(raw)
print("total", round(TOTAL, 3), "s  frames", round(TOTAL * 30), " I/peak", ebur128(dst))
print(" ".join(f"{i}:{w['w']}@{round(w['s'] * 30)}" for i, w in enumerate(out_w)))
