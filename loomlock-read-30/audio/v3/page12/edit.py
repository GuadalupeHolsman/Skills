# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""Page 12 v3: Chris's whole take, uncut. Room tone, a clock that races while the days pass, the scan, page flips,
a soft chime on 41. Music: the team's library track if present (audio/music/lib_page12.*)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core import *  # noqa

e = Edit("v3/page12", 40.0, swap=False)
n = len(e.words)
e.seg(0, n - 1, 0.3)                         # the take, whole
w = e.at
END = w[26] - 0.25                           # end card just before "Do your thirty"
e.total = e.end[n - 1] + 1.4
e.marks.update(end=END)
e.lay_library("page12")

rng = np.random.default_rng(7)               # a quiet bedroom
e.sfx(filt(rng.standard_normal(int(e.total * SR)) * 0.02, "lowpass", 900), 0.0, 0.5)
t, k = 0.5, 0                                # the wall clock: steady, then racing while the days pass
while t < w[15] - 0.1:
    e.sfx(tick(1800 if k % 2 else 2200), t, 0.05 if t < w[7] else 0.085)
    t += 1.0 if t < w[7] else max(0.08, 0.42 - 0.03 * k); k += 1
e.sfx(thump(90, 0.25), w[5], 0.4)            # "forty-seven"
e.sfx(thump(80, 0.25), w[14], 0.4)           # "still twelve"
e.sfx(scan_sound(), w[20], 0.45)             # "key."
t, i = w[21], 0
while t < w[24] - 0.1:                        # pages turning while the 30 minutes run
    e.sfx(page_flip(0.26, 1.0, i + 2), t, 0.22, pan=0.15 * ((i % 3) - 1)); t += 0.32; i += 1
e.sfx(chime(1568, 1.4), w[25], 0.22)         # "forty-one"
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.12)
e.master(voice_gain=1.6, duck=0.5, gain=float(os.environ.get("GAIN", "1.2")))
