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
# (scene, video file, in, out, speed, texts, (audio source, audio in))  - whole takes, original audio
O = "originales/"
EDIT = [
    (1, O + "182524.mp4", 0.0, 4.21, 1, [(0.3, 4.0, "3 apps.", False)], (O + "182524.mp4", 0.0)),
    (1, O + "182524.mp4", 6.96, 10.04, 1, [(0.0, 3.0, "3 break-in plans.", False, 1560)], (O + "182524.mp4", 6.96)),
    (1, O + "183112.mp4", 3.04, 5.04, 1, [(0.0, 2.0, "0 notifications delivered.", True)], (O + "183112.mp4", 3.04)),
    (2, O + "182753.mp4", 0.0, 5.04, 1, [(0.4, 4.6, "Christmas at Locky's place.", False)], (O + "182753.mp4", 0.0)),
    (3, O + "182727.mp4", 0.0, 3.0, 1, [(0.4, 2.8, "Do not disturb.", False)], (O + "182727.mp4", 0.0)),
    (4, "tomas/s04_183112_0_sinmancha.mp4", 0.0, 2.42, 1, [(0.1, 2.42, "Plan A: the window.", False)], (O + "183112.mp4", 0.0)),
    (5, O + "175446.mp4", 0.0, 5.04, 1, [], (O + "175446.mp4", 0.0)),
    (6, O + "184135.mp4", 0.0, 4.4, 1, [(0.3, 4.2, "Plan B: the chimney.", False)], (O + "184135.mp4", 0.0)),
    (7, O + "184712.mp4", 0.0, 5.04, 1, [], (O + "184712.mp4", 0.0)),
    (8, O + "185119.mp4", 0.0, 5.04, 1, [(0.3, 4.8, "Plan C: the basement.", False)], (O + "185119.mp4", 0.0)),
    (9, O + "185207.mp4", 6.8, 10.04, 1, [(0.15, 1.55, "What's going on here?", False),
                                          (1.55, 3.24, "We have 99+ notifications\nto deliver!", False)], (O + "185207.mp4", 6.8)),
    (10, O + "185647.mp4", 0.0, 10.04, 1, [(2.0, 9.6, "Oh. That's why.", True, 1250)], (O + "185647.mp4", 0.0)),
    (11, O + "190048.mp4", 0.0, 10.04, 1, [], (O + "190048.mp4", 0.0)),
    (12, "tomas/s12_190728_card_full.mp4", 0.0, 6.04, 1, [(1.0, 5.8, "Even the apps\ntook the night off.", False, 1330)], (O + "190728.mp4", 0.0)),
]
CLOSE_DUR = 3.6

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
                             "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high",
                             "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                             str(path)], stdin=subprocess.PIPE)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wt, wc = writer(OUT / "_v_textos.mp4"), writer(OUT / "_v_limpio.mp4")
    t_global, last, audio = 0.0, None, []
    for scene, name, a, b, speed, texts, (asrc, ain) in EDIT:
        frames, sfps = read_frames(HERE / name)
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
        audio.append((asrc, ain, n / FPS))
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
    # original audio of every take, back to back, with tiny fades at the cuts; silence-ish tail on the close
    ins, ch = [], []
    for i, (src, ain, d) in enumerate(audio):
        ins += ["-i", str(HERE / src)]
        ch.append(f"[{i}:a]atrim={ain:.3f}:{ain + d:.3f},asetpts=N/SR/TB,aresample=48000,aformat=channel_layouts=stereo,"
                  f"apad=whole_dur={d:.4f},atrim=0:{d:.4f},afade=t=in:d=0.03,afade=t=out:st={max(0, d - 0.06):.3f}:d=0.06[a{i}]")
    k = len(audio)
    ins += ["-f", "lavfi", "-t", f"{CLOSE_DUR:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    ch.append("".join(f"[a{i}]" for i in range(k)) + f"[{k}:a]concat=n={k + 1}:v=0:a=1,loudnorm=I=-15:TP=-1.5:LRA=11,volume=3.5dB,alimiter=limit=0.89[out]")
    wav = OUT / "_audio.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(ch), "-map", "[out]",
                    "-ar", "48000", str(wav)], check=True)
    for v, final in (("_v_textos.mp4", "reel3_con_textos.mp4"), ("_v_limpio.mp4", "reel3_limpio.mp4")):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(OUT / v), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                        str(OUT / final)], check=True)
        (OUT / v).unlink()
    wav.unlink()


if __name__ == "__main__":
    main()
