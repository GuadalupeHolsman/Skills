"""Stock video from Mixkit (free license for commercial video use, no attribution).
Downloaded into a cache at build time, not redistributed in the repo. Clip list in reels/SONIDO.md (Imagen)."""
import os, subprocess, urllib.request
CACHE = os.environ.get("REELS_STOCK_CACHE", "/tmp/reels_stock_cache")
def video(i, q=720):
    os.makedirs(CACHE, exist_ok=True); fn = os.path.join(CACHE, f"{i}-{q}.mp4")
    if not os.path.exists(fn):
        url = f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=120).read()   # read first: a failed download leaves no empty file
        open(fn, "wb").write(data)
    return fn
def frames(i, start, dur, w, h, fps=30, q=720):
    """Centre-cropped to w:h, scaled, as a list of raw RGB frames (bytes)."""
    vf = f"crop='min(iw,ih*{w}/{h})':'min(ih,iw*{h}/{w})',scale={w}:{h},fps={fps}"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(dur), "-i", video(i, q), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = w * h * 3; return [raw[k:k + n] for k in range(0, len(raw) - n + 1, n)]
