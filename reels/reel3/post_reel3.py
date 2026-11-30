"""Post for Reel 3: upscale the 12 fps renders to 1080x1920 30 fps (stop-motion cadence),
add snow, bloom, vignette, grain, the text cards and an original 124 BPM score.
python3 post_reel3.py FRAMES_DIR OUT_DIR [--clean]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
from PIL import Image
from post import *

FR, OUT = sys.argv[1], sys.argv[2]; CLEAN = "--clean" in sys.argv
os.makedirs(OUT, exist_ok=True)
SRC_FPS, FPS, DUR = 12, 30, 25.5
CREAM, NIGHT, AMBER, CORAL = "#F4F1EA", "#14121F", "#FFB547", "#F96A78"
assets = os.path.join(os.path.dirname(FR.rstrip("/")), "assets")

# ---------------------------------------------------------------- score (original, 124 BPM)
BPM = 124; BEAT = 60 / BPM; n = int((DUR + 1.5) * SR); mus = np.zeros(n); sfx = np.zeros(n)
chords = [("C4", "E4", "G4"), ("A3", "C4", "E4"), ("F3", "A3", "C4"), ("G3", "B3", "D4")]
melody = ["E5", "G5", "A5", "G5", "E5", "D5", "C5", "D5", "E5", "G5", "C6", "A5", "G5", "E5", "D5", "G4"]
beats = int(DUR / BEAT)
for b in range(beats):
    t = b * BEAT; ch = chords[(b // 4) % 4]
    if t < 22:
        mix(mus, tone(NOTE[ch[0]] / 2, 0.5, "pluck", 0.35), t)                       # pizzicato bass
        if b % 2: mix(mus, tone(NOTE[ch[1]], 0.4, "pluck", 0.18), t)
        for e in (0, 0.5): mix(mus, shaker(0.05, 0.05 if e else 0.08), t + e * BEAT)  # sleigh-bell shaker
    if t < 12 or 18.5 <= t < 22:
        for e in (0, 0.5):
            note = melody[(b * 2 + int(e * 2)) % 16]
            kind = "bell" if t < 12 else "marimba"
            if (b * 2 + int(e * 2)) % 8 != 7: mix(mus, tone(NOTE[note], 0.6, kind, 0.22), t + e * BEAT)
    if 15 <= t < 18.5:                                                                # magic: bell arpeggio
        for k, nn in enumerate(("C5", "E5", "G5", "C6")): mix(mus, tone(NOTE[nn], 1.0, "bell", 0.16), t + k * BEAT / 4)
for nn in ("C4", "E4", "G4", "C5"): mix(mus, tone(NOTE[nn], 3.5, "pad", 0.18), 22.0)    # final chord
for nn in ("C5", "E5", "G5", "C6", "E6"): mix(mus, tone(NOTE[nn], 2.5, "bell", 0.14), 22.0 + 0.06 * "C5 E5 G5 C6 E6".split().index(nn))
mix(mus, tone(NOTE["C3"], 3.0, "pad", 0.12), 12.0)                                  # swell under the confusion
# SFX on the animation's frames (12 fps source)
f2t = lambda f: f / SRC_FPS
for t in (f2t(3), 5 + f2t(17), 7 + f2t(16), 9.5 + f2t(17)): mix(sfx, boing(), t); mix(sfx, thump(0.35), t)
mix(sfx, whoosh(1.1), 7.0)
for k in range(3): mix(sfx, pop(0.45), 12.0 + f2t(10) + k * 0.08)
for k in range(3): mix(sfx, pop(0.35), 14.0 + k * 0.07)
for k in range(6): mix(sfx, tone(NOTE["E6"] * (1 + 0.12 * k), 0.4, "bell", 0.12), 9.5 + f2t(22) + 0.09 * k)   # dizzy twinkle
for k in range(3): mix(sfx, tone(NOTE["G6"], 0.8, "bell", 0.2), 15 + f2t(10 + 10 * k))                        # key pulses
audio = 0.8 * mus + sfx
fade = int(0.6 * SR); audio[int(DUR * SR) - fade:int(DUR * SR)] *= np.linspace(1, 0, fade); audio = audio[:int(DUR * SR)]
wav = os.path.join(OUT, "reel3_audio.wav"); write_wav(wav, audio)

# ---------------------------------------------------------------- text plan
cards = {
    "A": paper_card("Plan A: the window.", 62, seed=1, tilt=-3),
    "B": paper_card("Plan B: the chimney.", 62, seed=2, tilt=2.5),
    "C": paper_card("Plan C: the basement.", 62, seed=3, tilt=-2),
    "dnd": paper_card("Do not disturb.", 54, fg=CORAL, seed=4, tilt=4),
}
b1 = bubble("What's going on here?", 54, tail="left"); b2 = bubble("We have 99+ notifications to deliver!", 50, tail="right")
logo = Image.open(os.path.join(assets, "logo_white.png")).convert("RGBA"); logo.thumbnail((620, 400))
snow = Snow()

def overlay(fr, t):
    if t < 2.5:
        words_in(fr, "3 apps.", 92, CREAM, W / 2, 330, 0.05, t, t_out=2.35)
        words_in(fr, "3 break-in plans.", 78, CREAM, W / 2, 440, 0.45, t, t_out=2.35)
        words_in(fr, "0 notifications delivered.", 66, AMBER, W / 2, 540, 1.05, t, step=0.1, t_out=2.35)
    elif t < 5:
        words_in(fr, "Christmas at Locky's place.", 76, CREAM, W / 2, 330, 2.6, t, t_out=4.85)
        place(fr, cards["dnd"], W / 2, 560, 3.6, t, t_out=4.85)
    elif t < 7: place(fr, cards["A"], W / 2, 360, 5.1, t, t_out=6.85, mode="drop")
    elif t < 9.5: place(fr, cards["B"], W / 2, 330, 7.1, t, t_out=9.35, mode="drop")
    elif t < 12: place(fr, cards["C"], W / 2, 360, 9.6, t, t_out=11.85, mode="drop")
    elif t < 15:
        place(fr, b1, 420, 380, 12.2, t, t_out=14.85)
        place(fr, b2, 640, 640, 13.4, t, t_out=14.85)
    elif t < 18.5: words_in(fr, "Oh. That's why.", 96, CREAM, W / 2, 360, 16.0, t, step=0.25, t_out=18.35)
    elif t < 22: words_in(fr, "Even the apps took the night off.", 72, NIGHT, W / 2, 330, 18.8, t, step=0.11, t_out=21.85)
    else:
        words_in(fr, "This Christmas,", 84, CREAM, W / 2, 620, 22.15, t, step=0.14)
        words_in(fr, "be present.", 104, AMBER, W / 2, 735, 22.5, t, step=0.18)
        place(fr, logo, W / 2, 1010, 23.4, t)
        words_in(fr, "Build a better day.", 52, CREAM, W / 2, 1150, 23.9, t, step=0.1)

if "--preview" in sys.argv:                                   # stills at given times, any frame as background
    ts = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
    bg = sys.argv[sys.argv.index("--preview") + 2]
    for t in ts:
        im = Image.open(bg).convert("RGB").resize((W, H), Image.LANCZOS); im = bloom(im)
        base = im.convert("RGBA"); base.alpha_composite(snow.layer(t)); im = grain(vignette(base.convert("RGB")), 1)
        if t >= 22: im = scrim(im, NIGHT, 0.62)
        fr = im.convert("RGBA"); overlay(fr, t); fr.convert("RGB").save(os.path.join(OUT, f"preview_{t:05.2f}.png"))
    sys.exit(0)
out = os.path.join(OUT, "reel3_navidad_clean.mp4" if CLEAN else "reel3_navidad.mp4")
enc = encoder(out, FPS, wav)
cache = {}
for k in range(int(DUR * FPS)):
    t = k / FPS; src = min(int(t * SRC_FPS), int(DUR * SRC_FPS) - 1)           # held frames: 3-2 cadence = on twos
    if src not in cache:
        cache.clear()
        im = Image.open(os.path.join(FR, f"f_{src:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        im = bloom(im)
        st = src / SRC_FPS
        if not (2.5 <= st < 5):                                                     # no snow indoors
            base = im.convert("RGBA"); base.alpha_composite(snow.layer(st)); im = base.convert("RGB")
        if st >= 22: im = scrim(im, NIGHT, alpha=min(0.62, (st - 22) / 0.6 * 0.62))
        im = vignette(im); im = grain(im, src)
        cache[src] = im
    fr = cache[src].convert("RGBA")
    if not CLEAN: overlay(fr, t)
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("[post] wrote", out)
