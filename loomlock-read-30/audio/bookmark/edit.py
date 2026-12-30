# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""Page 12: the book that never moves. Lo-fi bed, the take placed in five pieces, a 2 s page-flip montage
before "page forty-one!", then the end card."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *  # noqa

e = Edit("bookmark", 40.0)
end1 = e.seg(0, 15, 0.35)
end2 = e.seg(16, 24, end1 + 0.45)
end3 = e.seg(25, 37, end2 + 0.55)
end4 = e.seg(38, 40, end3 + 0.45)
FLIP0, FLIP1 = end4 + 0.1, end4 + 2.2          # the pages fly
end5 = e.seg(41, 42, FLIP1)
END = end5 + 0.75                               # end card
e.seg(43, 52, END + 0.3)
e.total = e.end[52] + 1.3
e.marks.update(flip0=FLIP0, flip1=FLIP1, end=END)

e.lay_music("bookmark", 0, 0, e.total, fade_out=1.6, gain=0.85)
w = e.at
e.sfx(thump(90, 0.25), w[7], 0.5)                 # "twelve." (the bookmark)
e.sfx(thump(80, 0.25), w[12], 0.35)
for i, k in enumerate([18, 21, 23]):              # the days go by
    e.sfx(filt(whoosh(0.35, 800, 4000, peak=0.5), "highpass", 500), w[k] - 0.15, 0.10, pan=(-0.3 if i % 2 else 0.3))
e.sfx(click_lamp(), w[26] - 0.05, 0.5)            # "tonight," the lamp clicks on
e.sfx(scan_sound(), w[30], 0.45)                  # "key." contact
e.sfx(page_flip(0.45, 1.0, 1), w[38] - 0.05, 0.5)  # the book opens
t, i = FLIP0, 0
while t < FLIP1 - 0.1:                             # flips speed up, then land
    e.sfx(page_flip(0.24, 1.1, i + 2), t, 0.32, pan=0.15 * ((i % 3) - 1))
    t += max(0.075, 0.26 - i * 0.02); i += 1
e.sfx(chime(1568, 1.4), w[42], 0.28)
e.sfx(sub_drop(0.8, 70, 34), w[42], 0.35)
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.16)
e.master(voice_gain=1.6, duck=0.5, gain=2.2)
print("flips", i)
