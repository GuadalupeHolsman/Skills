# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa", "soundfile"]
# ///
"""Soundtrack for the stick-figure story: the narration (ElevenLabs, audio/vo.mp3 + words.json)
gets breathing room between sentences, then a small lofi score follows the story:
playful -> thin and wobbly while Sam scrolls -> stops dead when Sam looks up -> comes back brighter.
Writes audio/mix.wav (-14 LUFS) and ../public/words.json (word times in the final mix)."""
import json, os, sys, subprocess
sys.path.insert(0, os.environ["MOTION_REEL_SKILL"] + "/scripts")
from dsp import *  # noqa  (SR = 48000)
import librosa, soundfile as sf

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
words = json.load(open(os.path.join(here, "words.json")))
vo, _ = librosa.load(os.path.join(here, "vo.mp3"), sr=SR, mono=True)

LEAD = 0.2
# pauses added after these words (index -> seconds): the story needs air
GAPS = {8: 0.15, 24: 0.25, 29: 0.1, 32: 0.1, 39: 0.15, 42: 0.5, 45: 0.15, 51: 0.25, 55: 0.4, 60: 0.45, 68: 0.25,
        72: 0.1, 74: 0.05, 76: 0.15, 79: 0.4, 82: 0.25, 85: 0.35}
cuts, shift, out_w = [], LEAD, []
pieces, prev = [np.zeros(int(LEAD * SR))], 0
for i, w in enumerate(words):
    out_w.append({"w": w["w"], "s": round(w["s"] + shift, 3), "e": round(w["e"] + shift, 3)})
    if i in GAPS and i + 1 < len(words):
        c = int((w["e"] + words[i + 1]["s"]) / 2 * SR)
        pieces += [vo[prev:c], np.zeros(int(GAPS[i] * SR))]
        prev, shift = c, shift + GAPS[i]
pieces.append(vo[prev:])
voice = np.concatenate(pieces)
END = out_w[-1]["e"] + 2.6
TOTAL = END
voice = np.pad(voice, (0, int(TOTAL * SR) - len(voice)))[: int(TOTAL * SR)]
json.dump({"total": round(TOTAL, 3), "words": out_w}, open(os.path.join(root, "public", "words.json"), "w"), indent=0)
t = lambda i: out_w[i]["s"]  # noqa: E731

BPM = 92
SEC = 60 / BPM
music = Bus(TOTAL + 1, BPM)
drums = Bus(TOTAL + 1, BPM)
sfx = Bus(TOTAL + 1, BPM)
CH = [["C4", "E4", "G4", "B4"], ["A3", "C4", "E4", "G4"], ["F3", "A3", "C4", "E4"], ["G3", "B3", "D4", "F4"]]
ROOT = ["C2", "A1", "F1", "G1"]
ARP = [["E5", "G5", "B5", "G5"], ["C5", "E5", "G5", "E5"], ["A4", "C5", "E5", "C5"], ["B4", "D5", "F5", "D5"]]


def groove(t0, t1, bright=1.0, drums_on=True):
    """Lofi bars from t0 to t1 (seconds), chord per bar, soft kick/snare, pluck arpeggio."""
    b0 = t0 / SEC
    nb = int((t1 - t0) / SEC)
    for k in range(nb):
        b = b0 + k
        bar = int(k // 4) % 4
        if k % 4 == 0:
            music.add(keys(CH[bar], 4 * SEC + 0.6), b, 0.32 * bright)
            music.add(bass_note(ROOT[bar], 4 * SEC * 0.9, 500), b, 0.22)
        music.add(ks_pluck(hz(ARP[bar][k % 4]), 0.6, 0.35 * bright, 0.0), b + 0.5, 0.09 * bright, pan=0.3 * (1 if k % 2 else -1))
        if drums_on:
            if k % 2 == 0:
                drums.add(kick(True), b, 0.55)
            else:
                drums.add(filt(clap(True), "lowpass", 3000), b, 0.18, pan=0.05)
            drums.add(hat(), b + 0.5, 0.07, pan=0.2)


# Music bed: ElevenLabs music (audio/bed.mp3, whimsical pizzicato/marimba, ~96 BPM, 30 s), cut to the story:
# A = the plan (playful) / B = the scroll (same music, slowed and muffled) / silence / C = the next day (from the top)
bed_src, _ = librosa.load(os.path.join(here, "bed.mp3"), sr=SR, mono=False)
bed_src = bed_src / np.sqrt(np.mean(bed_src ** 2)) * 0.06  # about -24 dBFS RMS before the mix
def place(seg, at, fin=0.02, fout=0.05, gain=1.0):
    seg = seg.copy()
    n_in, n_out = int(fin * SR), int(fout * SR)
    if n_in: seg[:, :n_in] *= np.linspace(0, 1, n_in)
    if n_out: seg[:, -n_out:] *= np.linspace(1, 0, n_out)
    i0 = int(at * SR)
    i1 = min(drums.x.shape[1], i0 + seg.shape[1])
    drums.x[:, i0:i1] += seg[:, : i1 - i0] * gain
s0, s1 = t(25), t(43)
place(bed_src[:, : int(s0 * SR)], 0.0, fout=0.08)
slow = 0.84
src = bed_src[:, int(s0 * SR): int((s0 + (s1 - s0) * slow + 0.2) * SR)]
B = np.stack([np.interp(np.arange(0, src.shape[1], slow), np.arange(src.shape[1]), c) for c in src])
B = np.stack([filt(c, "lowpass", 1400) for c in B])
place(B, s0, fin=0.06, gain=1.1)
for i in (11, 14, 16, 20):  # a pop as each idea appears
    sfx.add(pluck(["C6"], 0.15, 2500), 0, 0.14, at=t(i))
for i in (27, 30, 33, 40):
    sfx.add(filt(whoosh(0.25, 1200, 6000, peak=0.4), "highpass", 1000), 0, 0.22, at=t(i))
n = 0
tt = t(27)
while tt < s1 - 0.1:  # ticking that speeds up
    sfx.add(np.sin(2 * np.pi * 2400 * tvec(int(0.02 * SR))) * np.exp(-tvec(int(0.02 * SR)) / 0.004), 0, 0.12, at=tt)
    tt += max(0.06, 0.32 - n * 0.015)
    n += 1
# tape stop into "Thirty minutes later" -> silence until the next day
mx = drums.x
a, b = int((s1 - 0.5) * SR), int(s1 * SR)
seg = mx[:, a:b].copy()
idx = np.cumsum(np.linspace(1, 0.05, b - a))
idx = np.clip(idx.astype(int), 0, b - a - 1)
mx[:, a:b] = seg[:, idx] * np.linspace(1, 0, b - a)
mx[:, b:int(t(61) * SR)] = 0
sfx.x[:, int(s1 * SR):int(t(52) * SR)] *= 0
for k, i in enumerate((52, 53, 54, 55)):  # "And nothing else happened": four low notes going down, one per cross
    sfx.add(keys([["E3"], ["D3"], ["C3"], ["B2"]][k], 0.9), 0, 0.26, at=t(i))
music.add(keys(["F3", "A3", "C4", "E4"], 2.5), 0, 0.22, at=t(58))  # "Yeah. Us too." a warm chord
# C: the next day -> brighter, full groove to the end
place(bed_src[:, : int((END - t(61)) * SR)], t(61), fin=0.01, fout=0.9, gain=1.1)
ping = sum(a * np.sin(2 * np.pi * f * tvec(int(0.8 * SR))) * np.exp(-tvec(int(0.8 * SR)) / 0.22) for f, a in [(1318.5, 1), (2637, 0.4)])
sfx.add(reverb(np.stack([ping, ping]), 0.35), 0, 0.22, at=t(66) + 0.1)  # the key scans
for i in (69, 70, 73, 75):
    sfx.add(pluck(["G5"], 0.15, 2500), 0, 0.16, at=t(i))
# "Badly." an out-of-tune strum; "But loudly." the same chord, big
def strum(notes, detune, gain, at):
    for j, nm in enumerate(notes):
        sfx.add(ks_pluck(hz(nm) * (1 + detune * ((-1) ** j) * (j + 1)), 1.4, 0.55, 0.0), 0, gain, pan=0.15 * (j - 2), at=at + j * 0.018)
strum(["C3", "G3", "C4", "E4", "G4"], 0.018, 0.2, t(77) + 0.05)
strum(["C3", "G3", "C4", "E4", "G4"], 0.011, 0.38, t(79) + 0.05)
strum(["C3", "G3", "C4", "E4", "G4"], 0.011, 0.3, t(79) + 0.38)

n = int(TOTAL * SR)
bed = reverb(music.x[:, :n], 0.25) + drums.x[:, :n]
bed = np.stack([filt(c, "lowpass", 9000) for c in bed])
# duck the bed under the voice
env = env_follow(voice, 0.01, 0.25)
duck = 1 - 0.55 * np.clip(env / (env.max() * 0.3), 0, 1)
mix = bed * duck * 0.55 + np.stack([voice, voice]) * 1.0 + sfx.x[:, :n]
fo = int(0.9 * SR)
mix[:, -fo:] *= np.linspace(1, 0, fo) ** 2
mix = mix / np.abs(mix).max() * 0.9
mix = limit(mix, -1.5)
raw = os.path.join(here, "raw.wav")
sf.write(raw, mix.T, SR)
dst = os.path.join(root, "public", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", dst], check=True)
os.remove(raw)
print("total", round(TOTAL, 3), "s  frames", round(TOTAL * 30), " I/peak", ebur128(dst))
