#!/usr/bin/env python3
"""Scene 11: replace the painting Locky shows with the family Christmas dinner (assets/pintura_familia.jpg).

- The canvas is a plane: its quad is set by hand on a reference frame (REF), then tracked with chained
  pyramidal LK homographies + ECC refinement back to REF (no drift), forward and backward.
- While the easel turns (RAMP), the new painting fades in over a plain canvas colour (the source has a
  ghost of the old painting there).
- Locky stays in front: saturated-blue pixels (his body) are kept from the source.
- Colour of the new painting is pulled toward the old painting's stats so it sits in the same light.
- Output is 1080x1920 (frame Lanczos-upscaled, painting warped at full resolution so it stays sharp).
Usage: python3 pintura_familia.py <in.mp4> <out.mp4>
"""
import sys, subprocess, pathlib, numpy as np, cv2

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1080, 1920
REF = 144
# canvas quad on REF (source pixels, 480x854): TL, TR, BR, BL — bottom stops on top of the easel ledge
QUAD = np.float32([[254, 197.5], [474, 191], [464, 549], [235, 547]])
RAMP = (52, 64)          # frames: painting fades in while the canvas turns to face camera
FIRST = 50               # before this the canvas front is not visible


def track(cap_frames, m_ref):
    """Homography REF->frame for every frame index."""
    n = len(cap_frames); g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in cap_frames]
    Hs = [None] * n; Hs[REF] = np.eye(3)
    SC = 1.0; t0 = g[REF].astype(np.float32)
    for rng in (range(REF + 1, n), range(REF - 1, FIRST - 1, -1)):
        Hc = np.eye(3); prev = REF
        for i in rng:
            mp = cv2.warpPerspective(m_ref, Hc, (g[i].shape[1], g[i].shape[0]), flags=cv2.INTER_NEAREST)
            pp = cv2.goodFeaturesToTrack(g[prev], 300, 0.005, 6, mask=mp)
            if pp is not None and len(pp) >= 12:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(g[prev], g[i], pp, None, winSize=(21, 21), maxLevel=3)
                ok = st.reshape(-1) == 1
                if ok.sum() >= 12:
                    Hstep, _ = cv2.findHomography(pp[ok], p1[ok], cv2.RANSAC, 1.5)
                    if Hstep is not None:
                        Hc = Hstep @ Hc
            try:
                cc, Wm = cv2.findTransformECC(t0, g[i].astype(np.float32), Hc.astype(np.float32), cv2.MOTION_HOMOGRAPHY,
                                              (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), m_ref, 5)
                if cc > 0.80:
                    Hc = Wm.astype(np.float64)
            except cv2.error:
                pass
            Hs[i] = Hc.copy(); prev = i
    return Hs


def main(src, dst):
    cap = cv2.VideoCapture(src); fps = cap.get(5); frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h0, w0 = frames[0].shape[:2]; S = np.diag([W / w0, H / h0, 1.0])
    m_ref = np.zeros((h0, w0), np.uint8); cv2.fillConvexPoly(m_ref, QUAD.astype(np.int32), 255)
    m_ref = cv2.erode(m_ref, np.ones((9, 9), np.uint8))
    Hs = track(frames, m_ref)
    # new painting -> canvas quad on REF, in output pixels
    art = cv2.imread(str(HERE / "assets" / "pintura_familia.jpg"))
    ah, aw = art.shape[:2]
    # keep the canvas aspect: crop the art to the quad's aspect (centre crop)
    qa = (np.linalg.norm(QUAD[1] - QUAD[0]) + np.linalg.norm(QUAD[2] - QUAD[3])) / \
         (np.linalg.norm(QUAD[3] - QUAD[0]) + np.linalg.norm(QUAD[2] - QUAD[1]))
    if aw / ah > qa:
        nw = int(ah * qa); art = art[:, (aw - nw) // 2:(aw - nw) // 2 + nw]
    else:
        nh = int(aw / qa); art = art[(ah - nh) // 2:(ah - nh) // 2 + nh]
    ah, aw = art.shape[:2]
    # colour match toward the old painting (same firelight), 60%
    old = frames[REF][m_ref > 0].astype(np.float32)
    a32 = art.astype(np.float32); am, asd = a32.reshape(-1, 3).mean(0), a32.reshape(-1, 3).std(0)
    om, osd = old.mean(0), old.std(0)
    matched = (a32 - am) / (asd + 1e-6) * osd + om
    art = np.clip(0.4 * a32 + 0.6 * matched, 0, 255).astype(np.uint8)
    src_pts = np.float32([[0, 0], [aw, 0], [aw, ah], [0, ah]])
    A = cv2.getPerspectiveTransform(src_pts, (QUAD * [W / w0, H / h0]).astype(np.float32))
    canvas_col = np.array([200, 205, 210], np.float32)      # plain primed canvas while it turns
    out = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    full_mask = np.full((ah, aw), 255, np.uint8)
    for i, f in enumerate(frames):
        big = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
        if Hs[i] is not None and i >= FIRST:
            M = S @ Hs[i] @ np.linalg.inv(S) @ A
            warped = cv2.warpPerspective(art, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
            a = cv2.warpPerspective(full_mask, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
            a = cv2.GaussianBlur(a, (0, 0), 0.8)
            r = np.clip((i - RAMP[0]) / (RAMP[1] - RAMP[0]), 0, 1)
            if r < 1:     # turning: plain canvas under, painting fades in
                shade = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
                base = canvas_col * np.clip(0.55 + 0.45 * shade, 0, 1)
                warped = base * (1 - r) + warped * r
            # Locky in front: saturated blue body / light-blue shackle are kept from the source
            hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
            b, g_, rr = [big[..., k].astype(np.int16) for k in range(3)]
            locky = ((hsv[..., 0] > 105) & (hsv[..., 0] < 135) & (hsv[..., 1] > 120) & (hsv[..., 2] > 70) &
                     (b - rr > 70)).astype(np.uint8)
            locky = cv2.morphologyEx(locky, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            locky = cv2.dilate(locky, np.ones((5, 5), np.uint8))
            # only connected to Locky's body (left of the canvas), not blue bits inside the art
            n_, lab, st_, _ = cv2.connectedComponentsWithStats(locky)
            keep = np.zeros_like(locky)
            for k in range(1, n_):
                comp = lab == k
                if st_[k, cv2.CC_STAT_AREA] > 4000 and np.count_nonzero(comp & (a < 0.1)) > 3000:
                    keep[comp] = 1      # mostly outside the canvas -> it is Locky reaching in front
            a = a * (1 - cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.5))
            big = (big.astype(np.float32) * (1 - a[..., None]) + warped * a[..., None]).clip(0, 255).astype(np.uint8)
        out.stdin.write(big.tobytes())
    out.stdin.close(); out.wait()
    print("frames", len(frames), "tracked", sum(h is not None for h in Hs), "->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
