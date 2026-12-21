# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""Score + SFX for 'Do your 30' (120 BPM, 44 beats = 22 s). Timeline mirrors src/timeline.ts."""
import os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa
import soundfile as sf

BPM = 120
DUR = 22.6
B = Bus(DUR, BPM)
seed(30)
here = os.path.dirname(os.path.abspath(__file__))

# Chords: Am - F - C - G (one per bar)
CH = [["A3", "C4", "E4"], ["F3", "A3", "C4"], ["C4", "E4", "G4"], ["G3", "B3", "D4"]]
BASS = ["A1", "F1", "C2", "G1"]

K, CL, H, HO = kick(), clap(), hat(), hat(True)


def groove(b0, b1, full=True, pad_cut=2600):
    kicks = []
    for b in range(b0, b1):
        B.add(K, b, 0.9)
        kicks.append(b * 0.5)
        if b % 2 == 1:
            B.add(CL, b, 0.45, 0.1)
        B.add(H, b + 0.5, 0.18, 0.3)
        if full:
            B.add(H, b + 0.25, 0.07, -0.3)
            B.add(H, b + 0.75, 0.07, -0.3)
            B.add(bass_note(BASS[(b // 4) % 4], 0.22), b + 0.5, 0.55)
    for bar in range(b0 // 4, (b1 + 3) // 4):
        start = max(bar * 4, b0)
        ln = (min(bar * 4 + 4, b1) - start) * 0.5
        if ln > 0:
            B.add(pad_chord(CH[bar % 4], ln, pad_cut), start, 0.35)
    return kicks


# ---- montage 0..25 (pickup: groove from beat 0)
groove(0, 22)
# burst 22..25: 16th plucks + riser into the cut
for i in range(12):
    b = 22 + i * 0.25
    B.add(K, b, 0.8) if i % 2 == 0 else None
    B.add(pluck([["A4", "C5", "E5", "A5"][i % 4]], 0.15), b, 0.35, (i % 2) * 0.4 - 0.2)
B.add(riser(1.5), 22, 0.4)
B.add(crash(1.2), 0, 0.25)

# cut whooshes (peak on the cut) for the montage
for b in [3, 6, 8, 10, 12, 14, 16, 18, 20, 22]:
    w = whoosh(0.45, 400, 5000, peak=0.85)
    B.add(w, b - 0.45 * 0.85 * 2, 0.35, 0.0)
B.add(clap(True), 1.5, 0.5)  # hit on "30"
for b in [22.5, 23, 23.5, 24, 24.5]:
    B.add(hat(True) * 0.6, b, 0.25)

# ---- twist 25..30: music drops, scroll swipes + clock ticks
B.add(sub_drop(1.4), 25, 0.7)
for b in [25.2, 25.7, 26.2, 26.6, 27.0, 27.4]:
    B.add(filt(whoosh(0.22, 1500, 6000, peak=0.4), "highpass", 1200), b, 0.18, 0.4)
for b in [27, 28, 29]:  # tick, tock
    t = tvec(int(0.05 * SR))
    B.add(np.sin(2 * np.pi * (1800 if b % 2 else 1400) * t) * np.exp(-t / 0.008), b, 0.25)

# ---- "Exactly." at 30: one dry hit, then air
B.add(kick(), 30, 1.1); B.add(sub_drop(1.0), 30, 0.55)
B.add(reverb(np.stack([clap(True)] * 2), 0.5), 30, 0.35)

# ---- product 33..38: filtered groove builds, scan ping at 35
groove(33, 38, full=False, pad_cut=(600, 3000))
ping = np.zeros(int(0.9 * SR))
t = tvec(len(ping))
for f, a in [(1318.5, 1), (2637, 0.4)]:
    ping += a * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.25)
B.add(reverb(np.stack([ping, ping]), 0.4), 35, 0.35)
B.add(riser(1.0), 36, 0.35)

# ---- end card 38..44
groove(38, 44)
B.add(kick(), 38, 1.0); B.add(sub_drop(1.2), 38, 0.6)
B.add(crash(2.0), 38, 0.3)
B.add(crash(1.5), 41, 0.2)

x = B.x[:, : int(DUR * SR)]
x = x / np.abs(x).max() * 0.9
x = limit(x, -1.5)
os.makedirs(here, exist_ok=True)
raw = os.path.join(here, "raw.wav")
sf.write(raw, x.T, SR)
out = os.path.join(here, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", out], check=True)
print("I/peak", ebur128(out))
