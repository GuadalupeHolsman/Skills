"""Shared post-production for the loomlock reels: text cards, snow, grain, bloom, vignette, audio synth.
Pure Python (numpy + Pillow); the result is piped to ffmpeg."""
import math, random, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
W, H = 1080, 1920
SAFE = dict(x0=65, x1=940, y0=250, y1=1350)      # clear of the Reels caption and buttons

def font(size, weight="ExtraBold"):
    return ImageFont.truetype(os.path.join(FONTS, f"Montserrat-{weight}.ttf"), size)

def hexrgb(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_back(t, s=1.9):
    t = clamp(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3

# ---------------------------------------------------------------- text
def wrap(text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def text_block(text, size, color, maxw=SAFE["x1"] - SAFE["x0"], weight="ExtraBold", shadow=True, line_gap=1.12, align="center"):
    """RGBA image of wrapped text with a soft drop shadow."""
    f = font(size, weight); lines = wrap(text, f, maxw)
    lh = int(size * line_gap); w = int(max(f.getlength(l) for l in lines)) + 40; h = lh * len(lines) + 40
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - f.getlength(l)) / 2 if align == "center" else 20
        d.text((x, 20 + i * lh), l, font=f, fill=color)
    if shadow:
        sh = Image.new("RGBA", im.size); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
        out = Image.new("RGBA", (w + 12, h + 12)); out.alpha_composite(sh, (8, 10)); out.alpha_composite(im, (0, 0)); return out
    return im

def paper_card(text, size=58, fg="#14121F", bg="#F4F1EA", pad=(44, 30), tilt=-3.0, edge="#C9A57A", tape=True, seed=0):
    """A hand-cut paper sign: cream card, cardboard edge, a strip of tape, slight tilt."""
    rnd = random.Random(seed)
    f = font(size); lines = wrap(text, f, 760)
    lh = int(size * 1.15); tw = int(max(f.getlength(l) for l in lines)); th = lh * len(lines)
    cw, ch = tw + 2 * pad[0], th + 2 * pad[1]
    card = Image.new("RGBA", (cw + 40, ch + 60)); d = ImageDraw.Draw(card)
    # wobbly cut outline
    pts = []
    for (x, y) in ((0, 0), (cw, 0), (cw, ch), (0, ch)):
        pts.append((20 + x + rnd.uniform(-4, 4), 30 + y + rnd.uniform(-4, 4)))
    d.polygon([(x + 5, y + 7) for x, y in pts], fill=hexrgb(edge))
    d.polygon(pts, fill=hexrgb(bg))
    # paper fibre noise
    n = (np.random.default_rng(seed).normal(0, 6, (card.size[1], card.size[0]))).astype(np.int16)
    arr = np.array(card).astype(np.int16); m = arr[..., 3] > 0
    for c in range(3): arr[..., c][m] = np.clip(arr[..., c][m] + n[m], 0, 255)
    card = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(card)
    for i, l in enumerate(lines):
        d.text((20 + (cw - f.getlength(l)) / 2, 30 + pad[1] + i * lh - size * 0.08), l, font=f, fill=hexrgb(fg))
    if tape:
        tp = Image.new("RGBA", (120, 34), (255, 245, 210, 150)); tp = tp.rotate(rnd.uniform(-8, 8), expand=True)
        card.alpha_composite(tp, (int(cw / 2 + 20 - tp.width / 2), 8))
    card = card.rotate(tilt, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size); sh.putalpha(card.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.5)))
    out = Image.new("RGBA", (card.width + 20, card.height + 24)); out.alpha_composite(sh, (10, 18)); out.alpha_composite(card, (0, 0))
    return out

def bubble(text, size=50, fg="#14121F", bg="#FFFFFF", tail="left", seed=0):
    """Paper speech bubble."""
    f = font(size); lines = wrap(text, f, 640)
    lh = int(size * 1.15); tw = int(max(f.getlength(l) for l in lines)); th = lh * len(lines)
    cw, ch = tw + 80, th + 56
    im = Image.new("RGBA", (cw + 40, ch + 90)); d = ImageDraw.Draw(im)
    tx = 70 if tail == "left" else cw - 50
    d.rounded_rectangle((20 + 5, 20 + 7, 20 + cw + 5, 20 + ch + 7), 40, fill=hexrgb("#C9A57A"))
    d.polygon([(tx + 5, 20 + ch - 5 + 7), (tx + 60 + 5, 20 + ch - 5 + 7), (tx - 10 + 5, 20 + ch + 60 + 7)], fill=hexrgb("#C9A57A"))
    d.rounded_rectangle((20, 20, 20 + cw, 20 + ch), 40, fill=hexrgb(bg))
    d.polygon([(tx, 20 + ch - 5), (tx + 60, 20 + ch - 5), (tx - 10, 20 + ch + 60)], fill=hexrgb(bg))
    for i, l in enumerate(lines):
        d.text((20 + (cw - f.getlength(l)) / 2, 20 + 28 + i * lh - size * 0.08), l, font=f, fill=hexrgb(fg))
    return im

def place(frame, layer, cx, cy, t_in, t, t_out=None, mode="pop", fade_out=0.18):
    """Composite layer centred at (cx, cy) with an overshoot pop-in and a quick fade-out."""
    if t < t_in or (t_out is not None and t > t_out + fade_out): return
    k = (t - t_in) / 0.32
    if mode == "pop":
        s = 0.35 + 0.65 * ease_out_back(k); a = clamp(k * 3)
    elif mode == "drop":
        s = 1.0; a = clamp(k * 3); cy = cy - 120 * (1 - ease_out_back(k, 1.4))
    else:
        s = 1.0; a = clamp(k * 2)
    if t_out is not None and t > t_out: a *= 1 - clamp((t - t_out) / fade_out)
    if a <= 0: return
    L = layer if abs(s - 1) < 1e-3 else layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.BICUBIC)
    if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    frame.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def words_in(frame, text, size, color, cx, y, t_in, t, step=0.12, t_out=None, maxw=900):
    """Word-by-word pop-in, centred lines."""
    f = font(size); lines = wrap(text, f, maxw); k = 0; lh = int(size * 1.15)
    for li, l in enumerate(lines):
        ws = l.split(); total = f.getlength(l); x = cx - total / 2
        for w in ws:
            img = text_block(w, size, color, maxw=2000)
            place(frame, img, x + f.getlength(w) / 2, y + li * lh, t_in + k * step, t, t_out)
            x += f.getlength(w + " "); k += 1

# ---------------------------------------------------------------- look
class Snow:
    def __init__(self, n=160, seed=3):
        r = random.Random(seed); self.f = []
        for _ in range(n):
            z = r.random()                      # 0 far .. 1 near
            self.f.append(dict(x=r.uniform(0, W), y=r.uniform(0, H), v=60 + 240 * z, s=2 + 14 * z ** 2, dr=r.uniform(0, 6.28), a=0.55 + 0.45 * z, z=z))
    def layer(self, t):
        far = Image.new("RGBA", (W, H)); near = Image.new("RGBA", (W, H))
        df, dn = ImageDraw.Draw(far), ImageDraw.Draw(near)
        for p in self.f:
            y = (p["y"] + p["v"] * t) % (H + 40) - 20; x = (p["x"] + 25 * math.sin(p["dr"] + t * 0.9)) % W
            d = dn if p["z"] > 0.75 else df; r = p["s"]
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 240, int(255 * p["a"])))
        far = far.filter(ImageFilter.GaussianBlur(1.2)); near = near.filter(ImageFilter.GaussianBlur(6))
        far.alpha_composite(near); return far

def bloom(img, thresh=0.78, strength=0.45, radius=28, tint=(1.0, 0.85, 0.6)):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    m = np.clip((lum - thresh) / (1 - thresh), 0, 1)[..., None] * a
    small = Image.fromarray((m * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius / 4))
    g = np.asarray(small.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 * np.array(tint, np.float32)
    return Image.fromarray((np.clip(a + strength * g, 0, 1) * 255).astype(np.uint8))

_VIG = None
def vignette(img, amount=0.28):
    global _VIG
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.41
        _VIG = (1 - amount * np.clip(r, 0, 1) ** 2)[..., None].astype(np.float32)
    a = np.asarray(img.convert("RGB")).astype(np.float32) * _VIG
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def grain(img, seed, amount=7.0):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (H // 2, W // 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((W, H), Image.BILINEAR))[..., None]
    a = np.asarray(img.convert("RGB")).astype(np.float32) + n
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def scrim(img, color="#14121F", alpha=0.55, top=0.0, bottom=1.0):
    a = np.asarray(img.convert("RGB")).astype(np.float32); c = np.array(hexrgb(color)[:3], np.float32)
    return Image.fromarray((a * (1 - alpha) + c * alpha).astype(np.uint8))

# ---------------------------------------------------------------- encode
def encoder(path, fps=30, audio=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio: cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)

# ---------------------------------------------------------------- audio synth (original, royalty-free)
SR = 44100
def env_exp(n, decay): return np.exp(-np.arange(n) / (decay * SR))
def tone(freq, dur, kind="bell", vol=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "bell":       # glockenspiel: inharmonic partials, fast decay
        y = sum(a * np.sin(2 * np.pi * freq * p * t) * env_exp(n, d) for p, a, d in ((1, 1, 0.5), (2.76, 0.4, 0.18), (5.4, 0.2, 0.08)))
    elif kind == "pluck":    # pizzicato: Karplus-Strong
        N = int(SR / freq); buf = np.random.default_rng(int(freq)).uniform(-1, 1, N); y = np.zeros(n)
        for i in range(n):
            y[i] = buf[i % N]; buf[i % N] = 0.5 * (buf[i % N] + buf[(i + 1) % N]) * 0.996
    elif kind == "marimba":
        y = (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 4 * t) * env_exp(n, 0.05)) * env_exp(n, 0.35)
    elif kind == "pad":
        y = sum(np.sin(2 * np.pi * freq * m * t + m) for m in (1, 1.003, 0.997, 2)) / 4 * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6)
    else:
        y = np.sin(2 * np.pi * freq * t) * env_exp(n, 0.3)
    return vol * y * np.minimum(1, (n - np.arange(n)) / 200)
def boing(dur=0.45, f0=180, f1=520, vol=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 9)) + 40 * np.sin(2 * np.pi * 22 * t) * np.exp(-t * 4)
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.16)
def pop(vol=0.5):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return vol * np.sin(2 * np.pi * np.cumsum(900 - 6000 * t) / SR) * env_exp(n, 0.015)
def whoosh(dur=0.7, vol=0.35):
    n = int(dur * SR); x = np.random.default_rng(5).normal(0, 1, n)
    y = np.convolve(x, np.ones(40) / 40, "same"); e = np.sin(np.pi * np.arange(n) / n) ** 2
    return vol * y * e / np.abs(y).max()
def shaker(dur=0.06, vol=0.12):
    n = int(dur * SR); return vol * np.random.default_rng(int(dur * 1e4)).normal(0, 1, n) * env_exp(n, 0.012)
def thump(vol=0.7):
    n = int(0.25 * SR); t = np.arange(n) / SR
    return vol * np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 18) + 45) / SR) * env_exp(n, 0.08)
def mix(track, clip, at):
    i = int(at * SR); j = min(len(track), i + len(clip))
    if i < len(track): track[i:j] += clip[: j - i]
def write_wav(path, y):
    y = y / max(1e-6, np.abs(y).max()) * 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
NOTE = {n: 440 * 2 ** ((i - 9) / 12 + o - 4) for o in range(3, 7) for i, n0 in enumerate("C C# D D# E F F# G G# A A# B".split()) for n in [f"{n0}{o}"]}
