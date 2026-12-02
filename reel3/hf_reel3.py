#!/usr/bin/env python3
"""Reel 3 · "Navidad en lo de Locky" — Higgsfield (Seedance 2.5) scene generator.

Credentials: never stored here. In the cloud session the network proxy injects the
Authorization header; locally set HIGGSFIELD_API_KEY="KEY_ID:KEY_SECRET".

Usage:
  python3 hf_reel3.py upload  <refs_dir>          # uploads reference images -> refs.json
  python3 hf_reel3.py gen <scene> [--res 480p|720p|1080p] [--mode ref|i2v]
"""
import json, os, sys, time, urllib.request, urllib.error, argparse, pathlib

API = "https://api.higgsfield.ai"
HERE = pathlib.Path(__file__).resolve().parent
REFS_JSON = HERE / "refs.json"
PROMPTS = HERE / "prompts.json"


def _auth():
    return {"Authorization": "Key " + os.environ.get("HIGGSFIELD_API_KEY", "proxy:injected")}


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={**_auth(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} {url}: {e.read().decode()[:2000]}")


def upload(path):
    ext = path.suffix.lower().lstrip(".")
    ctype = "image/png" if ext == "png" else "image/jpeg"
    meta = call("POST", f"{API}/files/generate-upload-url", {"content_type": ctype})
    # Presigned storage: send upload_headers only, never API credentials.
    req = urllib.request.Request(meta["upload_url"], data=path.read_bytes(), method="PUT",
                                 headers=meta.get("upload_headers") or {"Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=300) as r:
        assert r.status in (200, 201, 204), r.status
    return meta["public_url"]


def cmd_upload(refs_dir):
    refs = {}
    for name in ["IMG_6713.jpg", "apps_sheet.png", "escenario_sheet.png", "locky_sheet.jpg"]:
        refs[pathlib.Path(name).stem] = upload(pathlib.Path(refs_dir) / name)
        print("uploaded", name)
    REFS_JSON.write_text(json.dumps(refs, indent=2))


def cmd_gen(scene, res, mode):
    refs = json.loads(REFS_JSON.read_text())
    sc = json.loads(PROMPTS.read_text())[str(scene)]
    if mode == "i2v":  # start frame only; image-to-video takes no references / aspect ratio
        ep = "bytedance/seedance-2.5/image-to-video"
        body = {"prompt": sc["prompt"], "image_url": refs[sc["start_image"]]}
    else:
        ep = "bytedance/seedance-2.5/reference-to-video"
        imgs = ([sc["start_image"]] if sc.get("start_image") else []) + sc["refs"]
        body = {"prompt": sc["prompt"], "image_urls": [refs[k] for k in imgs], "aspect_ratio": "9:16"}
    body.update({"duration": 5, "resolution": res, "generate_audio": False})
    sub = call("POST", f"{API}/{ep}", body)
    rid = sub["request_id"]
    print("submitted", rid, flush=True)
    while True:
        st = call("GET", sub.get("status_url") or f"{API}/requests/{rid}/status")
        if st["status"] in ("completed", "failed", "nsfw", "canceled"):
            break
        time.sleep(10)
    if st["status"] != "completed":
        sys.exit(f"{st['status']}: {st.get('error')}")
    out = HERE / f"escena_{int(scene):02d}_{res}.mp4"
    urllib.request.urlretrieve(st["video"]["url"], out)
    log = HERE / "runs.jsonl"
    with log.open("a") as f:
        f.write(json.dumps({"scene": scene, "res": res, "mode": mode, "request_id": rid,
                            "file": out.name, "url": st["video"]["url"]}) + "\n")
    print("saved", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("upload"); u.add_argument("refs_dir")
    g = sub.add_parser("gen"); g.add_argument("scene", type=int)
    g.add_argument("--res", default="480p"); g.add_argument("--mode", default="ref")
    a = p.parse_args()
    cmd_upload(a.refs_dir) if a.cmd == "upload" else cmd_gen(a.scene, a.res, a.mode)
