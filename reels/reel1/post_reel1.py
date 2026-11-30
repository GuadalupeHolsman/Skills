"""Post for Reel 1: upscale the 30 fps renders to 1080x1920, light bloom/grain, word-by-word
text on the 124 BPM grid, original groove + hits. python3 post_reel1.py FRAMES_DIR ASSETS_DIR OUT_DIR [--clean]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
from PIL import Image
from post import *
FR, ASSETS, OUT = sys.argv[1:4]; CLEAN = "--clean" in sys.argv
os.makedirs(OUT, exist_ok=True)
FPS, N = 30, 538; DUR = N / FPS
BPM = 124; BEAT = 60 / BPM; bt = lambda b: b * BEAT
WHITE, CORAL, LAV, YEL = "#FFFFFF", "#F96A78", "#C9CDF5", "#FDEE21"

# ---------------------------------------------------------------- music (original)
n = int((DUR + 1) * SR); mus = np.zeros(n); sfx = np.zeros(n)
def crash(vol=0.35, dur=1.6):
    m = int(dur * SR); x = np.random.default_rng(9).normal(0, 1, m); x = x - np.convolve(x, np.ones(6) / 6, "same")
    return vol * x * env_exp(m, 0.45)
def clap(vol=0.3):
    m = int(0.15 * SR); x = np.random.default_rng(3).normal(0, 1, m); return vol * x * env_exp(m, 0.03)
def bass(freq, dur, vol=0.35):
    m = int(dur * SR); t = np.arange(m) / SR
    y = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5 + np.sin(2 * np.pi * freq * t)
    y = np.convolve(y, np.ones(30) / 30, "same"); return vol * y * env_exp(m, 0.25)
roots = ["A3", "A3", "F3", "G3"]
for b in range(int(DUR / BEAT) + 1):
    t = bt(b); bar = b // 4
    if t < 7.5 or 9.4 <= t < 14:
        quiet = 0.55 if 12 <= t < 14 else 1.0
        mix(mus, thump(0.8 * quiet), t)
        if b % 2: mix(mus, clap(0.32 * quiet), t)
        for e in (0.5,): mix(mus, shaker(0.04, 0.14 * quiet), t + e * BEAT)
        mix(mus, bass(NOTE[roots[bar % 4]] / 2, BEAT * 0.9, 0.3 * quiet), t)
        if b % 4 == 3: mix(mus, tone(NOTE["E5"], 0.4, "bell", 0.12 * quiet), t + 0.5 * BEAT)
    elif 7.5 <= t < 9.4:                                               # break: tom roll building to the drop
        for k in range(4): mix(mus, thump(0.35 + 0.1 * k) * 1, t + k * BEAT / 4)
for nn in ("A3", "C4", "E4", "A4"): mix(mus, tone(NOTE[nn], 3.6, "pad", 0.2), 14.0)
mix(mus, tone(NOTE["A5"], 2.0, "bell", 0.2), 14.0); mix(mus, tone(NOTE["E6"], 2.0, "bell", 0.12), 14.12)
# hits
mix(sfx, thump(1.0), 4 / FPS); mix(sfx, crash(0.4), 4 / FPS); mix(sfx, clap(0.4), 4 / FPS)    # the slam on frame 4
mix(sfx, whoosh(0.4, 0.3), 1.45)                                                         # pull-back
mix(sfx, whoosh(0.5, 0.25), 7.55)                                                        # key enters
mix(sfx, thump(1.0), 284 / FPS); mix(sfx, crash(0.45), 284 / FPS)                         # the drop / scan
mix(sfx, tone(NOTE["E6"], 1.2, "bell", 0.3), 285 / FPS); mix(sfx, tone(NOTE["B6"], 1.0, "bell", 0.18), 287 / FPS)
mix(sfx, whoosh(0.6, 0.3), 286 / FPS)                                                    # label flies away
mix(sfx, thump(0.5), 440 / FPS); mix(sfx, pop(0.3), 446 / FPS)                            # key lands
audio = 0.75 * mus + sfx; audio = audio[:int(DUR * SR)]
f = int(0.5 * SR); audio[-f:] *= np.linspace(1, 0, f)
wav = os.path.join(OUT, "reel1_audio.wav"); write_wav(wav, audio)

# ---------------------------------------------------------------- text on the beat grid
logo = Image.open(os.path.join(ASSETS, "logo_white.png")).convert("RGBA"); logo.thumbnail((640, 400))
step = BEAT / 2
def overlay(fr, t):
    if t < 1.5:
        place(fr, text_block("WARNING:", 104, CORAL), W / 2, 300, 0.0, t, t_out=1.42)
        words_in(fr, "this video plays the next one for you.", 64, WHITE, W / 2, 420, 0.25, t, step=0.11, t_out=1.42)
    elif t < 3.5:
        words_in(fr, "Should autoplay come with a warning?", 80, WHITE, W / 2, 330, 1.55, t, step=step / 1.2, t_out=3.42)
    elif 7.5 <= t < 9.4:
        words_in(fr, "Don't wait for the label.", 80, WHITE, W / 2, 330, 7.55, t, step=step, t_out=9.3)
    elif 9.4 <= t < 12:
        words_in(fr, "Set your own limit.", 96, CORAL, W / 2, 330, 284 / FPS, t, step=step / 1.5, t_out=11.92)
    elif 12 <= t < 14:
        words_in(fr, "Warning label on autoplay:", 62, WHITE, W / 2, 300, 12.05, t, step=0.12, t_out=13.92)
        words_in(fr, "yes or no?", 110, YEL, W / 2, 420, 12.75, t, step=0.25, t_out=13.92)
    elif t >= 14:
        place(fr, logo, W / 2, 560, 14.1, t)
        words_in(fr, "Build a better day.", 64, WHITE, W / 2, 720, 14.6, t, step=0.14)

if "--preview" in sys.argv:
    ts = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]; bg = sys.argv[sys.argv.index("--preview") + 2]
    for t in ts:
        im = Image.open(bg).convert("RGB").resize((W, H), Image.LANCZOS); fr = im.convert("RGBA"); overlay(fr, t)
        fr.convert("RGB").save(os.path.join(OUT, f"preview_{t:05.2f}.png"))
    sys.exit(0)
out = os.path.join(OUT, "reel1_autoplay_clean.mp4" if CLEAN else "reel1_autoplay.mp4")
enc = encoder(out, FPS, wav)
for k in range(N):
    t = k / FPS
    im = Image.open(os.path.join(FR, f"f_{k:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    im = grain(vignette(bloom(im, thresh=0.85, strength=0.3, tint=(0.9, 0.9, 1.0)), 0.18), k, 3.0)
    fr = im.convert("RGBA")
    if 282 <= k <= 284: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 110 if k == 284 else 50)))   # impact flash on the drop
    if not CLEAN: overlay(fr, t)
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("[post] wrote", out)
