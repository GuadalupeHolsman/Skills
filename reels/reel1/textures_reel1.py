"""Textures for Reel 1: autoplay feed sequence (generic, no real app logos), the warning label,
and the 'apps paused' screen built on the real app screen. python3 textures_reel1.py APP_SCREENS_DIR OUT_DIR"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from post import font, hexrgb, wrap
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
APPS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(OUT, "feed"), exist_ok=True)
SW, SH = 540, 1170                              # screen texture (iPhone-like 19.5:9)
BLUE, LAV, CORAL, YEL, INK = "#303BB1", "#858EE5", "#F96A78", "#FDEE21", "#14173D"
PAL = [("#858EE5", "#303BB1"), ("#F96A78", "#FDB16A"), ("#2EC4B6", "#1B4B8A"), ("#FDEE21", "#F96A78"), ("#C38BFF", "#303BB1"), ("#8BD982", "#1E7A5A")]

def grad(c1, c2, t):
    y = np.linspace(0, 1, SH)[:, None, None]; a = np.array(hexrgb(c1)[:3]); b = np.array(hexrgb(c2)[:3])
    sh = 0.15 * math.sin(t * 2)
    g = a * (1 - np.clip(y + sh, 0, 1)) + b * np.clip(y + sh, 0, 1)
    return Image.fromarray(np.repeat(g, SW, axis=1).astype(np.uint8))

def video(i, t):
    """One generic 'short video': gradient scene with a looping subject + feed UI."""
    c1, c2 = PAL[i % len(PAL)]; im = grad(c1, c2, t + i); d = ImageDraw.Draw(im, "RGBA")
    k = i % 4
    if k == 0:   # bouncing ball
        y = 700 - abs(math.sin(t * 4)) * 420; d.ellipse((SW / 2 - 90, y - 90, SW / 2 + 90, y + 90), fill=(255, 255, 255, 235))
        d.ellipse((SW / 2 - 110, 800, SW / 2 + 110, 830), fill=(0, 0, 0, 60))
    elif k == 1:  # waves
        for j in range(6):
            pts = [(x, 520 + j * 70 + 40 * math.sin(x / 60 + t * 3 + j)) for x in range(0, SW + 10, 10)]
            d.line(pts, fill=(255, 255, 255, 200 - j * 25), width=14)
    elif k == 2:  # spinning shapes
        for j in range(5):
            a = t * 2 + j * 1.256; r = 150 + 40 * math.sin(t * 3 + j)
            x, y = SW / 2 + r * math.cos(a), 600 + r * math.sin(a)
            d.rounded_rectangle((x - 45, y - 45, x + 45, y + 45), 18, fill=(255, 255, 255, 220))
    else:         # dancing blob
        cx, cy = SW / 2 + 60 * math.sin(t * 3), 620
        pts = [(cx + (150 + 30 * math.sin(a * 3 + t * 5)) * math.cos(a), cy + (190 + 30 * math.cos(a * 2 + t * 4)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]
        d.polygon(pts, fill=(255, 255, 255, 225))
        d.ellipse((cx - 50, cy - 60, cx - 20, cy - 30), fill=hexrgb(INK)); d.ellipse((cx + 20, cy - 60, cx + 50, cy - 30), fill=hexrgb(INK))
    # feed UI (generic)
    for j, y in enumerate((700, 820, 940)):
        d.ellipse((SW - 92, y, SW - 32, y + 60), fill=(255, 255, 255, 200))
        d.text((SW - 62, y + 74), ("12.4K", "873", "Share")[j], font=font(20, "Bold"), fill=(255, 255, 255, 230), anchor="mm")
    d.rounded_rectangle((28, 1000, 300, 1032), 16, fill=(255, 255, 255, 220)); d.rounded_rectangle((28, 1046, 420, 1066), 10, fill=(255, 255, 255, 150))
    d.rounded_rectangle((28, 1076, 360, 1096), 10, fill=(255, 255, 255, 120))
    return im

FPS, DUR, CLIP, SWIPE = 30, 14, 1.5, 0.25
for f in range(FPS * DUR):
    t = f / FPS; i = int(t // CLIP); lt = t - i * CLIP
    cur = video(i, t)
    if lt > CLIP - SWIPE:       # autoplay: next video slides up on its own
        k = (lt - (CLIP - SWIPE)) / SWIPE; k = k * k * (3 - 2 * k); off = int(k * SH)
        frame = Image.new("RGB", (SW, SH)); frame.paste(cur, (0, -off)); frame.paste(video(i + 1, t), (0, SH - off)); cur = frame
    d = ImageDraw.Draw(cur, "RGBA")
    d.text((SW / 2, 60), "9:41", font=font(26, "Bold"), fill=(255, 255, 255, 255), anchor="mm")
    d.text((SW / 2, 118), "Up next", font=font(28, "Bold"), fill=(255, 255, 255, 235), anchor="mm")
    p = (lt / CLIP); d.rounded_rectangle((24, SH - 44, SW - 24, SH - 36), 4, fill=(255, 255, 255, 90))
    d.rounded_rectangle((24, SH - 44, 24 + (SW - 48) * p, SH - 36), 4, fill=hexrgb(CORAL))
    cur.save(os.path.join(OUT, "feed", f"feed_{f:04d}.png"))

# warning label (only the headline and the source, as the storyboard asks)
LW, LH = 1600, 1040; lab = Image.new("RGB", (LW, LH), "#FFFFFF"); d = ImageDraw.Draw(lab)
d.rectangle((0, 0, LW - 1, LH - 1), outline=hexrgb(CORAL), width=22); d.rectangle((0, LH - 70, LW, LH), fill=hexrgb(CORAL))
d.rectangle((60, 60, 470, 590), fill=hexrgb(BLUE))
d.rounded_rectangle((185, 150, 345, 500), 30, outline="#FFFFFF", width=16); d.ellipse((248, 450, 282, 484), fill="#FFFFFF")
d.text((530, 70), "WARNING", font=font(150), fill=hexrgb(CORAL))
y = 260
for line in wrap("AUTOPLAY STARTS THE NEXT ONE BEFORE YOU DECIDE", font(84), 1000):
    d.text((530, y), line, font=font(84), fill=hexrgb(BLUE)); y += 96
d.line((60, 800, LW - 60, 800), fill=hexrgb(INK), width=4)
d.text((60, 840), "The Lancet Psychiatry Commission, Nov 2026", font=font(56, "SemiBold"), fill=hexrgb(INK))
n = np.random.default_rng(1).normal(0, 4, (LH, LW, 1)); lab = Image.fromarray(np.clip(np.asarray(lab) + n, 0, 255).astype(np.uint8))
lab.save(os.path.join(OUT, "label.png"))

# 'apps paused' screen: the real 'You're Experience Ready!' screen, then the locked state on top of it
real = Image.open(os.path.join(APPS, "app6.webp")).convert("RGB").resize((SW, SH), Image.LANCZOS); real.save(os.path.join(OUT, "screen_ready.png"))
lk = real.filter(ImageFilter.GaussianBlur(18)); ov = Image.new("RGBA", (SW, SH), hexrgb(BLUE, 215)); lk = lk.convert("RGBA"); lk.alpha_composite(ov)
d = ImageDraw.Draw(lk)
cx, cy = SW / 2, 470
d.rounded_rectangle((cx - 95, cy - 40, cx + 95, cy + 130), 36, fill="#FFFFFF")
d.arc((cx - 62, cy - 130, cx + 62, cy + 10), 180, 360, fill="#FFFFFF", width=26)
d.line((cx - 62, cy - 60, cx - 62, cy - 30), fill="#FFFFFF", width=26); d.line((cx + 62, cy - 60, cx + 62, cy - 30), fill="#FFFFFF", width=26)
d.ellipse((cx - 18, cy + 25, cx + 18, cy + 61), fill=hexrgb(BLUE))
for r, a in ((200, 140), (250, 90), (300, 50)): d.ellipse((cx - r, cy + 45 - r, cx + r, cy + 45 + r), outline=hexrgb(CORAL, a), width=6)
d.text((cx, 720), "Apps off", font=font(64), fill="#FFFFFF", anchor="mm")
d.text((cx, 790), "Experience mode is on", font=font(30, "SemiBold"), fill=(228, 230, 250, 255), anchor="mm")
d.text((cx, 60), "9:41", font=font(26, "Bold"), fill="#FFFFFF", anchor="mm")
lk.convert("RGB").save(os.path.join(OUT, "screen_locked.png"))
print("textures done")
