# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""The reflex v3: Chris's whole take, uncut. A phone comes up over the book three times (thumb flick + scroll
rattle), freezes on "Nothing buzzed.", meets the key, goes quiet, and leaves; the sentence reads whole; pages turn."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core import *  # noqa

e = Edit("v3/reflex", 40.0, swap=False)
n = len(e.words)
e.seg(0, n - 1, 0.3)
w, we = e.at, e.end
END = w[70] - 0.25
e.total = max(we[n - 1] + 1.0, END + 3.4)
P = [(we[9] + 0.06, w[12] - 0.1), (we[19] + 0.06, w[22] - 0.1), (we[23] + 0.06, w[26])]   # phone up (scrolling)
e.marks.update(end=END, p1a=P[0][0], p1b=P[0][1], p2a=P[1][0], p2b=P[1][1], p3a=P[2][0])
e.lay_library("reflex")

rng = np.random.default_rng(3)
e.sfx(filt(rng.standard_normal(int(e.total * SR)) * 0.018, "lowpass", 800), 0.0, 0.5)   # a quiet room
e.sfx(page_flip(0.4, 0.9, 5), 0.05, 0.3)                                                # the book opens
for k, (a, b) in enumerate(P):
    e.sfx(filt(whoosh(0.28, 600, 5000, peak=0.6), "highpass", 500), a - 0.06, 0.2)       # the phone comes up
    e.sfx(scroll_buzz(b - a, k + 3), a + 0.1, 0.12 + 0.04 * k)
    if k < 2:
        e.sfx(filt(whoosh(0.25, 4000, 700, peak=0.5), "highpass", 400), b - 0.05, 0.14)  # back down
e.sfx(thump(70, 0.3), w[26], 0.35)               # "Nothing buzzed." the feed freezes
e.sfx(scan_sound(), w[35], 0.45)                 # "key."
e.sfx(sub_drop(0.9, 60, 30), w[37], 0.25)        # "goes quiet"
e.sfx(filt(whoosh(0.8, 3000, 300, peak=0.5), "lowpass", 4000), w[42], 0.18)   # the phone slides away
for k in (63, 65, 68):
    e.sfx(page_flip(0.32, 1.0, k), w[k], 0.35)
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.12)
e.master(voice_gain=1.6, duck=0.45, gain=float(os.environ.get("GAIN", "1.2")))
