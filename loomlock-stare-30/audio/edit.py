# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""The stare: a narrated 5 s dare, 30 s of near-silence (a low drone + one tick a second), then the drop of
audio/afro.mp3 (126 BPM, one beat = 0.4764 s) lands the moment the 30 seconds are up."""
import os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf, json

PER = 0.4764
D0 = 27.424             # the track's drop
S0, S1 = 5.0, 35.0      # the stare: starts on "Go."
P = lambda k: S1 + k * PER
TOTAL = P(22) + 1.4
here = os.path.dirname(os.path.abspath(__file__))
y, _ = librosa.load(os.path.join(here, "afro.mp3"), sr=SR, mono=False)
if y.ndim == 1:
    y = np.stack([y, y])
n_tot = int((TOTAL + 0.3) * SR)
music = np.zeros((2, n_tot))
seg = y[:, int(D0 * SR): int((D0 + 22 * PER + 1.4) * SR)].copy()
fo = int(1.1 * SR)
seg[:, -fo:] *= np.linspace(1, 0, fo) ** 2
st = int(S1 * SR)
music[:, st: st + seg.shape[1]] += seg[:, : n_tot - st]


# ---- narration (Chris), one take per line
VO = [("hook", 0.25), ("ready", 4.1), ("go", S0 - 0.02),
      ("eyes", S0 + 5), ("half", S0 + 15), ("still", S0 + 21), ("almost", S0 + 26),
      ("three", S0 + 27), ("two", S0 + 28), ("one", S0 + 29),
      ("secs", P(0) + 0.12), ("forever", P(2)), ("imagine", P(6)), ("take", P(10)), ("do", P(15.3)), ("scan", P(17.5))]
voice = np.zeros(n_tot)
for k, at in VO:
    v, _ = librosa.load(os.path.join(here, "vo", f"{k}.mp3"), sr=SR, mono=True)
    i = int(at * SR)
    voice[i: i + len(v)] += v[: n_tot - i]
env = env_follow(voice, 0.01, 0.3)
duck = 1 - 0.55 * np.clip(env / (np.abs(voice).max() * 0.25), 0, 1)
music *= duck

B = Bus(TOTAL + 0.3, 60 / PER)
# the dare: a soft hit on "I dare you", a pluck on "30 seconds."
B.add(sub_drop(0.8, 60, 32), 0, at=0.0, gain=0.35)
B.add(pluck(["E5", "B5"], 0.3, 2600), 0, at=2.71, gain=0.14)  # "thirty seconds"
# 30 s of tension: a dark drone that opens up slowly, and one tick a second (tick ... tock)
drone = pad_chord(["A1", "E2", "A2", "C3"], S1 - 0.4, (220, 900), attack=2.5, release=0.3)
B.add(drone, 0, at=0.4, gain=0.09)
for i in range(30):
    f = 2600 if i % 2 == 0 else 2000
    n = int(0.025 * SR)
    tk = np.sin(2 * np.pi * f * tvec(n)) * np.exp(-tvec(n) / 0.005)
    B.add(tk, 0, at=S0 + i, gain=0.07 + (0.04 if i >= 25 else 0))
# time's up
bell = sum(a * np.sin(2 * np.pi * f * tvec(int(2.2 * SR))) * np.exp(-tvec(int(2.2 * SR)) / 0.6)
           for f, a in [(880, 1), (1760, 0.5), (2637, 0.25)])
B.add(reverb(np.stack([bell, bell]), 0.4), 0, at=S1, gain=0.28)
B.add(sub_drop(1.0), 0, at=S1, gain=0.45)
B.add(filt(whoosh(0.6, 500, 6000, peak=0.5), "highpass", 400), 0, at=P(15) - 0.45, gain=0.16)  # the dot fills the screen

mix = music + np.stack([voice, voice]) * 1.1 + B.x[:, :n_tot]
mix = mix / np.abs(mix).max() * 0.9
mix = limit(mix, -1.5)
raw = os.path.join(here, "raw.wav")
sf.write(raw, mix.T, SR)
dst = os.path.join(here, "mix.wav")
GAIN = float(os.environ.get("GAIN", "6.3"))
# one constant gain (no loudnorm: its dynamic mode would lift the quiet stare), then a peak limiter
mix = limit(mix * 10 ** (GAIN / 20), -1.2)
sf.write(dst, mix.T, SR, subtype="PCM_24")
json.dump({"S0": S0, "S1": S1, "total": TOTAL}, open(os.path.join(here, "timing.json"), "w"))
print("total", round(TOTAL, 3), "s  frames", round(TOTAL * 30), " I/peak", ebur128(dst))
