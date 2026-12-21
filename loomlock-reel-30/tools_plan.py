"""Builds src/plan.json: the cut list on the measured 126 BPM grid, with in-points picked by motion."""
import json
PER = 0.4764            # measured beat period of audio/afro.mp3
FPS = 30
motion = json.load(open("docs/motion.json"))

# (clip, from_beat, to_beat, rate, label lines)
SHOTS = [
    ("pasta", 0, 6, 1.0, None),
    ("call", 6, 8, 1.5, ["call your", "grandma"]),
    ("book", 8, 10, 1.5, ["read", "40 pages"]),
    ("run", 10, 12, 1.5, ["run", "5k"]),
    ("guitar", 12, 14, 1.0, ["learn", "3 chords"]),
    ("dog", 14, 15, 1.25, ["walk the dog"]),
    ("cards", 15, 16, 1.0, ["win at cards"]),
    ("dance", 16, 17, 1.25, ["dance badly"]),
    ("sunset", 17, 18, 1.0, ["do nothing"]),
    ("swim", 18, 18.5, 1.0, ["swim"]),
    ("bake", 18.5, 19, 1.0, ["bake"]),
    ("plant", 19, 19.5, 1.0, ["plant"]),
    ("skate", 19.5, 20, 1.0, ["skate"]),
    ("draw", 20, 20.5, 2.0, ["draw"]),
    ("run", 20.5, 20.75, 1.5, None),
    ("guitar", 20.75, 21, 1.0, None),
    ("dog", 21, 21.25, 1.25, None),
    ("cards", 21.25, 21.5, 1.0, None),
    ("dance", 21.5, 21.75, 1.25, None),
    ("call", 21.75, 22, 1.5, None),
    ("hug", 22, 24, 1.0, None),
]
fr = lambda beats: round(beats * PER * FPS)
used = {}
plan = []
for clip, a, b, rate, label in SHOTS:
    m = motion[clip]
    n = len(m)
    need = int((fr(b) - fr(a)) * rate) + 2
    best, bi = -1, 0
    for s in range(0, n - need):
        w = m[s:s + need]
        if max(w[1:]) > 30:          # a scene cut inside the source: skip
            continue
        if any(abs(s - u) < need for u in used.get(clip, [])):  # don't reuse the same moment
            continue
        score = sum(w) / need
        if score > best:
            best, bi = score, s
    used.setdefault(clip, []).append(bi)
    plan.append({"clip": clip, "from": a, "to": b, "f0": fr(a), "f1": fr(b), "rate": rate,
                 "startFrom": bi, "label": label, "motion": round(best, 2)})
json.dump({"per": PER, "fps": FPS, "shots": plan}, open("src/plan.json", "w"), indent=1)
for p in plan: print(p["clip"], p["from"], p["to"], "frames", p["f0"], p["f1"], "in", p["startFrom"], "motion", p["motion"])
