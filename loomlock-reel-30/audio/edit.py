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
TOTAL = V(46) + 1.4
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


# hook + montage + burst: track beats 18..40 (hook on the last bar of section A,
# the montage starts exactly where the track lifts into section B, the burst rides its fill)
place(M0 + 2 * PER, BRK, 0, fade_in=0.002, fade_out=0.004)
# twist: the first bar of the track's break (no kick), then its last bar, the build into the drop
place(BRK, BRK + 4 * PER, 22, fade_in=0.002, fade_out=0.04)
place(D0 - 4 * PER, D0, 26, fade_in=0.04, fade_out=0.004)
# the drop under "Exactly.", the product and the end card, then it rings out
place(D0, D0 + 16 * PER + 1.4, 30, fade_in=0.002, fade_out=1.1)

# ---- SFX (few: the music is the rhythm)
B = Bus(TOTAL + 0.3, 60 / PER)
for v in [22.7, 23.6, 24.3, 25.4]:                       # thumb swipes on the scroll, human timing
    B.add(filt(whoosh(0.2, 1500, 6000, peak=0.4), "highpass", 1200), v, 0.14, 0.3)
B.add(sub_drop(1.0), 30, 0.55)                            # "Exactly."
B.add(reverb(np.stack([clap(True)] * 2), 0.5), 30, 0.25)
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
