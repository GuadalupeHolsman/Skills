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
    # clean look: only the phone on black; a soft neutral bloom on the screen, no flashes, no colour fringing
    im = bloom(im, thresh=0.78, strength=0.25, radius=24, tint=(1.0, 1.0, 1.0))
    enc.stdin.write(grain(im, k, 2.0).tobytes())
enc.stdin.close(); enc.wait(); print("wrote", OUT)
