"""Shared mix for the reading series: places a narration take in segments, lays the music, the SFX, masters, and
exports the frame of every placed word to src/timing/<video>.json so the picture follows the voice."""
import os, sys, json
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
LEAD = 0.05   # a cut starts this long before its first word
FPS = 30
fr = lambda t: int(round(t * FPS))


def load(path, mono=True):
    y, _ = librosa.load(path, sr=SR, mono=mono)
    if not mono and y.ndim == 1:
        y = np.stack([y, y])
    return y


SLOGAN_FROM = "bookmark"


class Edit:
    def __init__(self, video, total, swap=True):
        self.video, self.total = video, total
        self.n = int((total + 0.2) * SR)
        self.words = json.load(open(os.path.join(HERE, video, "words.json")))
        self.take = load(os.path.join(HERE, video, "take.wav"))
        if swap and video != SLOGAN_FROM:
            self._swap_slogan()
        self._true_ends()
        self.voice = np.zeros(self.n)
        self.at = [None] * len(self.words)      # placed start time of each word
        self.end = [None] * len(self.words)
        self.music = np.zeros((2, self.n))
        self.B = Bus(total + 0.2, 120)
        self.marks = {}

    def _true_ends(self):
        """A word's end time from the aligner includes the silence after it; move it to where the sound stops
        (last 10 ms frame within 32 dB of the take's loud level), so gaps in the edit are real pauses."""
        hop = int(0.01 * SR)
        x = self.take[: len(self.take) // hop * hop].reshape(-1, hop)
        db = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-9)
        floor = np.percentile(db, 95) - 32
        for wd in self.words:
            a, b = int(wd["s"] / 0.01), min(len(db), int(wd["e"] / 0.01) + 1)
            loud = np.nonzero(db[a:b] > floor)[0]
            if len(loud):
                wd["e"] = round(max(wd["s"] + 0.08, (a + loud[-1] + 1) * 0.01), 3)

    def _swap_slogan(self):
        """Every video closes on the same ten words ("Do your thirty. Scan a key. Live now, post later.").
        Use the reading from SLOGAN_FROM's take in all of them, so the brand line sounds the same everywhere."""
        src_w = json.load(open(os.path.join(HERE, SLOGAN_FROM, "words.json")))
        src = load(os.path.join(HERE, SLOGAN_FROM, "take.wav"))
        a, k = len(self.words) - 10, len(src_w) - 10
        cut = int(max(0.0, self.words[a]["s"] - LEAD) * SR)
        s0 = max(0.0, src_w[k]["s"] - LEAD)
        piece = src[int(s0 * SR):]
        self.take = np.concatenate([self.take[:cut], piece])
        off = cut / SR - s0
        self.words = self.words[:a] + [{"w": w["w"], "s": round(w["s"] + off, 3), "e": round(w["e"] + off, 3)} for w in src_w[k:]]

    def seg(self, a, b, at, tail=0.25):
        """Place words a..b (inclusive) so word a starts at `at` seconds."""
        w = self.words
        t0 = max(0.0, w[a]["s"] - LEAD)
        nxt = w[b + 1]["s"] - LEAD if b + 1 < len(w) else len(self.take) / SR
        t1 = min(nxt, w[b]["e"] + tail)
        x = self.take[int(t0 * SR): int(t1 * SR)].copy()
        fi, fo = int(0.006 * SR), int(0.04 * SR)
        x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
        i = int((at - (w[a]["s"] - t0)) * SR)
        self.voice[i: i + len(x)] += x[: self.n - i]
        for k in range(a, b + 1):
            self.at[k] = at + (w[k]["s"] - w[a]["s"])
            self.end[k] = at + (w[k]["e"] - w[a]["s"])
        return at + (w[b]["e"] - w[a]["s"])     # when the segment's last word ends

    def segs(self, plan):
        """plan: list of (a, b, gap): each segment starts `gap` s after the previous one ended (first: absolute)."""
        t = None
        for a, b, g in plan:
            t = self.seg(a, b, g if t is None else t + g)
        return t

    def lay_music(self, name, at=0.0, start=0.0, length=None, fade_in=0.0, fade_out=1.0, gain=1.0):
        y = load(os.path.join(HERE, "music", f"{name}.mp3"), mono=False)
        seg = y[:, int(start * SR):]
        if length:
            seg = seg[:, : int(length * SR)]
        seg = seg.copy() * gain
        if fade_in:
            k = int(fade_in * SR); seg[:, :k] *= np.linspace(0, 1, k) ** 2
        if fade_out:
            k = min(int(fade_out * SR), seg.shape[1]); seg[:, -k:] *= np.linspace(1, 0, k) ** 2
        i = int(at * SR)
        m = min(seg.shape[1], self.n - i)
        self.music[:, i: i + m] += seg[:, :m]

    def lay_library(self, name, at=0.0, fade_out=1.5, gain=0.8):
        """The team's licensed library track, if they dropped one in audio/music/lib_<name>.(wav|mp3). Else no music."""
        for ext in ("wav", "mp3"):
            pth = os.path.join(HERE, "music", f"lib_{name}.{ext}")
            if os.path.exists(pth):
                y = load(pth, mono=False)[:, : int((self.total - at) * SR)].copy() * gain
                k = int(fade_out * SR); y[:, -k:] *= np.linspace(1, 0, k) ** 2
                i = int(at * SR); m = min(y.shape[1], self.n - i)
                self.music[:, i: i + m] += y[:, :m]
                print("music:", pth); return True
        print("music: none (no library track yet)"); return False

    def sfx(self, sig, at, gain=1.0, pan=0.0):
        self.B.add(sig, 0, at=at, gain=gain, pan=pan)

    def master(self, voice_gain=1.6, duck=0.55, gain=4.0):
        n = int(self.total * SR)                 # the arrays were made long; cut to the real length
        self.voice, self.music = self.voice[:n], self.music[:, :n]
        self.n = n
        v = self.voice
        ve = env_follow(v, 0.003, 0.12)
        thr = 10 ** (-24 / 20)
        v = v * (np.maximum(ve, thr) / thr) ** (1 / 3 - 1)   # 3:1 above -24 dBFS
        v = v / (np.abs(v).max() + 1e-9) * 0.5
        env = env_follow(v, 0.01, 0.3)
        self.music *= 1 - duck * np.clip(env / (np.abs(v).max() * 0.25), 0, 1)
        mix = self.music + np.stack([v, v]) * voice_gain + self.B.x[:, : self.n]
        mix = mix / np.abs(mix).max() * 0.9
        mix = limit(mix, -1.5)
        mix = limit(mix * 10 ** (gain / 20), -1.2)
        dst = os.path.join(HERE, "..", "public", self.video, "mix.wav")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        sf.write(dst, mix.T, SR, subtype="PCM_24")
        tim = {"total": fr(self.total), "w": [None if a is None else fr(a) for a in self.at],
               "we": [None if a is None else fr(a) for a in self.end], **{k: fr(v) for k, v in self.marks.items()}}
        tpath = os.path.join(HERE, "..", "src", "timing", f"{self.video}.json")
        os.makedirs(os.path.dirname(tpath), exist_ok=True)
        json.dump(tim, open(tpath, "w"))
        print(self.video, "total", round(self.total, 2), "s  I/peak", ebur128(dst))
        return dst


# ---------------------------------------------------------------- sounds of paper and keys
def page_flip(length=0.32, bright=1.0, seed_=1):
    """Paper turning: band-passed noise with a flutter and a soft slap at the end."""
    rng = np.random.default_rng(seed_)
    n = int(length * SR); t = tvec(n)
    x = rng.standard_normal(n)
    x = filt(filt(x, "highpass", 900), "lowpass", 5200 * bright)
    flutter = 0.6 + 0.4 * np.sin(2 * np.pi * (18 + 10 * t / length) * t)
    env = np.minimum(1, t / 0.03) * np.exp(-((t - length * 0.45) / (length * 0.32)) ** 2)
    slap = np.exp(-np.maximum(t - length * 0.8, 0) / 0.012) * (t > length * 0.8)
    return x * (env * flutter + 0.8 * slap)


def chime(f=1320, length=1.2):
    n = int(length * SR); t = tvec(n)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (0.5 / m)) for m, a in [(1, 1), (2, 0.35), (3.01, 0.15)])


def scan_sound():
    """The key scan: a soft two-note chime with a little shimmer."""
    a, b = chime(1046.5, 1.0), chime(1568, 1.2)
    out = np.zeros(int(1.4 * SR)); out[: len(a)] += a; i = int(0.09 * SR); out[i: i + len(b)] += 0.8 * b
    return reverb(np.stack([out, out]), 0.35)[0]


def thump(f=110, length=0.18):
    n = int(length * SR); t = tvec(n)
    return np.sin(2 * np.pi * f * t * (1 - 0.4 * t / length)) * np.exp(-t / 0.04)


def tick(f=2600):
    n = int(0.025 * SR)
    return np.sin(2 * np.pi * f * tvec(n)) * np.exp(-tvec(n) / 0.005)


def click_lamp():
    n = int(0.06 * SR); t = tvec(n)
    rng = np.random.default_rng(7)
    return filt(rng.standard_normal(n), "bandpass", (2400, 4200)) * np.exp(-t / 0.006) + 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.02)


def scroll_buzz(length=1.2, seed_=3):
    """A thumb flicking a feed: a fast run of soft clicks over a whoosh."""
    out = np.zeros(int(length * SR))
    rng = np.random.default_rng(seed_)
    t = 0.0
    while t < length - 0.03:
        c = tick(rng.uniform(1800, 3200)) * rng.uniform(0.3, 0.7)
        i = int(t * SR); out[i: i + len(c)] += c[: len(out) - i]
        t += rng.uniform(0.045, 0.09)
    return out + 0.5 * filt(whoosh(length, 400, 3000, peak=0.4), "highpass", 300)
