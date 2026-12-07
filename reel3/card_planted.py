#!/usr/bin/env python3
"""Scene 1a: the generated card sat half-sunk INTO the dome (its lower part showed through the glass) and the
earlier clean-card replacement left a doubled edge. Here the card is set RESTING on top of the dome: same centre
(it is already centred on the apex), level, its bottom edge exactly on the rim -> card and dome no longer overlap.

- Camera: slow push-in. Similarity transform frame 0 -> frame i from background features (stars, dome, cabin)
  tracked directly from frame 0 with LK (initial guess = previous frame), RANSAC, then a smooth fit over time.
- Only the part of the old card seen THROUGH the glass (band under the rim) needs cleaning: it is inpainted once on
  frame 0 and that patch rides the camera (no per-frame inpaint -> no flicker). Everything above the rim is
  covered by the new card.
Usage: python3 card_planted.py <originales/182524.mp4> <out.mp4> [seconds]
"""
import sys, subprocess, pathlib, numpy as np, cv2

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1080, 1920
RIM_Y = 708.0            # dome rim at the apex, frame 0 (measured on a zoomed grid)
CX, CARD_W = 519.0, 334.0  # old card centre / width in frame 0


def old_card_mask(f):
    """Old card: solid body + the paler part seen through the glass under the rim."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    body = cv2.inRange(hsv, (0, 120, 140), (16, 255, 255))
    thru = cv2.inRange(hsv, (0, 45, 120), (20, 255, 255)); thru[:690] = 0; thru[770:] = 0; thru[:, 700:] = 0   # not the moon
    m = body | thru; m[900:] = 0; m[:380] = 0; m[:, :300] = 0; m[:, 760:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + np.argmax(st[1:, 4])
    return cv2.dilate(((lab == k) * 255).astype(np.uint8), np.ones((9, 9), np.uint8))


def camera(frames, bgm):
    g0 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    p0 = cv2.goodFeaturesToTrack(g0, 700, 0.01, 12, mask=bgm)
    P, guess = [np.array([1.0, 0, 0, 0])], p0.copy()
    for f in frames[1:]:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(g0, g, p0, guess.copy(), winSize=(31, 31), maxLevel=4,
                                             flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        ok = st.reshape(-1) == 1
        M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
        P.append(np.array([M[0, 0], M[1, 0], M[0, 2], M[1, 2]]))
        guess = cv2.transform(p0, M)
    P = np.array(P); t = np.arange(len(P))
    Ps = np.stack([np.polyval(np.polyfit(t, P[:, k], 3), t) for k in range(4)], 1)
    Ps[0] = [1, 0, 0, 0]
    print("camera scale %.4f -> %.4f, shift (%.1f, %.1f)" % (Ps[0, 0], Ps[-1, 0], Ps[-1, 2], Ps[-1, 3]))
    return [np.array([[a, -b, tx], [b, a, ty], [0, 0, 1]]) for a, b, tx, ty in Ps]


def rims(frames, CAM):
    """Dome rim ellipse per frame: ridge points on both sides of the card (searched around where the frame-0 rim
    lands through the camera), cv2.fitEllipse, then a smooth fit over time."""
    xs0 = list(range(200, 330, 10)) + list(range(750, 870, 10))
    E0 = ((520.4, 1115.3), (813.9, 836.3), 65.0)
    base = cv2.ellipse2Poly((520, 1115), (407, 418), 65, 0, 360, 1)
    out = []
    for f, A in zip(frames, CAM):
        L = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
        bw = cv2.transform(base.reshape(-1, 1, 2).astype(np.float32), A[:2]).reshape(-1, 2)
        pts = []
        for x0 in xs0:
            x = (A @ np.array([x0, 0, 1.0]))[0]
            cand = bw[(np.abs(bw[:, 0] - x) < 1.5) & (bw[:, 1] < (A @ np.array([0, 1000, 1.0]))[1])]
            if not len(cand):
                continue
            ye = int(cand[:, 1].min()); xi = int(round(x))
            col = L[ye - 25:ye + 26, xi]; ridge = col - 0.5 * (np.roll(col, 4) + np.roll(col, -4))
            k = int(np.argmax(ridge[5:-5])) + 5
            if ridge[k] > 15:
                pts.append((xi, ye - 25 + k))
        (cx, cy), (a, b), ang = cv2.fitEllipse(np.float32(pts)) if len(pts) >= 8 else E0
        out.append((cx, cy, a / 2, b / 2, ang))
    out = np.array(out); t = np.arange(len(out))
    sm = np.stack([np.polyval(np.polyfit(t, out[:, k], 2), t) for k in range(5)], 1)
    print("rim apex y: f0 %.1f -> last %.1f" % (sm[0, 1] - sm[0, 3], sm[-1, 1] - sm[-1, 3]))
    return sm


def main(src, dst, secs=4.17):
    cap = cv2.VideoCapture(src); fps = cap.get(5); frames = []
    while len(frames) < int(secs * fps) + 1:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    f0 = frames[0]
    m0 = old_card_mask(f0); ys, xs = np.nonzero(m0); print("old card f0", xs.min(), ys.min(), xs.max(), ys.max())
    clean0 = cv2.inpaint(f0, m0, 7, cv2.INPAINT_TELEA)
    bgm = np.full((H, W), 255, np.uint8); bgm[ys.min() - 50:ys.max() + 70, xs.min() - 60:xs.max() + 60] = 0; bgm[1150:] = 0
    bgm[:690] = 0      # stars are far away (parallax on a dolly-in): track the dome, cabin and trees only
    CAM = camera(frames, bgm)
    RIMS = rims(frames, CAM)
    card = cv2.imread(str(HERE / "assets" / "card_clean.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    ch, cw = card.shape[:2]; sc = CARD_W / cw
    Mc = np.array([[sc, 0, CX - CARD_W / 2], [0, sc, RIM_Y - ch * sc + 1.5], [0, 0, 1]])
    out = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    for i, f in enumerate(frames):
        A = CAM[i]
        # 1) old card out: frame-0 clean patch through the camera, feathered
        mw = cv2.warpAffine(m0, A[:2], (W, H), flags=cv2.INTER_NEAREST)
        # the old card drifts a little on its own: also cover its SOLID body in this frame (not the glow/rays,
        # whose frame-0 copy would not line up)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); body = cv2.inRange(hsv, (0, 120, 140), (16, 255, 255))
        body[900:] = 0; body[:380] = 0; body[:, :300] = 0; body[:, 780:] = 0
        mw = np.maximum(mw, cv2.dilate(body, np.ones((13, 13), np.uint8)))
        region = cv2.GaussianBlur(mw.astype(np.float32) / 255, (0, 0), 3)[..., None]
        plate = cv2.warpAffine(clean0, A[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = f.astype(np.float32) * (1 - region) + plate.astype(np.float32) * region
        # the glass rim under the old card: redrawn on this frame's fitted rim ellipse, only inside the patch
        rim = np.zeros((H, W), np.float32)
        (ecx, ecy, ea, eb, eang) = RIMS[i]
        pts = cv2.ellipse2Poly((int(round(ecx)), int(round(ecy))), (int(round(ea)), int(round(eb))), int(round(eang)), 0, 360, 1)
        pts = pts[pts[:, 1] < ecy - 0.3 * eb]; pts = pts[np.argsort(pts[:, 0])]
        # rim look (sampled on the visible rim): a crisp light edge, then a soft lit band just inside the glass
        cv2.polylines(rim, [pts.reshape(-1, 1, 2)], False, 1.0, 2, cv2.LINE_AA)
        band = np.zeros((H, W), np.float32)
        cv2.polylines(band, [(pts + [0, 7]).reshape(-1, 1, 2)], False, 1.0, 10, cv2.LINE_AA)
        rim = (cv2.GaussianBlur(rim, (0, 0), 0.8) * 0.85 * region[..., 0])[..., None]
        band = (cv2.GaussianBlur(band, (0, 0), 4) * 0.30 * region[..., 0])[..., None]
        fr = fr * (1 - band) + np.array([170, 195, 215], np.float32) * band
        fr = fr * (1 - rim) + np.array([195, 218, 232], np.float32) * rim
        # 2) contact light: the card's warm glow pooling on the glass right under it
        M = A @ Mc
        apex_y = pts[:, 1].min() if len(pts) else (A @ np.array([CX, RIM_Y, 1.0]))[1]
        bottom = (M @ np.array([0, ch, 1.0]))[1]
        M = np.array([[1, 0, 0], [0, 1, apex_y + 1.5 - bottom], [0, 0, 1]]) @ M     # bottom edge ON this frame's rim
        rx = (A @ np.array([CX, RIM_Y, 1.0]))[0]; ry = apex_y; s = A[0, 0]
        contact = np.zeros((H, W), np.float32)
        cv2.ellipse(contact, (int(rx), int(ry + 6 * s)), (int(150 * s), int(16 * s)), 0, 0, 360, 1.0, -1)
        contact = cv2.GaussianBlur(contact, (0, 0), 9 * s) * 0.5
        alpha = cv2.warpAffine(card[..., 3] / 255, M[:2], (W, H), flags=cv2.INTER_LINEAR)
        halo = cv2.GaussianBlur(alpha, (0, 0), 18 * s) * 0.35
        light = np.clip(contact + halo, 0, 1)[..., None]
        fr = fr + light * (np.array([70, 150, 255], np.float32) - fr) * 0.5
        # 3) the card
        warped = cv2.warpAffine(card, M[:2], (W, H), flags=cv2.INTER_LINEAR)
        a = warped[..., 3:4] / 255
        fr = fr * (1 - a) + warped[..., :3] * a
        out.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    out.stdin.close(); out.wait()
    print("frames", len(frames), "->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(float(x) for x in sys.argv[3:4]))
