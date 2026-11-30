"""Textures for Reel 1: the autoplay feed built from real stock clips (Mixkit), a cigarette-style
health-warning label, and the 'apps paused' screen built on the real app screen.
python3 textures_reel1.py APP_SCREENS_DIR OUT_DIR"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from post import font, hexrgb, wrap, FONTS
from stock import frames as stock_frames
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
import numpy as np
APPS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(OUT, "feed"), exist_ok=True)
SW, SH = 540, 1170                              # screen texture (iPhone-like 19.5:9)
BLUE, LAV, CORAL, YEL, INK = "#303BB1", "#858EE5", "#F96A78", "#FDEE21", "#14173D"
HELV = lambda size: ImageFont.truetype(os.path.join(FONTS, "LiberationSans-Bold.ttf"), size)   # Helvetica/Arial-like, as on tobacco warnings

# ---------------------------------------------------------------- feed: real stock clips, autoplay swipes up on its own
FPS, DUR, CLIP, SWIPE = 30, 14, 2.2, 0.28
CLIPS = [(51295, 2.0), (1494, 1.0), (42910, 2.5), (34382, 1.0), (46874, 2.0), (51314, 3.0)]   # (Mixkit id, start s)
HANDLES = ["@streetmoves", "@happydogs", "@5mincook", "@skatelife", "@weekendvibes", "@dancecourt"]
need = int(CLIP * FPS) + int(SWIPE * FPS) + 4
clips = [[Image.frombytes("RGB", (SW, SH), b) for b in stock_frames(i, st, need / FPS + 0.2, SW, SH, FPS)] for i, st in CLIPS]
def ui(im, idx, lt):
    """Generic short-video UI (no real app branding)."""
    d = ImageDraw.Draw(im, "RGBA")
    g = Image.new("RGBA", (SW, 420), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(420): gd.line([(0, y), (SW, y)], fill=(0, 0, 0, int(150 * (y / 420) ** 1.5)))
    im.paste(g, (0, SH - 420), g); d = ImageDraw.Draw(im, "RGBA")
    for j, (y, lab) in enumerate(((640, "48.2K"), (760, "1,204"), (880, "Share"))):
        cx, cy = SW - 52, y
        if j == 0:   # heart
            d.ellipse((cx - 26, cy - 16, cx, cy + 10), fill="white"); d.ellipse((cx - 2, cy - 16, cx + 24, cy + 10), fill="white")
            d.polygon([(cx - 26, cy + 1), (cx + 24, cy + 1), (cx - 1, cy + 30)], fill="white")
        elif j == 1: # bubble
            d.ellipse((cx - 26, cy - 22, cx + 26, cy + 20), fill="white"); d.polygon([(cx - 16, cy + 12), (cx - 2, cy + 18), (cx - 24, cy + 30)], fill="white")
        else:        # arrow
            d.polygon([(cx - 22, cy - 4), (cx + 4, cy - 26), (cx + 4, cy - 14), (cx + 26, cy - 14), (cx + 26, cy + 6), (cx + 4, cy + 6), (cx + 4, cy + 18)], fill="white")
        d.text((cx, cy + 50), lab, font=font(20, "Bold"), fill="white", anchor="mm")
    d.ellipse((24, SH - 210, 76, SH - 158), fill=(255, 255, 255, 230))
    d.text((90, SH - 196), HANDLES[idx % len(HANDLES)], font=font(26, "Bold"), fill="white")
    d.text((24, SH - 140), "wait for it... #fyp #viral", font=font(22, "Medium"), fill=(255, 255, 255, 220))
    d.text((SW / 2, 60), "9:41", font=font(24, "Bold"), fill="white", anchor="mm")
    d.text((SW / 2, 112), "For You", font=font(28, "Bold"), fill="white", anchor="mm")
    d.rounded_rectangle((24, SH - 58, SW - 24, SH - 52), 3, fill=(255, 255, 255, 90))
    d.rounded_rectangle((24, SH - 58, 24 + (SW - 48) * min(1, lt / CLIP), SH - 52), 3, fill=(255, 255, 255, 240))
    return im
for f in range(FPS * DUR):
    t = f / FPS; i = int(t // CLIP); lt = t - i * CLIP
    a = clips[i % len(clips)]; cur = ui(a[min(len(a) - 1, int(lt * FPS))].copy(), i, lt)
    if lt > CLIP - SWIPE:                      # autoplay: the next video slides up by itself
        k = (lt - (CLIP - SWIPE)) / SWIPE; k = k * k * (3 - 2 * k); off = int(k * SH)
        b = clips[(i + 1) % len(clips)]; nxt = ui(b[min(len(b) - 1, int((lt - (CLIP - SWIPE)) * FPS))].copy(), i + 1, 0)
        frame = Image.new("RGB", (SW, SH)); frame.paste(cur, (0, -off)); frame.paste(nxt, (0, SH - off)); cur = frame
    cur.save(os.path.join(OUT, "feed", f"feed_{f:04d}.png"))

# ---------------------------------------------------------------- cigarette-style health warning
# Layout of the tobacco graphic warnings: thick black border, "WARNING:" + statement in a bold
# grotesque (black on white), a hard photo, and the source line.
LW, LH = 1400, 1500; B = 34
lab = Image.new("RGB", (LW, LH), "black"); d = ImageDraw.Draw(lab)
TOP = 590
d.rectangle((B, B, LW - B, TOP), fill="white")
y = 70
d.text((80, y), "WARNING:", font=HELV(138), fill="black"); y += 168
f86 = HELV(108)
words, lines, cur_ = "Autoplay starts the next video before you decide.".split(), [], ""
for w_ in words:
    t_ = (cur_ + " " + w_).strip()
    if f86.getlength(t_) <= LW - 160 or not cur_: cur_ = t_
    else: lines.append(cur_); cur_ = w_
lines.append(cur_)
for l in lines: d.text((80, y), l, font=f86, fill="black"); y += 122
photo = Image.frombytes("RGB", (LW - 2 * B, LH - TOP - 2 * B - 70), stock_frames(43385, 4.0, 0.1, LW - 2 * B, LH - TOP - 2 * B - 70, 10)[0])
photo = ImageEnhance.Contrast(ImageEnhance.Color(photo).enhance(0.8)).enhance(1.15)
lab.paste(photo, (B, TOP + B // 2))
d.text((LW / 2, LH - B - 34), "Source: The Lancet Psychiatry Commission, Nov 2026", font=HELV(40), fill="white", anchor="mm")
n = np.random.default_rng(1).normal(0, 3, (LH, LW, 1)); lab = Image.fromarray(np.clip(np.asarray(lab) + n, 0, 255).astype(np.uint8))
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
