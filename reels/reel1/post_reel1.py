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

# ---------------------------------------------------------------- sound (Mixkit library, see reels/SONIDO.md)
from sound import Mix, load, SFX, MUSIC, best_window
mx = Mix(DUR)
song = MUSIC(130)                                             # "Tech House vibes" (~124 BPM)
st = best_window(song, 15.5, bpm=124)
NOMUSIC = "--no-music" in sys.argv
if not NOMUSIC: mx.add(load(song, st, 15.5), 0.0, gain_db=-6, fade_out=1.2)
mx.duck(7.45, 9.42, gain_db=-14, ramp=0.1)                    # the break before the drop
mx.duck(12.0, 14.0, gain_db=-5, ramp=0.3)                     # the groove drops for the question
mx.add(load(SFX(2902)), 3 / FPS - 0.02, gain_db=0, max_len=3.0, fade_out=1.0)   # Movie impact intro presentation: the label slams (frame 3)
mx.add(load(SFX(1530)), 3 / FPS - 0.05, gain_db=-6)                              # Paper slide: label hits the glass
mx.add(load(SFX(1492)), 0.2, gain_db=-9)                                         # Cinematic whoosh: the camera pulls back
mx.add(load(SFX(1492)), 218 / FPS, gain_db=-8)                                   # whoosh: the phone turns to show its back
mx.add(load(SFX(1490)), 230 / FPS, gain_db=-7)                                   # Fast whoosh transition: the key comes in
mx.add(load(SFX(566)), 7.75, gain_db=-5, max_len=1.6, fade_out=0.1)             # Drum Roll: the build before the drop
mx.add(load(SFX(772)), 282 / FPS - 0.02, gain_db=0)                              # Quick zoom impact: THE DROP, the key scans
mx.add(load(SFX(2344)), 283 / FPS, gain_db=-5)                                   # Magic notification ring: the little bell
mx.add(load(SFX(1492)), 286 / FPS, gain_db=-7)                                   # whoosh: the phone whips back to the front
mx.add(load(SFX(3102)), 297 / FPS, gain_db=-4)                                   # Duct tape bandage: the label rips off
mx.add(load(SFX(1490)), 301 / FPS, gain_db=-9)                                   # the label flies away
mx.add(load(SFX(1489)), 420 / FPS, gain_db=-9)                                   # Air woosh: the phone drops out
mx.add(load(SFX(2633)), 14.0, gain_db=-6)                                        # Sweeping sparkle presentation intro: end card
mx.add(load(SFX(2364)), 446 / FPS, gain_db=-7)                                   # Hard pop click: the key settles
wav = os.path.join(OUT, "reel1_audio" + ("_sfx" if NOMUSIC else "") + ".wav"); mx.write(wav)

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
out = os.path.join(OUT, ("reel1_autoplay_clean.mp4" if CLEAN else "reel1_autoplay.mp4").replace('.mp4', '_sin_musica.mp4' if NOMUSIC else '.mp4'))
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
