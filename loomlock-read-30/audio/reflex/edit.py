# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""The reflex: reading keeps getting cut off by the thumb going to the feed (no notification: nothing buzzed).
Each check is longer; the music dips under a scroll rattle. A key scan, the feed pauses, the sentence reads whole."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *  # noqa

e = Edit("reflex", 50.0)
t = e.seg(0, 3, 0.3)                    # You open a book.
t = e.seg(4, 9, t + 0.4)                # The tide pulled back slowly, and—
F1 = t + 0.02
t = e.seg(10, 11, F1 + 0.08)            # just checking.
F1e = t + 0.75
t = e.seg(12, 15, F1e + 0.1)            # Wait, where was I?
t = e.seg(16, 19, t + 0.35)             # The tide pulled back—
F2 = t + 0.02
t = e.seg(20, 21, F2 + 0.08)            # one sec.
F2e = t + 1.05
t = e.seg(22, 23, F2e + 0.15)           # The tide—
F3 = t + 0.02
t = e.seg(24, 25, F3 + 0.08)            # real quick.
F3e = t + 1.45                          # the feed runs on, then freezes
t = e.seg(26, 27, F3e - 0.6)            # Nothing buzzed.
t = e.seg(28, 29, t + 0.3)              # No notification.
t = e.seg(30, 32, t + 0.35)             # Just the reflex.
t = e.seg(33, 33, t + 0.4)              # So:
t = e.seg(34, 36, t + 0.2)             # So: scan a key.
t = e.seg(37, 39, t + 0.25)             # The feed pauses...
t = e.seg(40, 44, t + 0.2)              # and the reflex lets go.
READ = t + 0.45
t = e.seg(45, 62, READ)                 # the whole sentence
t = e.seg(63, 64, t + 0.5)              # Thirty minutes.
t = e.seg(65, 69, t + 0.25)             # Just you and the page.
END = t + 0.4
e.seg(70, 79, END + 0.35)
e.total = e.end[79] + 1.3
e.marks.update(f1=F1, f1e=F1e, f2=F2, f2e=F2e, f3=F3, f3e=F3e, read=READ, end=END)

e.lay_music("reflex", 0.0, 0.0, e.total, fade_in=0.4, fade_out=1.8, gain=0.9)
# the music shrinks while the thumb is in the feed
g = np.ones(e.music.shape[1])
for a, b in [(F1, F1e), (F2, F2e), (F3, e.at[30])]:
    i, j, r = int(a * SR), int(b * SR), int(0.12 * SR)
    g[i:j] = 0.3
    g[i - r:i] = np.linspace(1, 0.3, r); g[j:j + r] = np.linspace(0.3, 1, r)
e.music *= g
w = e.at
e.sfx(page_flip(0.4, 0.9, 5), 0.05, 0.35)                     # the book opens
for k, (a, b) in enumerate([(F1, F1e), (F2, F2e), (F3, e.at[29])]):
    e.sfx(filt(whoosh(0.28, 600, 5000, peak=0.6), "highpass", 500), a - 0.08, 0.22)  # thumb flick
    e.sfx(scroll_buzz(b - a, k + 3), a + 0.1, 0.16 + 0.05 * k)
    if k < 2:
        e.sfx(filt(whoosh(0.25, 4000, 700, peak=0.5), "highpass", 400), b - 0.1, 0.16)  # back to the page
e.sfx(thump(70, 0.3), w[26], 0.35)                            # "Nothing buzzed." the feed freezes
e.sfx(scan_sound(), w[36], 0.45)                              # "key."
e.sfx(sub_drop(0.9, 60, 30), w[38], 0.3)                      # "feed pauses"
e.sfx(filt(whoosh(0.8, 3000, 300, peak=0.5), "lowpass", 4000), w[43], 0.2)  # "lets go": the cards fall
e.sfx(page_flip(0.32, 1.0, 9), e.at[63] + 0.1, 0.4)
e.sfx(page_flip(0.32, 1.0, 10), e.at[65], 0.4)
e.sfx(page_flip(0.32, 1.0, 11), e.at[68], 0.35)
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.16)
e.master(voice_gain=1.6, duck=0.45, gain=float(os.environ.get("GAIN", "0.8")))
