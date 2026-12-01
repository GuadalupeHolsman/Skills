"""Drawn-film finish for the 2D look: paper grain + fibres, soft paint bleed, gentle vignette.
python3 paper_look.py IN.png OUT.jpg [cel|gouache]"""
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; style = sys.argv[3] if len(sys.argv) > 3 else "cel"
im = Image.open(src).convert("RGB"); W, H = im.size
rng = np.random.default_rng(11)
def noise(scale, blur):
    n = Image.fromarray((rng.random((max(2, H // scale), max(2, W // scale))) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return np.asarray(n.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255 - 0.5
a = np.asarray(im).astype(np.float32)
if style == "crayon":
    # coloured-pencil hatching: diagonal streak noise modulating the colour
    st = Image.fromarray((rng.random((H, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).rotate(30, resample=Image.BILINEAR, expand=False)
    s_ = np.asarray(st.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255 - 0.5
    a = a * (1 + 0.22 * s_)[..., None] + 18 * np.clip(s_, 0, None)[..., None]
if style == "gouache":
    # paint bleed: posterize-ish smoothing, then wobble the colours with low-frequency noise
    a = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.ModeFilter(5))).astype(np.float32)
    a *= (1 + 0.10 * noise(40, 3))[..., None]
grain = noise(1, 0.6) * (10 if style in ("gouache", "crayon") else 5) + noise(3, 1.0) * (8 if style == "gouache" else 3)
fib = noise(2, 0.3); fib = np.where(np.abs(fib) > 0.46, fib * 30, 0)
a = a + (grain + fib)[..., None]
paper = np.array([248, 242, 228], np.float32) if style in ("gouache", "crayon") else np.array([252, 250, 244], np.float32)
a = a * 0.94 + paper * 0.06 * (a / 255)
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
a *= (1 - 0.12 * np.clip(r - 0.6, 0, 1))[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst, quality=92)
