#!/usr/bin/env python3
"""Scene 3: paint/engrave "DO NOT DISTURB" + Locky's little padlock icon onto the blank swinging wooden sign.

The plank is planar, so we track wood texture points from frame 0 (pyramidal LK) and fit a homography each
frame; the artwork is drawn once in frame-0 coordinates and warped. Multiply blend keeps the firelight flicker.
Usage: python3 cartel_dnd.py <in.mp4> <out.mp4>
"""
import sys, subprocess, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1080, 1920
PLANK = (210, 875, 822, 1165)          # plank bbox in frame 0
ART = (250, 930, 790, 1145)            # area for the artwork (below the ribbon holes)


def artwork():
    """RGBA in frame-0 coordinates: dark painted letters + engraving highlight + padlock icon."""
    x0, y0, x1, y1 = ART
    w, h = x1 - x0, y1 - y0
    S = 3                                  # supersample
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    # padlock icon (Locky) from the clean card logo: the white drawing, recoloured as paint
    card = np.asarray(Image.open(HERE / "assets" / "card_clean.png").convert("RGBA")).astype(np.float32)
    white = ((card[..., :3].min(-1) > 200) & (card[..., 3] > 200)).astype(np.uint8) * 255
    ys, xs = np.nonzero(white)
    icon = Image.fromarray(white[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    ih = int(h * S * 0.92); iw = int(icon.width * ih / icon.height)
    icon = icon.resize((iw, ih), Image.LANCZOS)
    ink = (58, 34, 20)
    font = ImageFont.truetype(str(HERE / "assets" / "Montserrat900.ttf"), int(h * S * 0.40))
    lines = ["DO NOT", "DISTURB"]
    tx0 = iw + int(0.06 * w * S)
    # fit text width
    maxw = w * S - tx0
    while max(d.textlength(t, font=font) for t in lines) > maxw:
        font = ImageFont.truetype(str(HERE / "assets" / "Montserrat900.ttf"), int(font.size * 0.95))
    lh = font.size * 1.02
    ty0 = (h * S - lh * 2) / 2
    def paint(dx, dy, col, a):
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        layer.paste(Image.new("RGBA", icon.size, col + (a,)), (dx, int((h * S - ih) / 2) + dy), icon)
        for k, t in enumerate(lines):
            tw = ld.textlength(t, font=font)
            ld.text((tx0 + (maxw - tw) / 2 + dx, ty0 + k * lh + dy), t, font=font, fill=col + (a,))
        return layer
    canvas = Image.alpha_composite(canvas, paint(0, 4, (215, 180, 140), 120))   # engraved lower lip catches light
    canvas = Image.alpha_composite(canvas, paint(0, 0, ink, 235))
    canvas = canvas.filter(ImageFilter.GaussianBlur(1.2)).resize((w, h), Image.LANCZOS)
    full = np.zeros((H, W, 4), np.float32)
    full[y0:y1, x0:x1] = np.asarray(canvas).astype(np.float32)
    # wood-worn look: break the paint slightly with the plank's own grain
    return full


def main(src, dst):
    cap = cv2.VideoCapture(src); fps = cap.get(5)
    ok, f0 = cap.read()
    g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
    m = np.zeros_like(g0); x0, y0, x1, y1 = PLANK
    m[y0 + 40:y1 - 15, x0 + 20:x1 - 20] = 255
    m[y0:y0 + 70, 300:380] = 0; m[y0:y0 + 70, 640:720] = 0      # ribbons / holes move independently
    p0 = cv2.goodFeaturesToTrack(g0, 400, 0.005, 9, mask=m)
    art = artwork()
    rgb = art[..., [2, 1, 0]] / 255.0; a = art[..., 3:4] / 255.0
    out = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    # tracking: frame-to-frame homography (handles the push-in), then each frame is REFINED against frame 0 with
    # ECC so error never accumulates -> the paint stays locked to the wood grain
    SC = 0.5; S = np.diag([SC, SC, 1.0]); Si = np.linalg.inv(S)
    t0 = cv2.resize(g0, None, fx=SC, fy=SC).astype(np.float32)
    m0 = cv2.resize(m, None, fx=SC, fy=SC, interpolation=cv2.INTER_NEAREST)
    Hs = np.eye(3); f = f0; n = 0; HS = []; prev_g = g0; refined = 0
    while True:
        if n > 0:
            ok, f = cap.read()
            if not ok:
                break
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            mp = cv2.warpPerspective(m, Hs, (W, H), flags=cv2.INTER_NEAREST)
            pp = cv2.goodFeaturesToTrack(prev_g, 400, 0.005, 9, mask=mp)
            if pp is not None and len(pp) >= 12:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pp, None, winSize=(31, 31), maxLevel=4)
                good = st.reshape(-1) == 1
                if good.sum() >= 12:
                    Hstep, _ = cv2.findHomography(pp[good], p1[good], cv2.RANSAC, 1.5)
                    if Hstep is not None:
                        Hs = Hstep @ Hs
            # refine against frame 0 (half resolution)
            Wm = (S @ Hs @ Si).astype(np.float32)
            try:
                _, Wm = cv2.findTransformECC(t0, cv2.resize(g, None, fx=SC, fy=SC).astype(np.float32), Wm,
                                             cv2.MOTION_HOMOGRAPHY,
                                             (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), m0, 5)
                Hs = Si @ Wm.astype(np.float64) @ S; refined += 1
            except cv2.error:
                pass
            prev_g = g
        HS.append(Hs.copy())
        warped_rgb = cv2.warpPerspective(rgb, Hs, (W, H), flags=cv2.INTER_LINEAR)
        warped_a = cv2.warpPerspective(a, Hs, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        ff = f.astype(np.float32) / 255.0
        mult = ff * warped_rgb * 1.6                               # paint absorbs the wood's light (multiply)
        res = ff * (1 - warped_a) + np.minimum(mult, 1) * warped_a
        out.stdin.write((res * 255).clip(0, 255).astype(np.uint8).tobytes())
        n += 1
    out.stdin.close(); out.wait()
    np.save(dst + ".H.npy", np.array(HS))
    print("frames", n, "refined", refined, "->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
