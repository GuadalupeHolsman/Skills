"""Reel 1 v5 · feed of real stock clips (Mixkit) for the animatic in reel/index.html.

Writes reel/feed.js (the scroll schedule) and extracts, for each slot of the feed, the frames it shows
(vertical centre-crop, 702x1482 = 1.5x the phone screen) into reel/feed/<slot>/NNNN.jpg.
Frames are not committed (Mixkit license): run this before rendering.
    python3 feed_build.py
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import stock

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "reel", "feed")
FPS, W, H = 30, 702, 1482
TIMING = json.loads(open(os.path.join(HERE, "reel", "timing.js")).read().split("window.TIMING=", 1)[1].strip().rstrip(";"))
BEAT = 60 / TIMING["BPM"]
DROP = TIMING["DROP"]
# crop centre (fraction of the frame width) so the subject stays in the vertical crop
CLIPS = {51295: 0.50, 1494: 0.46, 42910: 0.50, 34382: 0.55, 46874: 0.50, 51314: 0.46}
DUR = {51295: 18.1, 1494: 11.0, 42910: 10.0, 34382: 9.09, 46874: 10.9, 51314: 21.9}

# Swipes: (beat the content lands on, gesture length s, next clip, start in the clip s).
# Uneven on purpose: quick flicks, clips that hold for several beats, one "peek" that springs back.
SWIPES = [
    # autoplay: about 7 s of plain scrolling before WARNINGS (5 videos go by)
    (3, 0.45, 1494, 0.2),     # dog in the river
    (5.5, 0.42, 34382, 0.6),  # skate
    (8, 0.45, 46874, 1.0),    # party; the hook text starts around here
    (10, 0.42, 51314, 0.4),   # dancer on the court
    (12, 0.45, 51295, 8.0),   # dancer again, later in the clip
    (14, 0.50, 42910, 3.6),   # omelette, lands before WARNINGS and stays under the label
    (26, 0.50, 34382, 5.0),   # skate, once the camera is back from the key close-up
    (28, 0.45, 46874, 4.0),   # party
    (29.5, 0.42, 51314, 9.0), # dancer on the court
    (30.5, 0.36, 51295, 13.0),# quicker now: the scroll speeds up into the drop
    (31.5, 0.34, 1494, 4.6),
    (32.4, 0.30, 46874, 8.0),
]
PEEKS = []  # (start, length, how far the drag goes before springing back); none now: the feed stays calm while the label is read
FIRST = (51295, 2.0)


def schedule():
    slots = [dict(clip=FIRST[0], src=FIRST[1], t_in=-1.0)]
    sw = []
    for beat, d, clip, src in SWIPES:
        land = beat * BEAT; t0 = land - d
        sw.append(dict(t0=round(t0, 4), d=d))
        slots.append(dict(clip=clip, src=src, t_in=round(t0, 4)))
    for i, s in enumerate(slots):
        s["t_out"] = sw[i]["t0"] + sw[i]["d"] if i < len(sw) else DROP + 0.4
        s["len"] = DUR[s["clip"]]
    return slots, sw


def main():
    slots, sw = schedule()
    for i, s in enumerate(slots):
        d = os.path.join(OUT, str(i)); os.makedirs(d, exist_ok=True)
        start = s["src"] + max(0, -s["t_in"] - 1.0) if s["t_in"] < 0 else s["src"]
        t_from = max(0.0, s["t_in"]) if s["t_in"] >= 0 else 0.0
        s["t_from"] = t_from  # frame 0 of the folder is shown at t_from
        dur = s["t_out"] - t_from + 0.2
        cx = CLIPS[s["clip"]]
        src = stock.video(s["clip"], 1080)
        vf = (f"crop=ih*{W}/{H}:ih:max(0\\,min(iw-ih*{W}/{H}\\,iw*{cx}-ih*{W}/{H}/2)):0,"
              f"scale={W}:{H}:flags=lanczos,fps={FPS}")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", f"{dur:.3f}", "-i", src,
                        "-vf", vf, "-q:v", "3", os.path.join(d, "%04d.jpg")], check=True)
        s["n"] = len(os.listdir(d))
        print(i, s)
    with open(os.path.join(HERE, "reel", "feed.js"), "w") as f:
        f.write("window.FEED=" + json.dumps(dict(slots=slots, swipes=sw, peeks=PEEKS)) + ";\n")


if __name__ == "__main__":
    main()
