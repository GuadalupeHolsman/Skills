# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""One chapter in 30 minutes: the dare over the build, "Go." on the drop, a 16-beat montage of the 30 minutes
(a page a beat, the clock racing), "Done! Six minutes to spare." on a hit, then the end card."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *  # noqa

BEAT = 0.4839                 # measured: the log-drum pattern repeats every 2 beats (0.968 s)
TRACK_DROP = 7.787            # the track's drop
N = 16                        # beats of montage

e = Edit("chapter", 45.0)
# the dare plays exactly as it was performed, through "Ready?" (no edit pauses on top of the take's own)
w = e.words
START = 0.15
ready = START + (w[22]["s"] - w[0]["s"])
go_natural = START + (w[23]["s"] - w[0]["s"])
# the intro is lengthened by whole 2-beat groups of the track's own opening (its pattern repeats every 0.968 s),
# so the music plays from the first second and the drop lands on "Go." where the take says it
GROUP = 2 * BEAT
n = max(0, int(np.ceil((go_natural - 0.08 - TRACK_DROP) / GROUP)))
DROP = TRACK_DROP + n * GROUP
MUSIC_AT = DROP - TRACK_DROP
B = lambda k: DROP + k * BEAT
e.seg(0, 22, START)                     # I bet you can't ... Ready?
e.seg(23, 23, DROP)                     # Go.
DONE = B(N)
t = e.seg(24, 24, DONE)                 # Done!
t = e.seg(25, 28, t + 0.25)             # Six minutes to spare.
t = e.seg(29, 30, t + 0.4)              # Your turn.
END = t + 0.2
e.seg(31, 40, END + 0.3)
e.total = e.end[40] + 1.0
e.marks.update(drop=DROP, done=DONE, end=END, **{f"b{k}": B(k) for k in range(N + 1)})

if MUSIC_AT > 0:
    e.lay_music("chapter", 0.0, 0.0, MUSIC_AT + 0.02, fade_in=0.2, fade_out=0.02, gain=0.95)
e.lay_music("chapter", MUSIC_AT, 0.0, e.total - MUSIC_AT, fade_in=0.0 if MUSIC_AT > 0 else 0.2, fade_out=0.8, gain=0.95)
w = e.at
e.sfx(thump(80, 0.3), w[3], 0.4)                         # "can't"
e.sfx(scan_sound(), w[17], 0.4)                          # "key,"
e.sfx(sub_drop(1.1), DROP, 0.5)
e.sfx(clap(), DROP, 0.35)
for k in range(N):                                       # a page a beat
    e.sfx(page_flip(0.22, 1.2, 20 + k), B(k) + 0.02, 0.22, pan=0.25 * (1 if k % 2 else -1))
    e.sfx(tick(2400 if k % 2 else 3000), B(k) + BEAT / 2, 0.08)
bell = sum(a * np.sin(2 * np.pi * f * tvec(int(2.0 * SR))) * np.exp(-tvec(int(2.0 * SR)) / 0.5) for f, a in [(988, 1), (1976, 0.45), (2964, 0.2)])
e.sfx(reverb(np.stack([bell, bell]), 0.35)[0], DONE, 0.3)
e.sfx(sub_drop(0.9, 70, 32), DONE, 0.4)
e.sfx(filt(whoosh(0.5, 500, 6000, peak=0.5), "highpass", 400), END - 0.3, 0.16)
e.master(voice_gain=1.7, duck=0.6, gain=float(os.environ.get("GAIN", "2.3")))
