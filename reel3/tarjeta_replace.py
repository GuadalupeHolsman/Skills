#!/usr/bin/env python3
"""Replace the generated orange card (warped drawing, melted bottom, low-res) with the clean card,
tracked per frame: orange mask -> card quad (top edge + sides, height from the card's aspect) -> perspective warp.
The original glow/rays around the card are kept.

Usage: python3 tarjeta_replace.py <in.mp4> <out.mp4> [t0 t1]
"""
import sys, subprocess, pathlib, numpy as np, cv2

HERE = pathlib.Path(__file__).resolve().parent
CARD = cv2.imread(str(HERE / "assets" / "card_clean.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
W, H = 1080, 1920
ASPECT = CARD.shape[1] / CARD.shape[0]


def card_mask(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (2, 120, 140), (16, 255, 255))           # saturated orange-red card body
    m[1100:] = 0                                                   # the card always sits in the upper part
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None
    k = 1 + np.argmax(st[1:, 4])
    if st[k, 4] < 1500:
        return None
    return (lab == k).astype(np.uint8) * 255


def quad(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) < 500:
        return None
    xl, xr = np.percentile(xs, 1.5), np.percentile(xs, 98.5)
    w0 = xr - xl
    if w0 < 40:
        return None
    # top edge: topmost mask pixel per column over the central 80% of the card, robust line fit
    cols = np.arange(int(xl + 0.1 * w0), int(xr - 0.1 * w0))
    tops = np.array([np.argmax(mask[:, x] > 0) for x in cols], np.float32)
    ok = tops > 0
    a, b = np.polyfit(cols[ok], tops[ok], 1)
    # perspective (yaw) view: top edge slants, side edges stay vertical -> trapezoid, heights measured per side
    def run(x0, x1):
        hs = []
        for x in range(int(x0), int(x1)):
            col = mask[:, x] > 0
            t = np.argmax(col)
            if not col[t]:
                continue
            br = np.argmax(~col[t:])                 # first gap below the top = bottom of the solid card
            hs.append(br if br > 0 else col[t:].sum())
        return float(np.median(hs)) if hs else None
    hL = run(xl + 0.03 * w0, xl + 0.12 * w0); hR = run(xr - 0.12 * w0, xr - 0.03 * w0)
    if hL is None or hR is None:
        return None
    cap = w0 / ASPECT * 1.25
    hL, hR = min(hL, cap), min(hR, cap)
    tl = np.array([xl, a * xl + b]); tr = np.array([xr, a * xr + b])
    q = np.float32([tl, tr, tr + [0, hR], tl + [0, hL]])
    c = q.mean(0); g = 0.03          # grow a bit so no orange remnant of the original peeks out
    return (c + (q - c) * (1 + g)).astype(np.float32)


def warp(f, q, alpha=1.0):
    ch, cw = CARD.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]), q)
    wc = cv2.warpPerspective(CARD, M, (f.shape[1], f.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    a = wc[..., 3:4] / 255 * alpha
    out = f.astype(np.float32) * (1 - a) + wc[..., :3] * a
    return out.clip(0, 255).astype(np.uint8)


def robust_track(qs, deg=5):
    """qs: list of 4x2 quads or None. Fit each corner coordinate with a smooth polynomial over time,
    iteratively dropping frames that disagree (glow bleeding into the mask), then return the fitted quads."""
    t = np.arange(len(qs), dtype=float); ok = np.array([q is not None for q in qs])
    Q = np.array([q if q is not None else np.zeros((4, 2), np.float32) for q in qs], float).reshape(len(qs), 8)
    keep = ok.copy(); tn = t / max(1, t[-1])
    for _ in range(4):
        res = np.zeros(len(qs))
        fits = []
        for j in range(8):
            c = np.polyfit(tn[keep], Q[keep, j], deg); fits.append(np.polyval(c, tn))
            res = np.maximum(res, np.abs(Q[:, j] - fits[-1]))
        mad = np.median(res[keep]) + 1e-6
        keep = ok & (res < 4 * mad + 6)
    return [np.array([f[i] for f in fits], np.float32).reshape(4, 2) for i in range(len(qs))], int((ok & ~keep).sum())


def main(src, dst, t0=0.0, t1=1e9):
    cap = cv2.VideoCapture(src); fps = cap.get(5)
    frames, qs, times = [], [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if f.shape[1] != W:
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
        t = len(frames) / fps; frames.append(f); times.append(t)
        m = card_mask(f) if t0 <= t <= t1 else None
        qs.append(quad(m) if m is not None else None)
    idx = [i for i, t in enumerate(times) if t0 <= t <= t1]
    fitted, rejected = robust_track([qs[i] for i in idx])
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    fq = dict(zip(idx, fitted))
    for i, f in enumerate(frames):
        if i in fq:
            f = warp(f, fq[i])
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    print("frames", len(frames), "rejected outliers", rejected, "->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(float(x) for x in sys.argv[3:5]))
