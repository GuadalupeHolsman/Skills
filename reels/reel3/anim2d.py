"""Reel 3 · 2D cut-out animation (ligne claire). Step 2: moves the drawn cut-outs from sprites_2d.py.
python3 anim2d.py SPRITES_DIR OUT_FRAMES_DIR [first last]
Writes f_0000.png ... (1080x1920, 24 fps, 27.5 s) — the same shot timing as the 3D version, so post_reel3.py
(texts, falling snow, grade, sound) runs on these frames unchanged.
"""
import sys, os, math, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SP, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FPS, W, H = 24, 1080, 1920
F = lambda s: int(round(s * FPS))
SHOTS = [("01_hook", 0, 2.5), ("02_locky", 2.5, 4.5), ("03_brush", 4.5, 5.5), ("04_window", 5.5, 8.0),
         ("05_focus", 8.0, 9.0), ("06_chute_low", 9.0, 10.25), ("07_chute_top", 10.25, 11.75), ("08_palette", 11.75, 12.75),
         ("09_basement", 12.75, 15.25), ("10_confused", 15.25, 18.0), ("11_key", 18.0, 20.5), ("12_reveal", 20.5, 22.0),
         ("13_angels", 22.0, 24.5), ("14_end", 24.5, 27.5)]
FR = {n: (F(a), F(b)) for n, a, b in SHOTS}
N = F(27.5)
first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, N - 1)
INK = (14, 12, 18, 255)
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
_c = {}
def img(name):
    if name not in _c: _c[name] = Image.open(os.path.join(SP, name + ".png")).convert("RGBA")
    return _c[name]
meta = json.load(open(os.path.join(SP, "meta.json")))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def out_back(t, s=1.7): t = clamp(t) - 1; return 1 + t * t * ((s + 1) * t + s)
def lerp(a, b, t): return a + (b - a) * t

def put(canvas, im, cx, cy, sx=1.0, sy=None, rot=0.0, alpha=1.0, flip=False):
    """Composite a cut-out centred at (cx, cy) with scale/rotation (squash & stretch = sx != sy)."""
    sy = sx if sy is None else sy
    w, h = max(1, int(im.width * abs(sx))), max(1, int(im.height * abs(sy)))
    t = im.resize((w, h), Image.LANCZOS)
    if flip or sx < 0: t = t.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: t = t.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: a = t.getchannel("A").point(lambda v: int(v * alpha)); t.putalpha(a)
    canvas.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))

def view(canvas, cx, cy, zoom):
    """2D camera: crop a window of the scene canvas and scale it to the 9:16 frame."""
    vw, vh = canvas.width / zoom, canvas.height / zoom
    x0 = clamp(cx - vw / 2, 0, canvas.width - vw); y0 = clamp(cy - vh / 2, 0, canvas.height - vh)
    return canvas.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.LANCZOS)

# ------------------------------------------------------------------ exterior scene (1350 x 2400 canvas)
EW, EH = img("ext_main").size
top, left, right, ctr = [tuple(p) for p in meta["ext_dome"]]
DCX, DCY = ctr; RX = (right[0] - left[0]) / 2; RY = ctr[1] - top[1]
PPM = RX / 5.2                                     # pixels per metre at the globe
GROUND = left[1] + 0.35 * PPM
SIDE_GROUND = EH * 0.82                            # the snow in front of the globe base
APP_S = PPM / 500 * 1.5                           # studio sprites: 500 px per metre (ortho 2 m over 1000 px)
G = 9.8 * PPM / FPS ** 2 * 0.85                    # gravity in px / frame^2 (slightly floaty = cartoon)
def on_dome(theta, out=0.0):
    return DCX + (RX + out) * math.cos(theta), DCY - (RY + out) * math.sin(theta)
rng = np.random.default_rng(3)
def sky():
    y = np.linspace(0, 1, EH)[:, None]
    top_c, bot_c = np.array([16, 22, 58]), np.array([52, 66, 128])
    g = (top_c + (bot_c - top_c) * np.clip(y * 1.3, 0, 1)[..., None]).repeat(EW, axis=1)
    im = Image.fromarray(g.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    for _ in range(260):
        x, yy = rng.uniform(0, EW), rng.uniform(0, EH * 0.55); r = rng.choice([1, 1, 1.5, 2.5])
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 250, 225, int(rng.uniform(120, 255))))
    return im
SKY = sky()
STAR_TW = [(rng.uniform(0, EW), rng.uniform(0, EH * 0.5), rng.uniform(0, 6.28)) for _ in range(28)]
CH = tuple(meta["ext_chimney"]); KEY = tuple(meta["ext_key"])
PUFFS = [(rng.uniform(0, 1), rng.uniform(-1, 1)) for _ in range(9)]
def smoke(cv, f):
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (ph, wob) in enumerate(PUFFS):
        t = ((f / 70.0) + k / len(PUFFS)) % 1.0
        x = CH[0] + 40 * t * math.sin(t * 5 + k) + wob * 10; y = CH[1] - t * 0.9 * PPM * 3.2
        r = (0.12 + 0.55 * t) * PPM; a = int(150 * (1 - t) ** 1.2)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(205, 210, 224, a), outline=(60, 62, 80, int(a * 0.6)), width=3)
    cv.alpha_composite(lay)
def key_glow(cv, f, power=0.0, rays=0.0):
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    kx, ky = KEY; base = 0.55 * PPM * (1 + 0.06 * math.sin(f * 0.25)) * (1 + power)
    for i in range(10, 0, -1):
        r = base * i / 6; d.ellipse((kx - r, ky - r, kx + r, ky + r), fill=(255, 205, 110, int((18 + 40 * power) * (11 - i) / 10)))
    if rays > 0:
        for k in range(12):
            a = math.radians(k * 30 + f * 1.6); a2 = a + math.radians(7); L = (1.4 + 1.6 * rays) * PPM
            d.polygon([(kx, ky), (kx + L * math.cos(a), ky + L * math.sin(a)), (kx + L * math.cos(a2), ky + L * math.sin(a2))], fill=(255, 214, 120, int(120 * rays)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
def ext_scene(f, key_power=0.0, rays=0.0, extra=None):
    cv = SKY.copy(); d = ImageDraw.Draw(cv)
    for (x, y, ph) in STAR_TW:
        a = int(160 + 95 * math.sin(f * 0.2 + ph)); d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=(255, 245, 200, a))
    far = img("ext_far"); cv.alpha_composite(far, (int(4 * math.sin(f * 0.01)), 0))
    smoke(cv, f)
    cv.alpha_composite(img("ext_main"))
    key_glow(cv, f, key_power, rays)
    if extra: extra(cv)
    return cv

# ------------------------------------------------------------------ effects
def sparks(cv, x, y, age, seed=1):
    if not (0 <= age < 14): return
    r_ = random.Random(seed); d = ImageDraw.Draw(cv)
    for k in range(12):
        a = r_.uniform(0, 6.28); sp = r_.uniform(6, 16); dist = sp * age; s = max(1, 9 - age * 0.6)
        px, py = x + dist * math.cos(a), y + dist * math.sin(a) + 0.3 * age * age
        d.ellipse((px - s, py - s, px + s, py + s), fill=(255, 224, 110, 255), outline=INK, width=2)
def ripple(cv, x, y, age):
    if not (0 <= age < 16): return
    d = ImageDraw.Draw(cv); r = 20 + age * 14; a = int(255 * (1 - age / 16))
    d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=(255, 190, 90, a), width=6)
def dizzy(cv, x, y, f):
    d = ImageDraw.Draw(cv)
    for k in range(3):
        a = f * 0.35 + k * 2.09; px, py = x + 70 * math.cos(a), y + 22 * math.sin(a); r = 16
        pts = [(px + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5), py + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=(255, 220, 80, 255), outline=INK, width=3)

def ballistic(p0, v0, t, ground=None, rest=0.35):
    """2D projectile with bounces on the ground line; returns (x, y, landed_frames)."""
    x, y = p0; vx, vy = v0; landed = None
    for i in range(int(t)):
        vy += G; x += vx; y += vy
        if ground is not None and y > ground:
            y = ground; vy = -vy * rest; vx *= 0.6
            landed = i if landed is None else landed
            if abs(vy) < 2: vy = 0
    return x, y, landed

# ------------------------------------------------------------------ painting (canvas reveal, same order map as 3D)
PAINT = Image.open(os.path.join(ASSETS, "painting.png")).convert("RGBA")
ORDER = np.asarray(Image.open(os.path.join(ASSETS, "order.png")).resize(PAINT.size, Image.BILINEAR)).astype(np.float32)
ORDER = ORDER / (65535.0 if ORDER.max() > 255 else 255.0)
P0, P1 = 30, FR["12_reveal"][0] - 12
def progress(f): return clamp((f - P0) / (P1 - P0)) ** 0.95
def painted(f):
    m = np.clip((progress(f) - ORDER) * 140, 0, 1)
    blank = Image.new("RGBA", PAINT.size, (238, 232, 220, 255))
    return Image.composite(PAINT, blank, Image.fromarray((m * 255).astype(np.uint8)))
def front_uv(pr, nb=7):
    q = clamp(pr, 0, 0.99999) * nb; b = int(q); u = q - b
    if b % 2: u = 1 - u
    return u, (b + 0.5) / nb

# ------------------------------------------------------------------ apps
def app(name, pose="stand"): return img(f"{name}_{pose}")
def walk_pose(f): return "step" if (f // 4) % 2 else "stand"

# ------------------------------------------------------------------ shots
def shot_hook(f):
    a, b = FR["01_hook"]; t = f - a
    th = math.radians(55); hx, hy = on_dome(th, 0.3 * PPM); fh = 12
    def extra(cv):
        if t <= fh:                                    # flies in on an arc from the top-right
            u = t / fh; x = lerp(hx + 3.2 * PPM, hx, u); y = lerp(hy - 2.6 * PPM, hy, u) - math.sin(u * math.pi) * 0.4 * PPM
            put(cv, app("AppVideo", "armsup"), x, y, APP_S, rot=-25 * (1 - u))
        else:                                          # squash on the glass, then ballistic bounce away with spin
            tt = t - fh; sq = 1 + 0.45 * math.exp(-tt / 2) * math.cos(tt * 1.3)
            x, y, _ = ballistic((hx, hy), (9, -16), tt)
            put(cv, app("AppVideo", "armsup"), x, y, APP_S * sq, APP_S / sq, rot=-tt * 22)
            sparks(cv, hx - 30, hy, tt, 7); ripple(cv, hx - 40, hy, tt)
    cv = ext_scene(f, extra=extra)
    z = lerp(1.05, 1.16, ease(t / (b - a)))
    return view(cv, DCX, DCY - 0.4 * PPM, z)

INT_S = 2 / 3                                          # Locky sprites were rendered at 150 %
def interior(f, locky_name, easel="back", cam=(540, 1100, 1.0), easel_sx=1.0):
    cv = img("int_room").copy()
    lk = img(locky_name); cv.alpha_composite(lk.resize((int(lk.width * INT_S), int(lk.height * INT_S)), Image.LANCZOS))
    if easel == "back": cv.alpha_composite(img("int_easel_back"))
    elif easel:
        e = img(easel); bb = e.getbbox()
        if bb:
            cx = (bb[0] + bb[2]) / 2; part = e.crop(bb)
            put(cv, part, cx, (bb[1] + bb[3]) / 2, max(0.02, abs(easel_sx)), 1.0)
    return view(cv, *cam)
def paint_cycle(f): return f"locky_paint_{(f // 3) % 8}"
def shot_locky(f):
    a, b = FR["02_locky"]; t = (f - a) / (b - a)
    return interior(f, paint_cycle(f), cam=(560, lerp(1120, 1080, ease(t)), lerp(1.05, 1.15, ease(t))))
def shot_focus(f):
    a, b = FR["05_focus"]; t = (f - a) / (b - a)
    return interior(f, "locky_focus", cam=(620, 980, lerp(2.0, 2.15, t)))

def canvas_insert(f, brush=True, dip=None):
    bg = Image.new("RGBA", (W, H), (120, 74, 44, 255)); d = ImageDraw.Draw(bg)
    for k in range(0, H, 90): d.line((0, k, W, k + 30), fill=(104, 62, 36, 255), width=6)   # wood wall
    can = painted(f).resize((980, 820), Image.LANCZOS)
    frame = Image.new("RGBA", (1010, 850), (240, 236, 226, 255)); ImageDraw.Draw(frame).rectangle((0, 0, 1009, 849), outline=INK, width=6)
    frame.alpha_composite(can, (15, 15))
    put(bg, frame, W / 2, H / 2 - 40, 1.0, rot=2.5)
    if brush:
        u, v = front_uv(progress(f)); jig = math.sin(f * 1.3) * 0.03
        tx = W / 2 - 490 + (u + jig) * 980; ty = H / 2 - 40 - 410 + v * 820
        d = ImageDraw.Draw(bg)
        hx, hy = tx + 260, ty + 520                        # handle comes from bottom-right (Locky's hand)
        d.line((tx, ty, hx, hy), fill=INK, width=30); d.line((tx, ty, hx, hy), fill=(190, 120, 60, 255), width=22)
        d.polygon([(tx - 18, ty - 10), (tx + 22, ty + 8), (tx + 40, ty + 50), (tx + 6, ty + 62)], fill=(60, 140, 90, 255), outline=INK)
        d.ellipse((hx - 90, hy - 90, hx + 90, hy + 90), fill=(250, 250, 250, 255), outline=INK, width=6)   # Locky's white glove
    return bg

def palette_insert(f):
    a, b = FR["08_palette"]; t = (f - a) / (b - a)
    bg = Image.new("RGBA", (W, H), (150, 92, 54, 255)); d = ImageDraw.Draw(bg)
    for k in range(0, W, 120): d.line((k, 0, k + 40, H), fill=(132, 80, 46, 255), width=8)       # floor boards
    d.ellipse((140, 620, 940, 1300), fill=(201, 148, 92, 255), outline=INK, width=8)
    d.ellipse((260, 1020, 380, 1120), fill=(150, 92, 54, 255), outline=INK, width=6)              # thumb hole
    for k, c in enumerate(((228, 50, 60), (255, 210, 60), (60, 170, 90), (130, 120, 220), (250, 250, 245), (40, 150, 190))):
        x, y = 330 + 95 * k, 760 + 60 * math.sin(k * 1.2); r = 52
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=c + (255,), outline=INK, width=5)
    dip = math.sin(math.pi * clamp(t)); tx, ty = 620, lerp(380, 760, dip)
    hx, hy = tx + 240, ty - 520
    d.line((tx, ty, hx, hy), fill=INK, width=30); d.line((tx, ty, hx, hy), fill=(190, 120, 60, 255), width=22)
    d.polygon([(tx - 20, ty - 30), (tx + 20, ty - 34), (tx + 10, ty + 20), (tx - 8, ty + 22)], fill=(60, 140, 90, 255), outline=INK)
    d.ellipse((hx - 90, hy - 90, hx + 90, hy + 90), fill=(250, 250, 250, 255), outline=INK, width=6)
    return bg

def shot_window(f):
    a, b = FR["04_window"]; t = f - a
    th = math.radians(47); hx, hy = on_dome(th, 0.3 * PPM); gy = SIDE_GROUND
    def extra(cv):
        if t < 30:                                     # hops in from the right
            u = t / 30; x = lerp(EW + 200, hx + 1.3 * PPM, u); hop = abs(math.sin(u * math.pi * 4)) * 0.35 * PPM
            put(cv, app("AppVideo", walk_pose(f)), x, gy - hop, APP_S, flip=True)
        elif t < 38:                                   # anticipation crouch
            put(cv, app("AppVideo", "stand"), hx + 1.3 * PPM, gy + 12, APP_S * 1.15, APP_S * 0.82, flip=True)
        elif t < 46:                                   # leap at the window
            u = (t - 38) / 8; x = lerp(hx + 1.3 * PPM, hx, u); y = lerp(gy, hy, u) - math.sin(u * math.pi) * 0.6 * PPM
            put(cv, app("AppVideo", "armsup"), x, y, APP_S * 0.9, APP_S * 1.15, flip=True)
        else:                                          # SPLAT on the glass, then falls off with gravity, lands, bounces
            tt = t - 46
            if tt < 6: put(cv, app("AppVideo", "armsup"), hx + 8, hy, APP_S * 0.45, APP_S * 1.3, flip=True)
            else:
                x, y, _ = ballistic((hx + 8, hy), (6, -4), tt - 6, ground=gy)
                put(cv, app("AppVideo", "stand"), x, y, APP_S, rot=-min(90, (tt - 6) * 9), flip=True)
            sparks(cv, hx - 20, hy, tt, 3); ripple(cv, hx - 30, hy, tt)
    cv = ext_scene(f, extra=extra)
    return view(cv, lerp(hx + 0.2 * PPM, hx - 0.2 * PPM, ease(t / (b - a))), (gy + hy) / 2, 1.35)

def shot_chute(f):
    a6, b6 = FR["06_chute_low"]; a7, b7 = FR["07_chute_top"]; ft = a7 + 12
    th = math.radians(84); tx, ty = on_dome(th, 0.25 * PPM)
    def extra(cv):
        if f <= ft:                                    # constant sink under the canopy, pendulum sway
            u = (f - a6) / (ft - a6); sway = math.sin(f * 0.11)
            x = tx + 0.4 * PPM * (1 - u) + 0.25 * PPM * sway; y = lerp(ty - 5.5 * PPM, ty - 0.9 * PPM, u)
            put(cv, img("AppSocial_chute"), x, y, APP_S * 1.05, rot=-9 * sway)
        else:                                          # SPLAT: flattened against the glass, stuck, then slides down
            tt = f - ft; sq = 1 + 0.25 * math.exp(-tt / 3) * math.cos(tt * 1.5)
            slide = max(0, tt - 12) ** 2 * 0.0035
            th2 = th - slide; x, y = on_dome(th2, 0.06 * PPM)
            put(cv, app("AppSocial", "armsup"), x, y, APP_S * 1.4 * sq, APP_S * 0.42 / sq, rot=math.degrees(th2) - 90)
            sparks(cv, x, y, tt, 5); ripple(cv, x, y + 10, tt)
    cv = ext_scene(f, extra=extra)
    if f < a7: return view(cv, tx, lerp(ty - 2.6 * PPM, ty - 1.6 * PPM, ease((f - a6) / (b6 - a6))), 2.0)
    return view(cv, tx, ty - 0.3 * PPM, lerp(1.9, 2.15, ease((f - a7) / (b7 - a7))))

def shot_basement(f):
    a, b = FR["09_basement"]; t = f - a
    th = math.radians(133); hx, hy = on_dome(th, 0.3 * PPM); gy = SIDE_GROUND
    def extra(cv):
        if t < 30:                                     # tiptoes in from the left (small hops)
            u = t / 30; x = lerp(-200, hx - 1.3 * PPM, u); hop = abs(math.sin(u * math.pi * 6)) * 0.15 * PPM
            put(cv, app("AppChat", walk_pose(f)), x, gy - hop, APP_S)
        elif t < 36: put(cv, app("AppChat", "stand"), hx - 1.3 * PPM, gy + 12, APP_S * 1.15, APP_S * 0.82)
        elif t < 42:
            u = (t - 36) / 6; x = lerp(hx - 1.3 * PPM, hx, u); y = lerp(gy, hy, u) - math.sin(u * math.pi) * 0.4 * PPM
            put(cv, app("AppChat", "armsup"), x, y, APP_S * 0.9, APP_S * 1.15)
        else:
            tt = t - 42
            x, y, landed = ballistic((hx, hy), (-7, -6), tt, ground=gy)
            put(cv, app("AppChat", "stand"), x, y, APP_S, rot=min(25, tt * 4) if landed is None else 8 * math.sin(tt * 0.4))
            sparks(cv, hx + 20, hy, tt, 9); ripple(cv, hx + 30, hy, tt)
            if tt > 14: dizzy(cv, x, y - 0.75 * PPM, f)
    cv = ext_scene(f, extra=extra)
    return view(cv, lerp(hx - 0.2 * PPM, hx + 0.2 * PPM, ease(t / (b - a))), (gy + hy) / 2, 1.35)

def shot_confused(f):
    a, b = FR["10_confused"]; t = f - a; gy = SIDE_GROUND + 0.4 * PPM
    xs = {"AppChat": DCX - 1.6 * PPM, "AppVideo": DCX - 0.2 * PPM, "AppSocial": DCX + 1.2 * PPM}
    def extra(cv):
        for i, (n, x) in enumerate(xs.items()):
            pose = "stand"
            if 14 < t < 40: pose = "armsup"                                   # shrug
            look = (t // 10) % 2 == 1 if t < 44 else False
            hop = abs(math.sin((t + i * 5) * 0.25)) * 8 if t < 44 else 0
            put(cv, app(n, pose), x, gy - hop - i * 4, APP_S * 1.3, flip=look)
            if 18 < t < 44:
                d = ImageDraw.Draw(cv); qx, qy = x, gy - 1.25 * PPM; s = 46
                d.text((qx, qy), "?", fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=INK, anchor="mm", font=QFONT)
    cv = ext_scene(f, key_power=0.2 * ease((t - 44) / 20), extra=extra)
    u = ease((t - 44) / (b - a - 44))                                       # look up with them: tilt to the key
    return view(cv, DCX - 0.2 * PPM, lerp(gy - 1.2 * PPM, KEY[1] + 1.2 * PPM, u), lerp(1.7, 1.45, u))

def shot_key(f):
    a, b = FR["11_key"]; t = (f - a) / (b - a)
    p = 0.6 + 0.6 * abs(math.sin(f * 0.18)); r = ease(t * 1.5)
    def extra(cv):
        d = ImageDraw.Draw(cv); rr = random.Random(f // 2)
        for k in range(16):
            x = KEY[0] + rr.uniform(-2.5, 2.5) * PPM; y = KEY[1] + rr.uniform(-2.5, 2.5) * PPM; s = rr.uniform(4, 10)
            d.polygon([(x, y - s * 2), (x + s * 0.5, y), (x, y + s * 2), (x - s * 0.5, y)], fill=(255, 240, 180, 230))
    cv = ext_scene(f, key_power=p, rays=r, extra=extra)
    return view(cv, KEY[0], KEY[1] + 0.3 * PPM, lerp(2.2, 2.6, ease(t)))

def shot_reveal(f):
    a, b = FR["12_reveal"]; t = f - a
    if t < 6: return interior(f, paint_cycle(f), cam=(560, 1080, 1.12))
    if t < 16:                                       # spins the easel round: back -> edge -> front (with overshoot)
        u = (t - 6) / 10; sx = math.cos(u * math.pi)
        lk = "locky_joy_0" if u > 0.5 else paint_cycle(f)
        return interior(f, lk, easel=("int_easel_back" if sx > 0 else "int_easel_front"), cam=(560, 1080, 1.12), easel_sx=abs(sx))
    k = min(3, (t - 16) // 5)
    return interior(f, f"locky_joy_{k}", easel="int_easel_front", cam=(560, lerp(1080, 1040, ease((t - 16) / 20)), lerp(1.12, 1.2, ease((t - 16) / 20))))

SNOW = None
def snowfield():
    global SNOW
    if SNOW is None:
        n = rng.random((H // 8, W // 8)); n = Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
        a = np.asarray(n).astype(np.float32) / 255
        base = np.stack([232 + a * 18, 238 + a * 14, 250 + a * 5], -1)
        SNOW = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    return SNOW.copy()
def shot_angels(f):
    a = FR["13_angels"][0]; t = f - a
    cv = snowfield(); d = ImageDraw.Draw(cv)
    pos = [(W * 0.26, H * 0.5, -10, "AppVideo"), (W * 0.52, H * 0.47, 0, "AppSocial"), (W * 0.78, H * 0.51, 10, "AppChat")]
    grow = clamp(t / 30)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for x, y, rot, n in pos:                          # snow-angel imprint: wing fan + skirt, soft blue shadow
        spread = 150 + 120 * grow
        dl.ellipse((x - spread - 60, y - 230, x + spread + 60, y + 60), fill=(170, 186, 228, int(200 * grow)))
        dl.polygon([(x - 120, y + 20), (x + 120, y + 20), (x + 60 + 90 * grow, y + 330), (x - 60 - 90 * grow, y + 330)], fill=(170, 186, 228, int(200 * grow)))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); cv.alpha_composite(lay)
    for x, y, rot, n in pos:
        pose = "armsup" if (t // 8) % 2 else "stand"       # flapping arms (seen from above, lying on their backs)
        put(cv, app(n, pose), x, y, 0.62, rot=rot)
    z = lerp(1.0, 1.0, 0)
    if f >= FR["14_end"][0]:
        u = ease((f - FR["14_end"][0]) / (FR["14_end"][1] - FR["14_end"][0])); zz = lerp(1.0, 0.86, u)
        cv2 = snowfield(); put(cv2, cv, W / 2, H / 2, zz); cv = cv2
    return cv

from PIL import ImageFont
QFONT = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Montserrat-Bold.ttf") if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Montserrat-Bold.ttf")) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "LiberationSans-Bold.ttf"), 120)

def frame(f):
    for n, (a, b) in FR.items():
        if a <= f < b: break
    return {"01_hook": shot_hook, "02_locky": shot_locky, "03_brush": canvas_insert, "04_window": shot_window,
            "05_focus": shot_focus, "06_chute_low": shot_chute, "07_chute_top": shot_chute, "08_palette": palette_insert,
            "09_basement": shot_basement, "10_confused": shot_confused, "11_key": shot_key, "12_reveal": shot_reveal,
            "13_angels": shot_angels, "14_end": shot_angels}[n](f)

if __name__ == "__main__":
    for f in range(first, last + 1):
        frame(f).convert("RGB").save(os.path.join(OUT, f"f_{f:04d}.png"))
        if f % 24 == 0: print("frame", f, flush=True)
