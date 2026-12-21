"""v3 cut list: hard cuts on the bar grid, in-points picked by motion energy (docs/motion_v3.json).
Writes src/plan.json. Beats are reel beats (126 BPM, 0.4764 s)."""
import json
PER, FPS = 0.4764, 30
fr = lambda b: round(b * PER * FPS)
M = json.load(open("docs/motion_v3.json"))
# (clip, from, to, rate, small line, big line, fixed in-point seconds or None)
SHOTS = [
    ("dance2", 0, 4, 1.0, "what can you do in", "30 minutes?", 0.0),
    ("pasta2", 4, 6, 1.0, "30 min =", "cook dinner", None),
    ("call2", 6, 8, 1.0, "30 min =", "call grandma", None),
    ("book2", 8, 10, 1.0, "30 min =", "40 pages", None),
    ("run1", 10, 12, 1.25, "30 min =", "a 5k", None),
    ("sunset1", 12, 14, 1.0, "30 min =", "doing\nnothing", None),
    ("dog2", 14, 16, 1.0, "30 min =", "walk the dog", None),
    ("cards1", 16, 18, 1.5, "30 min =", "a round of\ncards", None),
    # one burst, the last bar before the break: half-beat shots, the word swaps, "30 min =" holds
    ("skate1", 18, 18.5, 1.0, "30 min =", "skate", None),
    ("plant1", 18.5, 19, 1.0, "30 min =", "plant", None),
    ("draw1", 19, 19.5, 1.0, "30 min =", "draw", None),
    ("swim1", 19.5, 20, 1.0, "30 min =", "swim", None),
    ("bake1", 20, 20.5, 1.0, "30 min =", "bake", None),
    ("guitar2", 20.5, 21, 1.0, "30 min =", "play", None),
    ("hug2", 21, 21.5, 1.0, "30 min =", "hug", 1.4),
    ("dance1", 21.5, 22, 1.0, "30 min =", "dance", None),
]
shots = []
for clip, a, b, rate, small, big, fixed in SHOTS:
    f0, f1 = fr(a), fr(b)
    need = int((f1 - f0) * rate) + 2
    m = M[clip]
    if fixed is not None:
        start = int(fixed * FPS)
    else:
        best, start = -1, 0
        for s in range(0, len(m) - need):
            w = m[s:s + need]
            if max(w[1:]) > 25:
                continue
            if sum(w) / len(w) > best:
                best, start = sum(w) / len(w), s
    shots.append(dict(clip=clip, **{"from": a, "to": b}, f0=f0, f1=f1, rate=rate, startFrom=start, small=small, big=big))
    print(f"{clip:8s} {a:5} {b:5}  frames {f0:3d}-{f1:3d}  in {start}")
json.dump({"per": PER, "fps": FPS, "shots": shots}, open("src/plan.json", "w"), indent=1)
