# Put the real key art on the card in frames where it is not covered.
# usage: python3 -I keyfix2.py <framesdir> <keyimg> <outdir> <first> <last>
import cv2, numpy as np, sys, os
fd, keyp, od = sys.argv[1:4]; first, last = int(sys.argv[4]), int(sys.argv[5])
os.makedirs(od, exist_ok=True)
Q = np.float32([[158, 586], [459, 541], [531, 685], [199, 743]])
key = cv2.imread(keyp); kh, kw = key.shape[:2]
ka = np.zeros((kh, kw), np.uint8); r = int(kh * 0.07)
cv2.rectangle(ka, (r, 0), (kw - r, kh), 255, -1); cv2.rectangle(ka, (0, r), (kw, kh - r), 255, -1)
for cx, cy in [(r, r), (kw - r, r), (r, kh - r), (kw - r, kh - r)]: cv2.circle(ka, (cx, cy), r, 255, -1)
H = cv2.getPerspectiveTransform(np.float32([[0, 0], [kw, 0], [kw, kh], [0, kh]]), Q)
clean = cv2.imread(f'{fd}/fr_0001.png'); h, w = clean.shape[:2]
warp = cv2.warpPerspective(key, H, (w, h), flags=cv2.INTER_CUBIC).astype(np.float32)
walpha = cv2.GaussianBlur(cv2.warpPerspective(ka, H, (w, h)).astype(np.float32) / 255, (3, 3), 0)
quad = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(quad, Q.astype(np.int32), 255)
quad_in = cv2.erode(quad, np.ones((15, 15), np.uint8)) > 0
# colour match: cream of the AI card vs cream of the real key
hsv = cv2.cvtColor(clean, cv2.COLOR_BGR2HSV)
cream_ai = clean[quad_in & (hsv[..., 1] < 60) & (hsv[..., 2] > 150)].astype(np.float32)
whsv = cv2.cvtColor(warp.astype(np.uint8), cv2.COLOR_BGR2HSV)
cream_k = warp[quad_in & (whsv[..., 1] < 60) & (whsv[..., 2] > 150)]
gain = np.median(cream_ai, axis=0) / np.median(cream_k, axis=0)
# soft light falloff across the card taken from the clean plate's cream only
art = np.clip(warp * gain, 0, 255)
band = cv2.dilate(quad, np.ones((121, 121), np.uint8))
tbase = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32)[band == 0].mean()
for n in range(first, last + 1):
    f = f'fr_{n:04d}.png'; im = cv2.imread(f'{fd}/{f}')
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    # whatever on the card is neither cream nor red ink and is big (the phone at the edge) stays in front
    cream = (hs[..., 1] < 80) & (hs[..., 2] > 120)
    red = ((hs[..., 0] <= 10) | (hs[..., 0] >= 170)) & (hs[..., 1] > 100) & (hs[..., 2] > 60)
    occ = (~(cream | red) & (quad > 0)).astype(np.uint8) * 255
    occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    nlab, lab, st, _ = cv2.connectedComponentsWithStats(occ); keep = np.zeros_like(occ)
    for k in range(1, nlab):
        if st[k, 4] > 1200: keep[lab == k] = 255
    keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
    o = cv2.GaussianBlur(keep.astype(np.float32) / 255, (7, 7), 0)
    tl = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[band == 0].mean()
    a = (walpha * (1 - o))[..., None]
    out = (np.clip(art * (tl / tbase), 0, 255) * a + im.astype(np.float32) * (1 - a)).astype(np.uint8)
    cv2.imwrite(f'{od}/{f}', out)
print('done')
