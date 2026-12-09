import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
from PIL import Image
from post import bloom, grain, vignette, encoder
import json
T = json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel", "timing.js")).read().split("window.TIMING=", 1)[1].strip().rstrip(";"))
FR, OUT, AUDIO = sys.argv[1:4]
enc = encoder(OUT, 30, AUDIO)
for k in range(round(T["DUR"] * 30)):
    t = k / 30
    im = Image.open(f"{FR}/f_{k:04d}.png").convert("RGB")
    warm = min(1, max(0, (t - T["GOOD"]) / 0.8)) if t < T["END"] else 0.3
    im = bloom(im, thresh=0.74, strength=0.4, radius=30, tint=(0.85 + 0.15 * warm, 0.9 - 0.08 * warm, 1.0 - 0.4 * warm))
    ca = 0
    for t0, amp in ((T["SLAM"], 6), (T["OMG"], 8), (T["DROP"], 7)):   # soft: the titles must stay readable on the hits
        if t0 <= t < t0 + 0.3: ca = max(ca, amp * (1 - (t - t0) / 0.3))
    if ca >= 1:
        a = np.asarray(im).copy(); c = int(ca)
        a[..., 0] = np.roll(a[..., 0], c, axis=1); a[..., 2] = np.roll(a[..., 2], -c, axis=1); im = Image.fromarray(a)
    for t0, fl in ((T["SLAM"], (0.2, 0.08, 0.0)), (T["DROP"], (0.3, 0.12, 0.04))):
        f = k - round(t0 * 30)
        if 0 <= f <= 2: im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), fl[f])
    enc.stdin.write(grain(vignette(im, 0.28), k, 3.0).tobytes())
enc.stdin.close(); enc.wait(); print("wrote", OUT)
