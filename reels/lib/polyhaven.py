"""Poly Haven assets (CC0): downloads a model (glTF + its textures) or a texture set into a cache."""
import os, json, urllib.request
CACHE = os.environ.get("REELS_PH_CACHE", "/tmp/reels_polyhaven_cache")
def _get(url, dst):
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "reels-build/1.0"})
        open(dst, "wb").write(urllib.request.urlopen(req, timeout=300).read())
    return dst
def files(asset):
    return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{asset}", headers={"User-Agent": "reels-build/1.0"}), timeout=60).read())
def model(asset, res="1k"):
    g = files(asset)["gltf"][res]["gltf"]; base = os.path.join(CACHE, asset)
    main = _get(g["url"], os.path.join(base, os.path.basename(g["url"])))
    for rel, info in g.get("include", {}).items(): _get(info["url"], os.path.join(base, rel))
    return main
def texture(asset, res="1k", maps=("Diffuse", "nor_gl", "Rough", "Displacement"), fmt="jpg"):
    f = files(asset); out = {}
    for m in maps:
        if m in f and res in f[m]:
            e = f[m][res].get(fmt) or f[m][res].get("png") or next(iter(f[m][res].values()))
            out[m] = _get(e["url"], os.path.join(CACHE, "tex", asset, os.path.basename(e["url"])))
    return out
def hdri(asset, res="1k"):
    e = files(asset)["hdri"][res]["hdr"]; return _get(e["url"], os.path.join(CACHE, "hdri", os.path.basename(e["url"])))
