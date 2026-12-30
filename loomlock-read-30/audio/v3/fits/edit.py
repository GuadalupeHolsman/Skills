# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""What fits v3: Chris's whole take, uncut. Each item lands on the nightstand (a soft thud and paper), the clock
ticks forward, and lands on 30:00 with a chime on "did"."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core import *  # noqa

e = Edit("v3/fits", 30.0, swap=False)
n = len(e.words)
e.seg(0, n - 1, 0.3)
w = e.at
END = w[33] - 0.25
e.total = END + 3.4
e.marks.update(end=END)
e.lay_library("fits")
rng = np.random.default_rng(5)
e.sfx(filt(rng.standard_normal(int(e.total * SR)) * 0.018, "lowpass", 800), 0.0, 0.5)
for k, s in [(8, 31), (11, 32), (14, 33), (23, 34), (32, 35)]:     # each item lands
    e.sfx(filt(whoosh(0.25, 900, 5000, peak=0.6), "highpass", 500), w[k] - 0.25, 0.12)
    e.sfx(thump(110, 0.16), w[k] - 0.02, 0.28)
    e.sfx(page_flip(0.22, 1.1, s), w[k], 0.22)
    for i in range(4):                                             # the clock runs forward
        e.sfx(tick(2100 + 120 * i), w[k] + 0.08 + i * 0.07, 0.07)
e.sfx(page_flip(0.5, 0.8, 50), w[23] + 0.1, 0.35)                 # the cover cracks open
e.sfx(chime(1318.5, 1.4), w[32], 0.24)                            # 30:00
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.12)
e.master(voice_gain=1.6, duck=0.5, gain=float(os.environ.get("GAIN", "1.2")))
