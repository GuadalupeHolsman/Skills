"""Cartoon 2D effects drawn over the picture (before zooms, so they ride with the shot).

Each effect: (kind, t0, dur, x, y, scale). Drawn anti-aliased on an RGBA layer, then alpha-blended.
Kinds: burst (impact rays + orbiting stars), puff (snow puff), q (question mark), ex (exclamation),
note (music note rising), sparkle (twinkling 4-point star), heart (rising heart), stars (orbiting dizzy stars).
"""
import math, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
_FONT = str(HERE / "assets" / "Montserrat900.ttf")
_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE, INK, GOLD, PINK, ORANGE = (255, 255, 255), (28, 24, 52), (255, 214, 90), (255, 110, 150), (226, 87, 58)
_cache = {}


def _ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def _back(x):
    x = min(max(x, 0.0), 1.0); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _glyph(ch, size, fill, font=_FONT):
    key = (ch, size, fill, font)
    if key not in _cache:
        f = ImageFont.truetype(font, size); pad = size // 4
        bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), ch, font=f, stroke_width=size // 10)
        im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), ch, font=f, fill=fill + (255,),
                                stroke_width=size // 10, stroke_fill=INK + (255,))
        _cache[key] = np.asarray(im).astype(np.float32)
    return _cache[key]


def _paste(layer, img, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if scale <= 0.02 or alpha <= 0:
        return
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    warped = cv2.warpAffine(img, M, (layer.shape[1], layer.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4] / 255 * alpha
    layer[..., :3] = layer[..., :3] * (1 - a) + warped[..., :3] * a
    layer[..., 3:4] = np.maximum(layer[..., 3:4], a * 255)


def _star_pts(cx, cy, r, n=5, inner=0.45, rot=0.0):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = rot + math.pi * i / n - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return np.array(pts, np.int32)


def _poly(layer, pts, color, alpha, outline=True):
    over = layer.copy()
    if outline:
        cv2.polylines(over, [pts], True, INK + (255,), max(2, 6), cv2.LINE_AA)
    cv2.fillPoly(over, [pts], color + (255,), cv2.LINE_AA)
    layer[:] = layer * (1 - alpha) + over * alpha


def draw(frame, effects, t):
    """frame: BGR uint8. Returns frame with the active effects composited."""
    active = [e for e in effects if e[1] <= t <= e[1] + e[2]]
    if not active:
        return frame
    H, W = frame.shape[:2]
    layer = np.zeros((H, W, 4), np.float32)   # RGBA
    for kind, t0, dur, x, y, s in active:
        k = (t - t0) / dur
        if kind == "burst":            # impact rays, quick in, fade out
            grow = _ease_out(k / 0.18); fade = 1 - max(0, (k - 0.35) / 0.65)
            for i in range(14):
                a = i * 2 * math.pi / 14 + 0.2
                r0, r1 = s * (300 + 40 * grow), s * (300 + 190 * grow + 30 * (i % 2))
                p = np.array([[x + r0 * math.cos(a - 0.05), y + r0 * math.sin(a - 0.05)],
                              [x + r1 * math.cos(a), y + r1 * math.sin(a)],
                              [x + r0 * math.cos(a + 0.05), y + r0 * math.sin(a + 0.05)]], np.int32)
                _poly(layer, p, GOLD if i % 2 else WHITE, fade, outline=False)
        elif kind == "stars":          # dizzy stars orbiting
            fade = min(1, k / 0.15) * min(1, (1 - k) / 0.2)
            for i in range(3):
                a = 2 * math.pi * (i / 3 + t * 1.1)
                cx, cy = x + s * 150 * math.cos(a), y + s * 45 * math.sin(a)
                _poly(layer, _star_pts(cx, cy, s * 34, rot=t * 3), GOLD, fade)
        elif kind == "puff":           # snow puff: one soft white cloud billowing out along the ground
            fade = 1 - _ease_out(k)
            m = np.zeros((H, W), np.float32)
            for i in range(11):
                a = math.pi + i * math.pi / 10
                dd = s * (30 + 170 * _ease_out(k)) * (0.75 + 0.25 * ((i * 5) % 3))
                cx, cy = x + dd * math.cos(a), y + 0.22 * dd * math.sin(a) - 10 * s * k
                r = int(s * (34 + 26 * (1 - k)))
                cv2.circle(m, (int(cx), int(cy)), r, 1.0, -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 6 * s)[..., None] * fade * 0.92
            col = np.array(WHITE + (255,), np.float32)
            layer[:] = layer * (1 - m) + col * m
        elif kind in ("q", "ex"):      # question / exclamation mark pop + bob
            ch, col = ("?", WHITE) if kind == "q" else ("!", GOLD)
            g = _glyph(ch, int(120 * s), col)
            sc = _back(k / 0.12) if k < 0.12 else 1.0
            fade = min(1, (1 - k) / 0.15)
            _paste(layer, g, x, y - 10 * math.sin(t * 7), fade, sc, rot=6 * math.sin(t * 5))
        elif kind == "note":           # music note drifting up and swaying
            g = _glyph("♪", int(80 * s), WHITE, _SYM)
            fade = min(1, k / 0.15) * min(1, (1 - k) / 0.3)
            _paste(layer, g, x + 30 * s * math.sin(k * 6), y - 220 * s * k, fade, 1.0, rot=12 * math.sin(k * 5))
        elif kind == "sparkle":        # twinkling 4-point star
            tw = max(0.0, math.sin(math.pi * k)) ** 0.8
            r = s * 46 * tw
            if r > 2:
                pts = _star_pts(x, y, r, n=4, inner=0.22, rot=0.3 * k)
                _poly(layer, pts, WHITE, tw, outline=False)
        elif kind == "heart":          # heart rising
            fade = min(1, k / 0.15) * min(1, (1 - k) / 0.3)
            sc = s * (0.7 + 0.3 * _back(min(1, k / 0.2)))
            cy0 = y - 180 * s * k
            tt = np.linspace(0, 2 * math.pi, 60)
            hx = 16 * np.sin(tt) ** 3; hy = -(13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt))
            pts = np.stack([x + hx * 3 * sc, cy0 + hy * 3 * sc], 1).astype(np.int32)
            _poly(layer, pts, PINK, fade)
    a = layer[..., 3:4] / 255
    out = frame.astype(np.float32) * (1 - a) + layer[..., [2, 1, 0]] * a
    return out.clip(0, 255).astype(np.uint8)
