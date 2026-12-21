# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""Cuts audio/afro.mp3 (126 BPM, measured grid) into the reel's soundtrack, bar-aligned, + a few SFX.
Video beat V maps to track beat A; beat k of the track sits at PHASE + k*PER."""
import os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf

PER = 0.4764
M0 = 7.761     # kick on track beat 16 (montage section, bar start)
BRK = M0 + 24 * PER   # the track's break starts here (bar start)
D0 = 27.424    # the drop: first downbeat after the break
here = os.path.dirname(os.path.abspath(__file__))
y, _ = librosa.load(os.path.join(here, "afro.mp3"), sr=SR, mono=False)
if y.ndim == 1:
    y = np.stack([y, y])
V = lambda v: v * PER                  # reel time of reel beat v
TOTAL = V(44) + 1.4
out = np.zeros((2, int((TOTAL + 0.3) * SR)))


def place(t0, t1, v0, fade_in=0.004, fade_out=0.006, env=None):
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    s = y[:, int(t0 * SR) - fi: int(t1 * SR)].copy()
    n = s.shape[1]
    s[:, :fi] *= np.linspace(0, 1, fi)
    s[:, n - fo:] *= np.linspace(1, 0, fo)
    if env is not None:
        s *= env(n)
    st = int(V(v0) * SR) - fi
    if st < 0:
        s, st = s[:, -st:], 0
    n = min(s.shape[1], out.shape[1] - st)
    out[:, st:st + n] += s[:, :n]


# montage: 24 beats of full groove under reel beats 0..24
place(M0, BRK, 0, fade_in=0.002)
# twist: the track's own break, filtered down to nothing by reel beat 29.5
def break_env(n):
    t = np.arange(n) / SR
    return np.clip(1 - (t - 2.2) / (V(29.5) - V(24) - 2.2), 0, 1) ** 1.5
seg0 = int(V(24) * SR)
place(BRK, BRK + 6 * PER, 24, env=break_env)
seg = out[:, seg0: int(V(30) * SR)]
fc = np.geomspace(9000, 500, seg.shape[1])
out[:, seg0: int(V(30) * SR)] = np.stack([sweep_filter(seg[c], fc, "lowpass", 0.8) for c in range(2)])
# drop: product + end card, 12 beats, then the downbeat hit rings out
place(D0, D0 + 12 * PER, 32)
place(D0 + 12 * PER, D0 + 12 * PER + 1.4, 44, fade_out=1.0)

# ---- SFX (sparse: the music is the rhythm)
B = Bus(TOTAL + 0.3, 60 / PER)
for v in [24.6, 25.3, 26.0, 26.5]:                       # thumb swipes on the scroll
    B.add(filt(whoosh(0.2, 1500, 6000, peak=0.4), "highpass", 1200), v, 0.16, 0.3)
for i in range(8):                                        # clock spins 00:00 -> 30:00
    B.add(np.sin(2 * np.pi * 2200 * tvec(int(0.03 * SR))) * np.exp(-tvec(int(0.03 * SR)) / 0.006), 26 + i * 0.125, 0.12)
for v in [28, 29]:                                        # tick ... tock
    t = tvec(int(0.05 * SR))
    B.add(np.sin(2 * np.pi * (1800 if v == 28 else 1400) * t) * np.exp(-t / 0.008), v, 0.3)
B.add(kick(), 30, 1.0); B.add(sub_drop(1.0), 30, 0.5)    # "Exactly."
B.add(reverb(np.stack([clap(True)] * 2), 0.5), 30, 0.3)
ping = sum(a * np.sin(2 * np.pi * f * tvec(int(0.8 * SR))) * np.exp(-tvec(int(0.8 * SR)) / 0.22) for f, a in [(1318.5, 1), (2637, 0.4)])
B.add(reverb(np.stack([ping, ping]), 0.35), 34, 0.22)    # the key scans

mix = out + B.x[:, : out.shape[1]]
mix = mix / np.abs(mix).max() * 0.9
mix = limit(mix, -1.5)
raw = os.path.join(here, "raw.wav")
sf.write(raw, mix.T, SR)
dst = os.path.join(here, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", dst], check=True)
print("total", round(TOTAL, 3), "s  frames", round(TOTAL * 30), " I/peak", ebur128(dst))
