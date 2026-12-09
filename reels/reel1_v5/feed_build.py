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
CLIPS = {51295: 0.50, 1494: 0.46, 42910: 0.50, 34382: 0.55, 46874: 0.50, 51314: 0.46,
         39968: 0.50, 39976: 0.50, 40408: 0.50, 40486: 0.50, 45468: 0.50, 45867: 0.50, 47711: 0.50, 47779: 0.50,
         48179: 0.50, 48593: 0.50, 49279: 0.50, 50667: 0.50, 44146: 0.50, 47133: 0.50, 48246: 0.50, 52371: 0.50}
DUR = {51295: 18.1, 1494: 11.0, 42910: 10.0, 34382: 9.09, 46874: 10.9, 51314: 21.9,
       39968: 5.3, 39976: 10.0, 40408: 14.7, 40486: 11.0, 45468: 10.3, 45867: 10.4, 47711: 35.2, 47779: 18.3,
       48179: 13.3, 48593: 14.4, 49279: 16.7, 50667: 10.3, 44146: 16.4, 47133: 22.4, 48246: 7.0, 52371: 8.6}

# Swipes: (beat the content lands on, gesture length s, next clip, start in the clip s).
# Uneven on purpose: quick flicks, clips that hold for several beats, one "peek" that springs back.
SWIPES = [
    # doomscroll: a new video every 0.5-0.7 s, no stopping, until the omelette, where the label lands
    (1.5, 0.38, 1494, 0.2),    # dog in the river
    (3, 0.38, 45468, 1.0),     # dancer, yellow wall
    (4.5, 0.38, 39968, 0.5),   # confetti
    (6, 0.38, 34382, 0.6),     # skate
    (7.25, 0.36, 47711, 3.0),  # cat
    (8.5, 0.36, 49279, 4.0),   # fire
    (9.75, 0.36, 46874, 1.0),  # party
    (11, 0.36, 48179, 1.0),    # cupcake
    (12, 0.34, 45867, 1.0),    # corgi
    (13, 0.34, 51314, 0.4),    # dancer on the court
    (14, 0.34, 47779, 3.0),    # singer on stage
    (15.5, 0.34, 40486, 1.0),  # toast (after the WARNINGS hit)
    (16.5, 0.32, 50667, 1.0),  # dog smiling
    (17.5, 0.32, 44146, 2.0),  # keyboard
    (18.75, 0.36, 42910, 3.6), # omelette: the label lands on it at OMG
    (26, 0.50, 39976, 2.0),    # behind the label, once the camera is back from the key close-up
    (28, 0.45, 48593, 2.0),
    (29.5, 0.42, 40408, 3.0),
    (30.5, 0.36, 47133, 3.0),  # quicker now: the scroll speeds up into the drop
    (31.5, 0.34, 48246, 1.0),
    (32.4, 0.30, 52371, 1.0),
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
        try: src = stock.video(s["clip"], 1080)
        except Exception: src = stock.video(s["clip"], 720)   # some clips only exist up to 720p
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
