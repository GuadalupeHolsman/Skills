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
F_SLAM = 48
mx.duck(F_SLAM / FPS - 0.35, F_SLAM / FPS, gain_db=-12, ramp=0.05)                # a breath before the slam
mx.duck(7.45, 9.42, gain_db=-14, ramp=0.1)                                         # the break before the drop
mx.duck(12.0, 14.0, gain_db=-5, ramp=0.3)
mx.add(load(SFX(1492)), F_SLAM / FPS - 0.55, gain_db=-8)                           # whoosh: the label comes at the lens
mx.add(load(SFX(2902)), F_SLAM / FPS - 0.02, gain_db=0, max_len=3.0, fade_out=1.0) # Movie impact intro presentation: SLAM on "WARNINGS"
mx.add(load(SFX(1530)), F_SLAM / FPS - 0.04, gain_db=-6)                           # Paper slide
mx.add(load(SFX(772)), 103 / FPS - 0.02, gain_db=-5)                               # Quick zoom impact: "Oh my god." punch-in
mx.add(load(SFX(1490)), 126 / FPS, gain_db=-6)                                     # Fast whoosh transition: "Good news." whip
mx.add(load(SFX(2344)), 4.25, gain_db=-7)                                          # Magic notification ring: good news ding
mx.add(load(SFX(1492)), 218 / FPS, gain_db=-8)                                     # whoosh: the phone turns
mx.add(load(SFX(1490)), 230 / FPS, gain_db=-7)                                     # the key comes in
mx.add(load(SFX(566)), 7.75, gain_db=-5, max_len=1.6, fade_out=0.1)               # Drum Roll: the build
mx.add(load(SFX(772)), 282 / FPS - 0.02, gain_db=0)                                # THE DROP: the key scans
mx.add(load(SFX(2344)), 283 / FPS, gain_db=-5)
mx.add(load(SFX(1492)), 286 / FPS, gain_db=-7)                                     # the phone whips back
mx.add(load(SFX(3102)), 297 / FPS, gain_db=-4)                                     # Duct tape bandage: the label rips off
mx.add(load(SFX(1490)), 301 / FPS, gain_db=-9)
mx.add(load(SFX(1489)), 420 / FPS, gain_db=-9)                                     # the phone drops out
mx.add(load(SFX(2633)), 14.0, gain_db=-6)                                          # end card
mx.add(load(SFX(2364)), 446 / FPS, gain_db=-7)                                     # the key settles
wav = os.path.join(OUT, "reel1_audio" + ("_sfx" if NOMUSIC else "") + ".wav"); mx.write(wav)

# ---------------------------------------------------------------- text on the beat grid
logo = Image.open(os.path.join(ASSETS, "logo_white.png")).convert("RGBA"); logo.thumbnail((640, 400))
step = BEAT / 2
from PIL import ImageDraw
def cap_word(w, size, color):
    """Creator-style caption word: heavy white (or colour) with a thick black outline."""
    f = font(size); bw = int(size * 0.11)
    tw = int(f.getlength(w)) + 2 * bw + 20; th = int(size * 1.35) + 2 * bw
    im = Image.new("RGBA", (tw, th)); d = ImageDraw.Draw(im)
    d.text((bw + 10, bw), w, font=f, fill=hexrgb(color), stroke_width=bw, stroke_fill=(0, 0, 0, 255))
    return im
def caption(fr, words, t_in, t, y, size=76, step=0.13, t_out=None, colors=None, maxw=920):
    """Words pop in one by one (overshoot), wrapped and centred; colors = {word_index: hex}."""
    colors = colors or {}; f = font(size); sp = f.getlength(" ")
    lines, cur, w_ = [], [], 0
    for i, w in enumerate(words.split()):
        wl = f.getlength(w)
        if cur and w_ + sp + wl > maxw: lines.append(cur); cur, w_ = [], 0
        cur.append((i, w)); w_ += (sp if len(cur) > 1 else 0) + wl
    lines.append(cur); lh = int(size * 1.22)
    for li, line in enumerate(lines):
        total = sum(f.getlength(w) for _, w in line) + sp * (len(line) - 1); x = W / 2 - total / 2
        for i, w in line:
            img = cap_word(w, size, colors.get(i, WHITE))
            place(fr, img, x + f.getlength(w) / 2, y + li * lh, t_in + i * step, t, t_out)
            x += f.getlength(w) + sp
def overlay(fr, t):
    if t < 1.58:
        caption(fr, "Did you know...", 0.15, t, 430, size=92, step=0.22, t_out=1.55)
    elif t < 3.38:
        caption(fr, "they're gonna start putting WARNINGS on phones?!", 1.6, t, 250, size=72, step=0.11, t_out=3.35, colors={4: YEL})
    elif t < 4.15:
        caption(fr, "Oh my god.", 103 / FPS, t, 380, size=118, step=0.18, t_out=4.12)
    elif t < 5.2:
        caption(fr, "Good news.", 4.2, t, 380, size=118, step=0.2, t_out=5.15, colors={0: YEL, 1: YEL})
    elif 7.3 <= t < 9.4:
        caption(fr, "Don't wait for the label.", 7.35, t, 330, size=80, step=step, t_out=9.3)
    elif 9.4 <= t < 12:
        caption(fr, "Set your own limit.", 284 / FPS, t, 330, size=96, step=step / 1.5, t_out=11.92, colors={0: CORAL, 1: CORAL, 2: CORAL, 3: CORAL})
    elif 12 <= t < 14:
        caption(fr, "Warning label on autoplay:", 12.05, t, 290, size=56, step=0.12, t_out=13.92, maxw=1000)
        caption(fr, "yes or no?", 12.75, t, 420, size=118, step=0.25, t_out=13.92, colors={0: YEL, 1: YEL, 2: YEL})
    elif t >= 14:
        place(fr, logo, W / 2, 560, 14.1, t)
        words_in(fr, "Build a better day.", 64, WHITE, W / 2, 720, 14.6, t, step=0.14)

def punch(im, k):
    """Beat punches: a quick zoom pop that decays (slam, 'Oh my god', drop)."""
    z = 1.0
    for f0, amp in ((48, 0.07), (103, 0.06), (282, 0.08)):
        if f0 <= k < f0 + 8: z = max(z, 1 + amp * (1 - (k - f0) / 8) ** 2)
    if z <= 1.0001: return im
    w2, h2 = int(W / z), int(H / z); x0, y0 = (W - w2) // 2, (H - h2) // 2
    return im.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.BICUBIC)
def whip_blur(im, k):
    """Directional smear on the 'Good news' whip (frames 126-134)."""
    if not 126 <= k <= 134: return im
    a = np.asarray(im).astype(np.float32); s_ = int(60 * (1 - abs(k - 129) / 6)); s_ = max(s_, 4)
    acc = sum(np.roll(a, -s_ // 2 + d * s_ // 6, axis=0) for d in range(7)) / 7
    return Image.fromarray(acc.astype(np.uint8))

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
    im = whip_blur(punch(im, k), k)
    fr = im.convert("RGBA")
    for f0 in (48, 282):                                   # impact flashes: the slam and the drop
        if f0 <= k <= f0 + 2: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, (120, 60, 25)[k - f0])))
    if not CLEAN: overlay(fr, t)
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("[post] wrote", out)
