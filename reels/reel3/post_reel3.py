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

# ---------------------------------------------------------------- sound (Mixkit library, see reels/SONIDO.md)
from sound import Mix, load, SFX, MUSIC, best_window
f2t = lambda f: f / SRC_FPS
mx = Mix(DUR)
song = MUSIC(1021)                                            # "Christmas Jokes" (~124 BPM, playful)
st = best_window(song, 22.5, bpm=124)
NOMUSIC = "--no-music" in sys.argv
if not NOMUSIC: mx.add(load(song, st, 22.6), 0.0, gain_db=-1, fade_out=0.8)
for t in (f2t(3), 5 + f2t(17), 7 + f2t(16), 9.5 + f2t(17)):   # the four bounces off the dome
    mx.add(load(SFX(2894)), t - 0.03, gain_db=-6)                 # Boing hit sound
    mx.add(load(SFX(871)), t, gain_db=-11)                        # Fairy magic sparkle (the dome shimmers)
mx.add(load(SFX(1489)), 7.0, gain_db=-7)                          # Air woosh: parachute drop
mx.add(load(SFX(746)), 9.5 + f2t(21), gain_db=-4)                 # Cartoon dazzle hit and birds: dizzy
mx.add(load(SFX(2359)), 12.0 + f2t(9), gain_db=-6)                # Silly pop cluster: they look at each other
mx.add(load(SFX(2358)), 14.0, gain_db=-6)                         # Long pop: they look up
mx.add(load(SFX(2350)), 15.0, gain_db=-5)                         # Magic sparkle whoosh: up to the roof
for k in (0, 2): mx.add(load(SFX(939)), 15 + f2t(10 + 10 * k), gain_db=-7, max_len=2.5, fade_out=0.6)   # Christmas magic bell hit
mx.add(load(SFX(2256)), 18.6, gain_db=-6)                         # Kids cartoon close bells: snow angels
mx.duck(21.8, DUR, gain_db=-10, ramp=0.4)
mx.add(load(SFX(2988)), 22.0, gain_db=-2)                         # Christmas reveal tones: the message and logo
wav = os.path.join(OUT, "reel3_audio" + ("_sfx" if NOMUSIC else "") + ".wav"); mx.write(wav)

# ---------------------------------------------------------------- text plan
cards = {
    "A": paper_card("Plan A: the window.", 62, seed=1, tilt=-3),
    "B": paper_card("Plan B: the chimney.", 62, seed=2, tilt=2.5),
    "C": paper_card("Plan C: the basement.", 62, seed=3, tilt=-2),
    "dnd": paper_card("Do not disturb.", 54, fg=CORAL, seed=4, tilt=4),
    "off": paper_card("Even the apps took the night off.", 56, seed=5, tilt=-2.5),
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
    elif t < 22: place(fr, cards["off"], W / 2, 340, 18.8, t, t_out=21.85, mode="drop")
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
out = os.path.join(OUT, ("reel3_navidad_clean.mp4" if CLEAN else "reel3_navidad.mp4").replace('.mp4', '_sin_musica.mp4' if NOMUSIC else '.mp4'))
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
