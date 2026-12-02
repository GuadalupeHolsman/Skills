#!/usr/bin/env python3
"""Assemble Reel 3 from the picked shots: trims, speed, Reels-safe animated text, closing card.

Writes two files: final_con_textos.mp4 (text burned in) and final_limpio.mp4 (no text, for CapCut).
Usage: python3 build_final.py <assets_dir with Nunito800.ttf, Nunito900.ttf, logo_white.png> <out_dir>
"""
import sys, math, subprocess, pathlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
T = HERE / "tomas"
ASSETS, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
W, H, FPS = 1080, 1920, 24
TEXT_Y = 250  # centre line of on-screen text, clear of the Reels top bar and of the bottom caption/UI

# (scene, file, in, out, speed, [(t0, t1, text, big)])  times of text are relative to the shot
EDIT = [
    (1, "s01_182524_0.mp4", 0.4, 1.6, 1, [(0.15, 1.2, "3 apps.", False)]),
    (1, "s01_182524_6.mp4", 0.5, 2.0, 1, [(0.0, 1.5, "3 break-in plans.", False)]),
    (1, "s01_183112_3.mp4", 0.3, 1.3, 1, [(0.0, 1.0, "0 notifications delivered.", True)]),
    (2, "s02_182753_0.mp4", 0.5, 2.5, 1, [(0.15, 2.0, "Christmas at Locky's place.", False)]),
    (3, "s03_182727_0.mp4", 1.55, 2.95, 1, [(0.15, 1.4, "Do not disturb.", False)]),
    (4, "s04_183112_0_sinmancha.mp4", 0.0, 2.42, 1, [(0.1, 2.42, "Plan A: the window.", False)]),
    (5, "s02_175446_0.mp4", 1.5, 2.5, 1, []),
    (6, "s06_184135_0.mp4", 0.6, 3.35, 1, [(0.1, 2.75, "Plan B: the chimney.", False)]),
    (7, "s07_184712_0.mp4", 1.0, 2.0, 1, []),
    (8, "s08_185119_0.mp4", 1.6, 5.04, 1.38, [(0.1, 2.5, "Plan C: the basement.", False)]),
    (9, "s09_185207_final.mp4", 0.0, 2.75, 1, [(0.1, 1.35, "What's going on here?", False),
                                               (1.35, 2.75, "We have 99+ notifications\nto deliver!", False)]),
    (10, "s10_185647_medio.mp4", 0.0, 2.5, 1, [(0.4, 2.5, "Oh. That's why.", True)]),
    (11, "s11_190048_final.mp4", 0.0, 1.5, 1, []),
    (12, "s12_190728_card.mp4", 0.0, 3.5, 1, [(0.2, 3.3, "Even the apps\ntook the night off.", False, 1330)]),
]
CLOSE_DUR = 3.2

f800 = str(ASSETS / "Nunito800.ttf"); f900 = str(ASSETS / "Nunito900.ttf")


def text_rgba(text, big=False, size=None):
    size = size or (78 if big else 66)
    font = ImageFont.truetype(f900 if big else f800, size)
    pad = 40
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = tmp.multiline_textbbox((0, 0), text, font=font, align="center", spacing=10)
    bb = [int(math.floor(bb[0])), int(math.floor(bb[1])), int(math.ceil(bb[2])), int(math.ceil(bb[3]))]
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    shadow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(shadow).multiline_text((pad - bb[0], pad - bb[1] + 4), text, font=font, fill=255,
                                          align="center", spacing=10, stroke_width=10, stroke_fill=255)
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (12, 16, 38, 0)); sh.putalpha(shadow.point(lambda v: int(v * 0.75)))
    img.alpha_composite(sh)
    ImageDraw.Draw(img).multiline_text((pad - bb[0], pad - bb[1]), text, font=font, fill=(255, 255, 255, 255),
                                       align="center", spacing=10, stroke_width=3, stroke_fill=(20, 24, 50, 255))
    return np.asarray(img).astype(np.float32)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def overlay(frame, rgba, cx, cy, alpha):
    if alpha <= 0:
        return frame
    h, w = rgba.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x0 + w), min(H, y0 + h)
    sub = rgba[ys - y0:ye - y0, xs - x0:xe - x0]
    a = sub[..., 3:4] / 255 * alpha
    region = frame[ys:ye, xs:xe].astype(np.float32)
    frame[ys:ye, xs:xe] = (region * (1 - a) + sub[..., [2, 1, 0]] * a).astype(np.uint8)  # rgba -> bgr
    return frame


def read_frames(path):
    cap = cv2.VideoCapture(str(path)); fps = cap.get(cv2.CAP_PROP_FPS); fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if f.shape[1] != W or f.shape[0] != H:
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
        fr.append(f)
    return fr, fps


def writer(path):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                             "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high",
                             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                             str(path)], stdin=subprocess.PIPE)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wt, wc = writer(OUT / "final_con_textos.mp4"), writer(OUT / "final_limpio.mp4")
    t_global, last = 0.0, None
    for scene, name, a, b, speed, texts in EDIT:
        frames, sfps = read_frames(T / name)
        dur = (b - a) / speed
        rendered = [(t0, t1, text_rgba(tx, big), (r[0] if r else TEXT_Y)) for t0, t1, tx, big, *r in texts]
        n = int(round(dur * FPS))
        for k in range(n):
            t = k / FPS
            idx = min(len(frames) - 1, int(round((a + t * speed) * sfps)))
            f = frames[idx].copy()
            wc.stdin.write(f.tobytes())
            for t0, t1, img, ty in rendered:
                fade_in, fade_out = ease((t - t0) / 0.22), ease((t1 - t) / 0.18)
                al = min(fade_in, fade_out) if t0 <= t <= t1 else 0
                f = overlay(f, img, W / 2, ty + 14 * (1 - fade_in), al)
            wt.stdin.write(f.tobytes())
            last = frames[idx]
        t_global += n / FPS
        print(f"scene {scene:2d} {name:32s} {n / FPS:5.2f}s  ends {t_global:5.2f}s")

    # Scene 13: last frame of 12, darkened and blurred, with the closing line and the logo
    base = last.astype(np.float32)
    blurred = cv2.GaussianBlur(last, (0, 0), 14).astype(np.float32) * 0.42
    l1, l2 = text_rgba("This Christmas,", size=74), text_rgba("be present.", big=True, size=96)
    l3 = text_rgba("Build a better day.", size=56)
    logo = Image.open(ASSETS / "logo_white.png").convert("RGBA")
    lw = 560; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    logo = np.asarray(logo).astype(np.float32)
    n = int(CLOSE_DUR * FPS)
    for k in range(n):
        t = k / FPS
        m = ease(t / 0.6)
        f = (base * (1 - m) + blurred * m).clip(0, 255).astype(np.uint8)
        wc.stdin.write(f.tobytes())
        g = f.copy()
        for t0, img, y in ((0.45, l1, 760), (0.85, l2, 870), (1.45, logo, 1060), (1.9, l3, 1210)):
            al = ease((t - t0) / 0.35)
            g = overlay(g, img, W / 2, y + 16 * (1 - al), al)
        wt.stdin.write(g.tobytes())
    t_global += CLOSE_DUR
    print(f"scene 13 cierre                           {CLOSE_DUR:5.2f}s  ends {t_global:5.2f}s")
    for p in (wt, wc):
        p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
