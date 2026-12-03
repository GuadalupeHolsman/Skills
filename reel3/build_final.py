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
    (1, "tomas/s01a_card.mp4", 0.0, 4.20, 1, [(0.3, 2.05, "3 apps.", False), (2.15, 4.2, "3 break-in plans.", False)], (O + "182524.mp4", 0.0)),
    (1, O + "183112.mp4", 3.04, 5.04, 1, [(0.0, 2.0, {"kind": "emph", "parts": [("0", True), (" notifications delivered.", False)]}, True)], (O + "183112.mp4", 3.04)),
    (2, O + "182753.mp4", 0.0, 5.04, 1, [(0.4, 4.6, "Christmas at Locky's place.", False)], (O + "182753.mp4", 0.0)),
    (3, "tomas/s03_cartel.mp4", 0.0, 3.0, 1, [], (O + "182727.mp4", 0.0)),
    (4, "tomas/s04_183112_0_sinmancha.mp4", 0.0, 2.42, 1, [(0.1, 2.42, {"kind": "plan", "label": "PLAN A", "main": "the window."}, False)], (O + "183112.mp4", 0.0)),
    (5, O + "175446.mp4", 0.0, 5.04, 1, [], (O + "175446.mp4", 0.0)),
    (6, O + "184135.mp4", 0.0, 4.04, 1, [(0.3, 3.95, {"kind": "plan", "label": "PLAN B", "main": "the chimney."}, False)], (O + "184135.mp4", 0.0)),
    (7, O + "184712.mp4", 0.0, 5.04, 1, [], (O + "184712.mp4", 0.0)),
    (8, O + "185119.mp4", 0.0, 5.04, 1, [(0.3, 4.8, {"kind": "plan", "label": "PLAN C", "main": "the basement."}, False)], (O + "185119.mp4", 0.0)),
    (9, O + "185207.mp4", 6.8, 10.04, 1, [(0.15, 1.55, "What's going on here?", False, 480),
                                          (1.55, 3.24, "We have 99+ notifications\nto deliver!", False, 480)], (O + "185207.mp4", 6.8)),
    (10, "tomas/s10_card.mp4", 0.0, 10.04, 1.35, [(1.5, 7.2, "Oh. That's why.", True, 1250)], (O + "185647.mp4", 0.0)),
    (11, O + "190048.mp4", 0.0, 10.04, 1.2, [], (O + "190048.mp4", 0.0)),
    (12, "tomas/s12_190728_card_full.mp4", 0.0, 6.04, 1, [(1.0, 5.8, "Even the apps\ntook the night off.", False, 1330)], (O + "190728.mp4", 0.0)),
]
CLOSE_DUR = 3.6

f800 = str(ASSETS / "Montserrat800.ttf"); f900 = str(ASSETS / "Montserrat900.ttf")
MAXW = 940   # widest a text line may be (Reels side margins)


def text_rgba(text, big=False, size=None):
    size = size or (72 if big else 58)
    font = ImageFont.truetype(f900 if big else f800, size)
    _m = ImageDraw.Draw(Image.new("L", (1, 1)))
    while _m.multiline_textbbox((0, 0), text, font=font, spacing=10)[2] > MAXW and size > 30:
        size -= 2; font = ImageFont.truetype(f900 if big else f800, size)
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


ACCENT = (226, 87, 58)   # the card's orange (RGB)

# per-shot effects, by index in EDIT: zoom keyframes (t_out, scale, cx, cy), shake windows, dip in/out
FX = {
    2: {"zoom": [(0, 1.0, 560, 900), (5.04, 1.04, 560, 900)]},
    4: {"zoom": [(0, 1.0, 540, 820), (1.80, 1.0, 540, 820), (1.88, 1.13, 540, 820), (2.42, 1.09, 540, 820)],
        "shake": [(1.84, 2.02, 9)]},
    5: {"zoom": [(0, 1.0, 560, 820), (5.04, 1.08, 560, 820)]},
    7: {"zoom": [(0, 1.0, 540, 1000), (5.04, 1.06, 540, 1000)]},
    8: {"zoom": [(0, 1.0, 540, 1150), (3.46, 1.0, 540, 1150), (3.54, 1.09, 540, 1150), (5.04, 1.11, 540, 1150)],
        "shake": [(3.48, 3.64, 7)]},
    9: {"out": ("glow", 0.22)},
    10: {"in": ("glow", 0.40)},
    11: {"zoom": [(0, 1.0, 540, 1000), (8.4, 1.05, 540, 1000)], "out": ("black", 0.18)},
    12: {"in": ("black", 0.28)},
}


sys.path.insert(0, str(HERE)); import fx2d
# cartoon 2D effects per shot index: (kind, t0, dur, x, y, scale) in the shot's own time, frame-0 pixel coords
FX2D = {
    4: [("burst", 1.84, 0.50, 520, 700, 1.0), ("stars", 1.98, 0.44, 520, 430, 1.0)],
    5: [("note", 0.4, 1.6, 760, 520, 1.0), ("note", 1.5, 1.6, 830, 560, 0.85), ("note", 2.6, 1.6, 740, 500, 1.0),
        ("note", 3.5, 1.5, 810, 540, 0.8)],
    6: [("puff", 3.08, 0.60, 410, 1400, 1.1)],
    8: [("burst", 3.48, 0.45, 430, 1000, 0.85), ("puff", 3.48, 0.60, 430, 800, 1.2)],
    9: [("q", 0.15, 1.35, 130, 740, 1.0), ("q", 0.35, 1.15, 560, 690, 1.1), ("q", 0.55, 0.95, 930, 740, 1.0),
        ("ex", 1.60, 1.60, 130, 740, 1.0), ("ex", 1.66, 1.54, 560, 690, 1.1), ("ex", 1.72, 1.48, 930, 740, 1.0)],
    10: [("sparkle", 0.9 + 0.55 * i, 0.7, x, y, 1.0) for i, (x, y) in enumerate(
        [(180, 360), (920, 330), (960, 640), (140, 700), (560, 250), (820, 860), (250, 880), (700, 300), (990, 470), (110, 520)])],
    11: [("sparkle", 5.0, 0.7, 440, 760, 1.1), ("heart", 5.1, 1.5, 560, 640, 0.9), ("sparkle", 5.35, 0.7, 250, 700, 0.9)],
    12: [("heart", 0.6, 1.6, 520, 820, 1.2), ("heart", 1.2, 1.6, 240, 840, 1.0), ("heart", 1.7, 1.6, 820, 840, 1.0),
         ("note", 0.9, 1.6, 380, 820, 0.8), ("note", 2.0, 1.6, 680, 820, 0.8)],
}


def apply_fx(f, fx, t, dur):
    if not fx:
        return f
    z = fx.get("zoom")
    if z:
        ts = [k[0] for k in z]
        sc = np.interp(t, ts, [k[1] for k in z]); cx = np.interp(t, ts, [k[2] for k in z]); cy = np.interp(t, ts, [k[3] for k in z])
        dx = dy = 0.0
        for a0, a1, amp in fx.get("shake", []):
            if a0 <= t <= a1:
                dx, dy = amp * np.sin(t * 97.0), amp * np.cos(t * 83.0)
        M = np.float32([[sc, 0, (1 - sc) * cx + dx], [0, sc, (1 - sc) * cy + dy]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for side in ("in", "out"):
        if side in fx:
            kind, d = fx[side]
            k = (1 - t / d) if side == "in" else (1 - (dur - t) / d)
            k = float(np.clip(k, 0, 1)) ** 1.5
            if k > 0:
                col = np.array([170, 225, 255], np.float32) if kind == "glow" else np.zeros(3, np.float32)
                amt = k * (0.85 if kind == "glow" else 1.0)
                f = (f.astype(np.float32) * (1 - amt) + col * amt).clip(0, 255).astype(np.uint8)
    return f


def back_ease(x):
    x = min(max(x, 0.0), 1.0); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def rich_rgba(spec, big=False):
    """Text kinds: plain string, plan (orange pill label + main line), emph (accent parts), bubble (speech bubble)."""
    if isinstance(spec, str):
        return text_rgba(spec, big)
    kind = spec["kind"]
    if kind == "plan":
        lab = ImageFont.truetype(f900, 38); main = text_rgba(spec["main"], False, size=64)
        tmp = ImageDraw.Draw(Image.new("L", (1, 1))); bb = [int(round(v)) for v in tmp.textbbox((0, 0), spec["label"], font=lab)]
        pw, ph = bb[2] - bb[0] + 44, bb[3] - bb[1] + 26
        pill = Image.new("RGBA", (pw + 20, ph + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(pill)
        d.rounded_rectangle((10, 12, 10 + pw, 12 + ph), radius=ph // 2, fill=(20, 16, 40, 90))
        d.rounded_rectangle((10, 8, 10 + pw, 8 + ph), radius=ph // 2, fill=ACCENT + (255,))
        d.text((10 + 22 - bb[0], 8 + 13 - bb[1]), spec["label"], font=lab, fill=(255, 255, 255, 255))
        pill = np.asarray(pill).astype(np.float32)
        w = max(pill.shape[1], main.shape[1]); h = pill.shape[0] + main.shape[0] - 26
        out = np.zeros((h, w, 4), np.float32)
        def put(img, y):
            x = (w - img.shape[1]) // 2; sub = out[y:y + img.shape[0], x:x + img.shape[1]]
            a = img[..., 3:4] / 255; sub[..., :3] = sub[..., :3] * (1 - a) + img[..., :3] * a; sub[..., 3:4] = np.maximum(sub[..., 3:4], img[..., 3:4])
        put(main, pill.shape[0] - 26); put(pill, 0)
        return out
    if kind == "emph":
        size = 66; font = ImageFont.truetype(f900, size); pad = 40
        tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
        while sum(tmp.textlength(t, font=font) for t, _ in spec["parts"]) > MAXW and size > 30:
            size -= 2; font = ImageFont.truetype(f900, size)
        widths = [tmp.textlength(t, font=font) for t, _ in spec["parts"]]
        bb = [int(round(v)) for v in tmp.textbbox((0, 0), "".join(t for t, _ in spec["parts"]), font=font)]
        w, h = int(sum(widths)) + 2 * pad, bb[3] - bb[1] + 2 * pad
        sh = Image.new("L", (w, h), 0); dd = ImageDraw.Draw(sh); x = pad
        for (t, _), tw in zip(spec["parts"], widths):
            dd.text((x, pad - bb[1] + 4), t, font=font, fill=255, stroke_width=10, stroke_fill=255); x += tw
        sh = sh.filter(ImageFilter.GaussianBlur(9))
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); shade = Image.new("RGBA", (w, h), (12, 16, 38, 0))
        shade.putalpha(sh.point(lambda v: int(v * 0.75))); img.alpha_composite(shade)
        d = ImageDraw.Draw(img); x = pad
        for (t, acc), tw in zip(spec["parts"], widths):
            d.text((x, pad - bb[1]), t, font=font, fill=(ACCENT if acc else (255, 255, 255)) + (255,),
                   stroke_width=3, stroke_fill=(20, 24, 50, 255)); x += tw
        return np.asarray(img).astype(np.float32)
    if kind == "bubble":
        font = ImageFont.truetype(f800, 56); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
        bb = [int(round(v)) for v in tmp.multiline_textbbox((0, 0), spec["text"], font=font, align="center", spacing=8)]
        tw, th = bb[2] - bb[0], bb[3] - bb[1]; px, py, tail = 44, 30, 34
        w, h = tw + 2 * px + 24, th + 2 * py + tail + 24
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.rounded_rectangle((12, 18, w - 12, h - tail - 6), radius=40, fill=(10, 14, 40, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        d.rounded_rectangle((12, 12, w - 12, h - tail - 12), radius=40, fill=(255, 255, 255, 255))
        cx = w // 2; d.polygon([(cx - 26, h - tail - 14), (cx + 26, h - tail - 14), (cx + 4, h - 10)], fill=(255, 255, 255, 255))
        d.multiline_text((12 + px - bb[0], 12 + py - bb[1]), spec["text"], font=font, fill=(28, 30, 52, 255),
                         align="center", spacing=8)
        return np.asarray(img).astype(np.float32)
    raise ValueError(kind)


def pop(img, k):
    """Scale-in with a soft overshoot (cartoon pop)."""
    sc = 0.82 + 0.18 * back_ease(k)
    if abs(sc - 1) < 1e-3:
        return img
    h, w = img.shape[:2]
    return cv2.resize(img, (max(2, int(w * sc)), max(2, int(h * sc))), interpolation=cv2.INTER_LINEAR)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wt, wc = writer(OUT / "_v_textos.mp4"), writer(OUT / "_v_limpio.mp4")
    t_global, last, audio = 0.0, None, []
    for si, (scene, name, a, b, speed, texts, (asrc, ain)) in enumerate(EDIT):
        frames, sfps = read_frames(HERE / name)
        dur = (b - a) / speed
        rendered = [(t0, t1, rich_rgba(tx, big), (r[0] if r else TEXT_Y)) for t0, t1, tx, big, *r in texts]
        n = int(round(dur * FPS))
        for k in range(n):
            t = k / FPS
            idx = min(len(frames) - 1, int(round((a + t * speed) * sfps)))
            f = apply_fx(fx2d.draw(frames[idx].copy(), FX2D.get(si, []), t), FX.get(si), t, n / FPS)
            wc.stdin.write(f.tobytes())
            for t0, t1, img, ty in rendered:
                k_in, fade_out = (t - t0) / 0.30, ease((t1 - t) / 0.18)
                al = min(ease(k_in / 0.6), fade_out) if t0 <= t <= t1 else 0
                f = overlay(f, pop(img, k_in), W / 2, ty, al)
            wt.stdin.write(f.tobytes())
            last = frames[idx]
        audio.append((asrc, ain, n / FPS))
        t_global += n / FPS
        print(f"scene {scene:2d} {name:32s} {n / FPS:5.2f}s  ends {t_global:5.2f}s")

    # Scene 13: last frame of 12, darkened and blurred, with the closing line and the logo
    base = last.astype(np.float32)
    blurred = cv2.GaussianBlur(last, (0, 0), 14).astype(np.float32) * 0.42
    l1, l2 = text_rgba("This Christmas,", size=66), text_rgba("be present.", big=True, size=86)
    l3 = text_rgba("Build a better day.", size=48)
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
