# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""The dare: audio/afro.mp3 (126 BPM, one beat = 0.4764 s) cut to 28 beats + a ring-out.
b0-12: the track's lift (same cut as the reel's open) under the dare and the list;
b12-16: the 4-beat build; b16: the drop on "Prove it."; then it rides out under the end card."""
import os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf

PER = 0.4764
M0 = 7.761
D0 = 27.424
here = os.path.dirname(os.path.abspath(__file__))
y, _ = librosa.load(os.path.join(here, "afro.mp3"), sr=SR, mono=False)
if y.ndim == 1:
    y = np.stack([y, y])
V = lambda v: v * PER
TOTAL = V(28) + 1.4
out = np.zeros((2, int((TOTAL + 0.3) * SR)))


def place(t0, t1, v0, fade_in=0.004, fade_out=0.006):
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    s = y[:, int(t0 * SR) - fi: int(t1 * SR)].copy()
    n = s.shape[1]
    s[:, :fi] *= np.linspace(0, 1, fi)
    s[:, n - fo:] *= np.linspace(1, 0, fo)
    st = int(V(v0) * SR) - fi
    if st < 0:
        s, st = s[:, -st:], 0
    n = min(s.shape[1], out.shape[1] - st)
    out[:, st:st + n] += s[:, :n]


place(M0 + 2 * PER, M0 + 14 * PER, 0, fade_in=0.002, fade_out=0.004)
place(D0 - 4 * PER, D0, 12, fade_in=0.004, fade_out=0.004)
place(D0, D0 + 12 * PER + 1.4, 16, fade_in=0.002, fade_out=1.1)

# ---- SFX: only four moments (the dare, the drop, the clock, 30:00)
B = Bus(TOTAL + 0.3, 60 / PER)
B.add(sub_drop(0.8), 0, 0.45)                                   # "I bet"
B.add(sub_drop(1.0), 16, 0.55)                                  # "Prove it."
B.add(reverb(np.stack([clap(True)] * 2), 0.5), 16, 0.25)
tick = np.sin(2 * np.pi * 2600 * tvec(int(0.02 * SR))) * np.exp(-tvec(int(0.02 * SR)) / 0.004)
for k in range(8):                                              # the clock runs (half beats, b17-21)
    B.add(tick, 17 + k * 0.5, 0.12 + 0.02 * k)
B.add(filt(whoosh(0.5, 600, 6000, peak=0.5), "highpass", 500), 20.5, 0.14)
bell = sum(a * np.sin(2 * np.pi * f * tvec(int(2.2 * SR))) * np.exp(-tvec(int(2.2 * SR)) / 0.6)
           for f, a in [(880, 1), (1760, 0.5), (2637, 0.25)])
B.add(reverb(np.stack([bell, bell]), 0.4), 21, 0.3)             # 30:00

mix = out + B.x[:, : out.shape[1]]
mix = mix / np.abs(mix).max() * 0.9
mix = limit(mix, -1.5)
raw = os.path.join(here, "raw.wav")
sf.write(raw, mix.T, SR)
dst = os.path.join(here, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", dst], check=True)
print("total", round(TOTAL, 3), "s  frames", round(TOTAL * 30), " I/peak", ebur128(dst))
