#!/usr/bin/env python3
"""Scene 6 (Gemini take): upscale the usable 0-2.4 s and float the orange card behind the action, small, glowing.
Usage: python3 card_float.py <in.mp4> <out.mp4> [t_end]"""
import sys, math, subprocess, pathlib, numpy as np, cv2
HERE = pathlib.Path(__file__).resolve().parent
CARD = cv2.imread(str(HERE / "assets" / "card_clean.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
W, H = 1080, 1920
CX, CY, CW = 235, 650, 210          # card centre and width: left of the apex, just above the dome's curve
src, dst = sys.argv[1], sys.argv[2]; T1 = float(sys.argv[3]) if len(sys.argv) > 3 else 2.4
cap = cv2.VideoCapture(src); fps = cap.get(5)
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                      "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
ch, cw = CARD.shape[:2]; s = CW / cw; i = 0
while True:
    ok, f = cap.read()
    t = i / fps; i += 1
    if not ok or t > T1:
        break
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    bob = 6 * math.sin(t * 2 * math.pi * 0.6); ang = 2.0 * math.sin(t * 2 * math.pi * 0.45)
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), ang, s); M[0, 2] += CX - cw / 2; M[1, 2] += CY + bob - ch / 2
    wc = cv2.warpAffine(CARD, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = wc[..., 3:4] / 255
    glow = np.clip(cv2.GaussianBlur(wc[..., 3], (0, 0), 22) / 255 * 1.6, 0, 1)
    pulse = 0.75 + 0.25 * math.sin(t * 2 * math.pi * 0.8)
    g = (glow * 0.8 * pulse)[..., None]
    f = f * (1 - g) + np.array([90, 190, 255], np.float32) * g
    yy, xx = np.ogrid[0:H, 0:W]                                     # warm light pooling on the glass below it
    spot = (np.exp(-(((xx - CX) / 150.0) ** 2 + ((yy - (CY + 95)) / 26.0) ** 2)) * 0.45 * pulse)[..., None]
    f = f * (1 - spot) + np.array([120, 210, 255], np.float32) * spot
    f = f * (1 - a) + wc[..., :3] * a
    p.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("frames", i - 1, "->", dst)
