# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""Page 12 (photo version): the book that never moves. Lo-fi bed under room tone, a clock that speeds up while
the nights and mornings flash by, the lamp, the key, a 2 s page-flip montage before "page forty-one!", the end card."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *  # noqa

e = Edit("bookmark", 40.0)
end1 = e.seg(0, 15, 0.3)
end2 = e.seg(16, 24, end1 + 0.4)
end3 = e.seg(25, 37, end2 + 0.6)
end4 = e.seg(38, 40, end3 + 0.5)
FLIP0, FLIP1 = end4 + 0.1, end4 + 2.2          # the pages fly
end5 = e.seg(41, 42, FLIP1)
END = end5 + 0.75                               # end card
e.seg(43, 52, END + 0.3)
e.total = e.end[52] + 1.3
LAPSE0, LAPSE1 = e.at[16] - 0.1, end2 + 0.25      # nights and mornings flash by
e.marks.update(flip0=FLIP0, flip1=FLIP1, end=END, lapse0=LAPSE0, lapse1=LAPSE1)

e.lay_music("bookmark", 0, 0, e.total, fade_out=1.6, gain=0.85)
w = e.at
rng = np.random.default_rng(7)                     # room tone: a quiet bedroom at night
tone = filt(rng.standard_normal(int(e.total * SR)) * 0.02, "lowpass", 900)
e.sfx(tone, 0.0, 0.5)
t, k = 0.6, 0                                      # a clock on the wall: steady, then racing through the lapse
while t < w[25] - 0.1:
    e.sfx(tick(1800 if k % 2 else 2200), t, 0.05 if t < LAPSE0 else 0.09)
    t += 1.0 if t < LAPSE0 else max(0.09, 0.5 - 0.035 * (k - 6)); k += 1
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
e.master(voice_gain=1.6, duck=0.5, gain=float(os.environ.get("GAIN", "1.2")))
print("flips", i)
