"""Reel 2 · "How long is your feed?" · sound.

Recorded library sounds only: Mixkit (lib/sound.py, cached, not committed) and the vidIQ sound-effect
library (WAVs in REELS_VIDIQ_SFX, see reels/SONIDO.md). Nothing is synthesised here.
Times come from reel3d/timing.js.
    python3 sound_r2.py OUT_DIR [MIXKIT_MUSIC_ID]  -> OUT_DIR/mix.m4a (music + effects), OUT_DIR/sfx.m4a (effects only)
Master: -14 LUFS, true peak -1.5 dBTP.
"""
import os, sys, json, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from sound import SR, SFX, MUSIC, Mix, load, best_window

HERE = os.path.dirname(os.path.abspath(__file__))
VIDIQ = os.environ.get("REELS_VIDIQ_SFX", "/tmp/reels_vidiq_sfx")
T = json.loads(open(os.path.join(HERE, "reel3d", "timing.js")).read().split("window.TIMING=", 1)[1].strip().rstrip(";"))
DUR, BEAT = T["DUR"], 60 / T["BPM"]


def lib(name, start=0.0, dur=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", os.path.join(VIDIQ, name + ".wav")]
    if dur: cmd += ["-t", str(dur)]
    raw = subprocess.run(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def effects():
    fx = Mix(DUR)
    # 01 · cold open: hit + swell from frame 0
    fx.add(lib("boom_impact"), 0.0, -7, max_len=1.6, fade_out=.8)
    fx.add(lib("wh_long_low"), 0.05, -6)
    # 02-06 · the climb: one whoosh into each landmark, a pop when the counter lands on it
    fx.add(lib("wh_med_high"), T["DOOR"] - 0.45, -9)
    for k, name in (("PITCH", "wh_long_mid"), ("COLP", "wh_long_low"), ("EIFF", "wh_long_mid"), ("BURJ", "wh_long_low")):
        fx.add(lib(name), T[k] - 0.95, -5, fade_out=.3)
    for i, k in enumerate(("DOOR", "PITCH", "COLP", "EIFF", "BURJ")):
        fx.add(lib("pop" if i % 2 == 0 else "pop2"), T[k] - 0.01, -9)
    fx.add(lib("ding"), T["BURJ"] + 0.02, -15, fade_out=.4)
    fx.add(lib("chime"), T["CLOUD"] + 0.05, -11, fade_out=.8)
    fx.add(lib("wh_long_low"), T["CLOUD"] - 0.4, -10)
    # 07 · the key comes in: whoosh + tom roll into the catch
    fx.add(lib("wh_med_mid"), T["KEYIN"] - 0.1, -7)
    roll = lib("drumroll")
    fx.add(roll[-int((T["CATCH"] - T["KEYIN"] + 0.25) * SR):], T["KEYIN"] - 0.25, -5)
    # 08 · catch: hit, then the tape-measure ratchet (recorded clicks) that speeds up as it winds
    fx.add(lib("boom_tail"), T["CATCH"] - 0.01, -2)
    fx.add(load(SFX(772)), T["CATCH"] - 0.02, -9, max_len=1.0, fade_out=.5)
    clicks = [lib("clk_switch"), lib("clk_switch2")]
    t, gap, k = T["CATCH"] + 0.05, 0.11, 0
    while t < T["LAND"] - 0.03:
        fx.add(clicks[k % 2], t, -9 + 3 * (t - T["CATCH"]) / (T["LAND"] - T["CATCH"]))
        t += gap; gap = max(0.022, gap * 0.86); k += 1
    fx.add(lib("wh_long_mid"), T["CATCH"] + 0.05, -8)
    # 09 · landing on the phone: hit + bounce, then the scan ring
    fx.add(lib("boom_impact"), T["LAND"] - 0.01, -5, max_len=1.2, fade_out=.6)
    fx.add(lib("bounce"), T["LAND"] + 0.02, -12)
    fx.add(load(SFX(772)), T["LAND"] + 0.08, -10, max_len=1.0, fade_out=.5)
    fx.add(load(SFX(2344)), T["LAND"] + 0.15, -7, max_len=2.2, fade_out=.8)
    fx.add(lib("pop"), T["LAND"] + 0.22, -13)
    fx.add(lib("pop2"), T["LAND"] + 0.60, -13)
    # 10 · dive into the screen
    fx.add(load(SFX(1490)), T["DIVE"] - 0.15, -6, max_len=1.2, fade_out=.3)
    # 11 · close: sparkle, the line, the key lands
    fx.add(load(SFX(2633)), T["END"] + 0.05, -10, max_len=2.6, fade_out=.8)
    fx.add(lib("pop"), T["END"] + 0.38, -13)
    fx.add(lib("boom_tail"), T["END"] + 1.79, -12, max_len=.8, fade_out=.4)
    fx.add(lib("ding"), T["END"] + 1.83, -14, fade_out=.5)
    return fx


def music(mid):
    url = MUSIC(mid); dur = DUR + 0.5
    s = best_window(url, dur)
    m = Mix(DUR); m.add(load(url, s, dur), 0, -4)
    m.y[: int(0.06 * SR)] *= np.linspace(0, 1, int(0.06 * SR))[:, None]
    m.duck(T["KEYIN"] - 0.1, T["CATCH"] - 0.05, -13, 0.25)    # break: toms carry it
    for k in ("CATCH", "LAND"): m.duck(T[k] - 0.02, T[k] + 0.25, -7, 0.06)
    m.duck(T["DIVE"] - 0.1, T["END"] + 0.1, -9, 0.2)
    n = int(2.4 * SR); m.y[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    return m


def write(m, path):
    wav = path.replace(".m4a", ".wav"); m.write(wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "256k", path], check=True)
    os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    mus = music(int(sys.argv[2]) if len(sys.argv) > 2 else 130)
    fx = effects()
    full = Mix(DUR); full.y = mus.y + fx.y
    write(full, os.path.join(out, "mix.m4a")); write(fx, os.path.join(out, "sfx.m4a"))
    print("wrote", out)
