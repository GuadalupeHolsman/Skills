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
SRC_FPS, FPS, DUR = 24, 24, 27.5   # v4: smooth 24 fps animation, delivered at 24 fps
CREAM, NIGHT, AMBER, CORAL = "#F4F1EA", "#14121F", "#FFB547", "#F96A78"
assets = os.path.join(os.path.dirname(FR.rstrip("/")), "assets")

# ---------------------------------------------------------------- sound (Mixkit library, see reels/SONIDO.md)
from sound import Mix, load, SFX, MUSIC, best_window
f2t = lambda f: f / SRC_FPS
mx = Mix(DUR)
NOMUSIC = "--no-music" in sys.argv
song = MUSIC(1021)                                                     # "Christmas Jokes" (~124 BPM, playful)
st = best_window(song, 24.5, bpm=124)
if not NOMUSIC: mx.add(load(song, st, 24.6), 0.0, gain_db=-3, fade_out=0.9)
INTERIOR = [(2.5, 5.5), (8.0, 9.0), (11.75, 12.75), (20.5, 22.0)]
EXTERIOR = [(0.0, 2.5), (5.5, 8.0), (9.0, 11.75), (12.75, 20.5), (22.0, 24.5)]
for a, b in INTERIOR: mx.add(load(SFX(1330), 2.0, b - a), a, gain_db=-14, fade_out=0.2)       # Campfire crackles: the fireplace
for a, b in EXTERIOR: mx.add(load(SFX(1175), 1.0, b - a), a, gain_db=-16, fade_out=0.3)       # Winter wind loop
for t in (f2t(3), 5.5 + f2t(20), 10.25 + f2t(6), 12.75 + f2t(20)):                            # the four hits on the dome
    mx.add(load(SFX(2894)), t - 0.03, gain_db=-5)                                              # Boing hit sound
    mx.add(load(SFX(871)), t, gain_db=-9)                                                      # Fairy magic sparkle: the sparks
mx.add(load(SFX(539), 0.5, 1.3), 5.5, gain_db=-8, fade_out=0.2)                                # Footsteps on the snow: YouTube hops in
mx.add(load(SFX(539), 2.0, 1.4), 12.75, gain_db=-8, fade_out=0.2)                              # TikTok sneaks in
mx.add(load(SFX(2369)), 4.55, gain_db=-6)                                                      # Writing scribble on paper: brush on canvas
mx.add(load(SFX(3194)), 11.8, gain_db=-6)                                                      # Writing pencil: the palette dip
mx.add(load(SFX(395)), 9.0, gain_db=-7, max_len=1.8, fade_out=0.3)                             # Cartoon falling whistle: the parachute
mx.add(load(SFX(1489)), 10.3, gain_db=-9)                                                      # Air woosh: towards the dome
mx.add(load(SFX(746)), 12.75 + f2t(25), gain_db=-4)                                            # Cartoon dazzle hit and birds: dizzy
mx.add(load(SFX(2359)), 15.25 + f2t(9), gain_db=-6)                                            # Silly pop cluster: they look at each other
mx.add(load(SFX(2358)), 15.25 + f2t(21), gain_db=-6)                                           # Long pop: they look up
mx.add(load(SFX(2350)), 17.7, gain_db=-5)                                                      # Magic sparkle whoosh: up to the roof
for k in (0, 2): mx.add(load(SFX(939)), 18.0 + f2t(8 + 8 * k), gain_db=-7, max_len=2.2, fade_out=0.6)   # Christmas magic bell hit
mx.add(load(SFX(867)), 18.2, gain_db=-9)                                                       # Fairy glitter: the rays bloom
mx.add(load(SFX(2256)), 20.85, gain_db=-5)                                                     # Kids cartoon close bells: Locky proud
mx.add(load(SFX(584)), 22.0, gain_db=-6)                                                       # Sleigh Bells: snow angels
mx.duck(24.3, DUR, gain_db=-10, ramp=0.4)
mx.add(load(SFX(2988)), 24.5, gain_db=-2)                                                      # Christmas reveal tones: message and logo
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
    elif t < 4.5: words_in(fr, "Christmas at Locky's place.", 76, CREAM, W / 2, 330, 2.6, t, t_out=4.4)
    elif t < 5.5: place(fr, cards["dnd"], W / 2, 330, 4.55, t, t_out=5.4)
    elif t < 8.0: place(fr, cards["A"], W / 2, 330, 5.6, t, t_out=7.85, mode="drop")
    elif 9.0 <= t < 11.75: place(fr, cards["B"], W / 2, 330, 9.1, t, t_out=11.6, mode="drop")
    elif 12.75 <= t < 15.25: place(fr, cards["C"], W / 2, 330, 12.85, t, t_out=15.1, mode="drop")
    elif 15.25 <= t < 18.0:
        place(fr, b1, 420, 380, 15.55, t, t_out=17.85)
        place(fr, b2, 640, 640, 16.6, t, t_out=17.85)
    elif 18.0 <= t < 20.5: words_in(fr, "Oh. That's why.", 96, CREAM, W / 2, 360, 18.6, t, step=0.25, t_out=20.35)
    elif 22.0 <= t < 24.5: place(fr, cards["off"], W / 2, 340, 22.2, t, t_out=24.35, mode="drop")
    elif t >= 24.5:
        words_in(fr, "This Christmas,", 84, CREAM, W / 2, 620, 24.65, t, step=0.14)
        words_in(fr, "be present.", 104, AMBER, W / 2, 735, 25.0, t, step=0.18)
        place(fr, logo, W / 2, 1010, 25.9, t)
        words_in(fr, "Build a better day.", 52, CREAM, W / 2, 1150, 26.4, t, step=0.1)

def grade(im, indoor):
    """Christmas-film grade: warm, golden interiors; cool blue night outside with warm highlights kept;
    gentle S-curve for contrast and a touch more saturation."""
    import numpy as _np
    a = _np.asarray(im).astype(_np.float32) / 255.0
    a = a * (_np.array([1.07, 1.0, 0.9]) if indoor else _np.array([0.94, 0.99, 1.07]))
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 1.12                                  # saturation
    a = _np.clip(a, 0, 1); a = a + 0.12 * (a - 0.5) * (1 - _np.abs(2 * a - 1))   # soft S-curve
    return Image.fromarray((_np.clip(a, 0, 1) * 255).astype(_np.uint8))

if "--preview" in sys.argv:                                   # stills at given times, any frame as background
    ts = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
    bg = sys.argv[sys.argv.index("--preview") + 2]
    for t in ts:
        im = Image.open(bg).convert("RGB").resize((W, H), Image.LANCZOS); im = bloom(im)
        base = im.convert("RGBA"); base.alpha_composite(snow.layer(t)); im = grain(vignette(base.convert("RGB")), 1)
        if t >= 24.5: im = scrim(im, NIGHT, 0.62)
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
        st = src / SRC_FPS
        im = grade(im, any(a <= st < b for a, b in ((2.5, 5.5), (8.0, 9.0), (11.75, 12.75), (20.5, 22.0))))
        im = bloom(im)
        if not any(a <= st < b for a, b in ((2.5, 5.5), (8.0, 9.0), (11.75, 12.75), (20.5, 22.0))):   # no snow indoors
            base = im.convert("RGBA"); base.alpha_composite(snow.layer(st)); im = base.convert("RGB")
        if st >= 24.5: im = scrim(im, NIGHT, alpha=min(0.62, (st - 24.5) / 0.6 * 0.62))
        im = vignette(im); im = grain(im, src)
        cache[src] = im
    fr = cache[src].convert("RGBA")
    if not CLEAN: overlay(fr, t)
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("[post] wrote", out)
