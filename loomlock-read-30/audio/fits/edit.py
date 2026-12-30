# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""What fits in 30 minutes of reading? A quick list, a new picture on every item, on a bouncy bed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *  # noqa

e = Edit("fits", 40.0)
t = e.seg(0, 6, 0.3)          # What fits in thirty minutes of reading?
t = e.seg(7, 8, t + 0.35)     # A chapter.
t = e.seg(9, 11, t + 0.3)     # A short story.
t = e.seg(12, 15, t + 0.3)    # A handful of poems.
t = e.seg(16, 24, t + 0.4)    # The first pages of the book you never started.
t = e.seg(25, 32, t + 0.45)   # The last pages of the one you did.
t = e.seg(33, 36, t + 0.45)   # Thirty minutes. Every day.
END = t + 0.45
e.seg(37, 46, END + 0.3)
e.total = e.end[46] + 1.3
e.marks.update(end=END)
e.lay_music("fits", 0.0, 0.0, e.total, fade_out=1.4, gain=0.9)
w = e.at
for k in [7, 9, 12, 16, 25, 33]:                  # a cut on every item
    e.sfx(filt(whoosh(0.3, 700, 5000, peak=0.6), "highpass", 500), w[k] - 0.2, 0.14)
e.sfx(page_flip(0.35, 1.0, 31), w[8], 0.35)      # chapter
e.sfx(thump(120, 0.15), w[11], 0.3)              # the little book lands
for i in range(3):                               # a hand of poems, fanned
    e.sfx(page_flip(0.16, 1.3, 40 + i), w[13] + i * 0.09, 0.25)
e.sfx(page_flip(0.5, 0.8, 50), w[23], 0.45)      # "never started": the cover cracks open
e.sfx(chime(1318.5, 1.2), w[32], 0.2)            # "did." the end
for i in range(7):                               # a week, day by day
    e.sfx(tick(2000 + 150 * i), w[35] + i * 0.12, 0.12)
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.16)
e.master(voice_gain=1.6, duck=0.55, gain=float(os.environ.get("GAIN", "0.72")))
