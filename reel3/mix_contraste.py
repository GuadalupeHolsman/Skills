#!/usr/bin/env python3
"""Inside / outside sound contrast for Reel 3, built on the ORIGINAL audio of every take.

Design (from the downloaded skills: video-to-audio-foley, sound-design-foley, audio-mixing-mastering,
Murch's sound-design-film):
- OUTSIDE: cold and open. Original take audio + a continuous wind bed. In the walking shots the original
  footstep transients are pulled down (harmonic/percussive split, percussive -15 dB) and replaced by soft
  snow steps placed on the foot plants detected from the picture (pasos_detect.py).
- INSIDE (Locky): warm and close. Original take audio (fire crackle, room) slightly darker, and the wind
  only heard through the walls (low-passed, very low). Hard contrast on every cut in/out.
- Every take is levelled to a role target so nothing jumps (scene 4 was 26 dB louder than 1c).
- Max 2-3 layers at once (Murch's law of two and a half). Master: -15 LUFS-ish, true peak <= -1.5 dBTP.

Usage: python3 mix_contraste.py <video_with_or_without_text.mp4> <out.mp4>
"""
import sys, subprocess, json, pathlib, numpy as np, librosa
from scipy.signal import butter, sosfilt

HERE = pathlib.Path(__file__).resolve().parent
SR, FPS = 48000, 24
O = HERE / "originales"

# name, source, in, source dur(s), place (out/in), role, walking?, speed  -- must match build_final.py
SHOTS = [
    ("1a", "182524", 0.0, 4.20, "out", "walk_far", True, 1.0),
    ("1c", "183112", 3.04, 2.00, "out", "walk_close", True, 1.0),
    ("2", "182753", 0.0, 5.04, "in", "room", False, 1.0),
    ("3", "182727", 0.0, 3.00, "in", "room", False, 1.0),
    ("4", "183112", 0.0, 2.42, "out", "hero", False, 1.0),
    ("5", "175446", 0.0, 5.04, "in", "room", False, 1.0),
    ("6", "gem6", 0.0, 10.0, "out", "hero", False, 1.0),
    ("7", "184712", 0.0, 5.04, "in", "room", False, 1.0),
    ("8", "185119", 0.0, 5.04, "out", "hero", False, 1.0),
    ("9", "185207", 5.5, 4.54, "out", "bed", False, 1.0),
    ("10", "185647", 0.0, 10.04, "out", "bed", False, 1.35),
    ("11", "190048", 0.0, 10.04, "in", "room", False, 1.2),
    ("12", "190728", 0.0, 6.04, "out", "bed", False, 1.0),
]
PRE, POST = 0.30, 0.20
TAIL = 0.12          # each take's own sound trails 120 ms over the next shot (L-cut), no hard audio edges
TAILS = {"9": 0.55}
TRIM = {"2": +2.0, "11": -3.0, "10": +4.0, "3": -6.0}   # per-take level trims from QA pass 1 (inside stays ~3 dB under outside)  # 9 -> 10: the apps' murmur dissolves with the warm glow into the hush before the reveal
# hero hits realigned to the picture (QA pass 3): shot -> [(where the hit is in the take, where it must land)]
REALIGN = {"8": [(3.17, 3.50)]}   # J/L-cut: next place's music+ambience leads the picture cut, the old one trails it
CLOSE = 3.6
# RMS targets (dBFS) per role: quiet beds, hero hits louder but never jumping
TARGET = {"walk_far": -29, "walk_close": -28, "room": -25, "hero": -26, "bed": -27}
STEP_DB = {"walk_far": -36, "walk_close": -32}   # synced snow steps: soft, under everything else
WIND_OUT_DB, WIND_IN_DB = -41, -50
MUSIC_DB = -38   # background music: well under the scene (was the loudest thing)
# CLEAN mode (client feedback, Dec 4): the takes' own AI audio sounded echoey/phasey ("novelita de TikTok") and the
# synthetic snow steps sounded wrong -> no take audio and no steps. Clean bed = instrumental music + very low
# ambience, and one clean designed SFX per action. NOMUSIC=1 leaves the music out (to add Home Alone in Instagram).
import os as _os
CLEAN = _os.environ.get("CLEAN", "1") == "1"
NOMUSIC = _os.environ.get("NOMUSIC", "0") == "1"
LUFS = -16.0 if CLEAN else -14.5
if CLEAN:
    MUSIC_DB = -30   # client: still too loud -> music further under, master at -16 LUFS
# Event SFX, one per visual event (benchmark: "SFX carry events"; restraint): (file, shot, time in shot, gain dB)
# time = where the sound's transient must land; each file's own transient is detected and aligned to it.
SFXA = HERE / "audio"; MK = SFXA / "mixkit_sfx"
EVENTS = [
    (SFXA / "puerta.mp3", "3", 0.10, -8),          # door latch + sign creak: Locky shuts the world out
    (MK / "dazzle_birds.mp3", "4", 1.98, -6),      # dizzy stars after the smack
    (MK / "pop.mp3", "9", 1.45, -12), (MK / "pop.mp3", "9", 1.85, -13), (MK / "pop.mp3", "9", 2.25, -14),   # "?" pops
    (MK / "boing.mp3", "8", 3.52, -10),            # TikTok's legs sticking out
    (SFXA / "mareo.mp3", "8", 4.00, -9),           # the dizzy stars in the footage
    (SFXA / "brillo.mp3", "10", 0.35, -5),          # the glow swells into the reveal
    (MK / "fairy_sparkle.mp3", "10", 1.20, -10),   # first sparkles around the card
    (MK / "sparkle_touch.mp3", "11", 5.00, -8),    # Locky's happy blink + heart
    (MK / "glitter.mp3", "12", 3.30, -8),          # the card appears above the dome
    (SFXA / "logo.mp3", "close", 1.45, -9),        # logo
]
if NOMUSIC:   # client: "no le sacaste toda la música" -> the tonal jingles go too
    EVENTS = [e for e in EVENTS if e[0].name not in ("brillo.mp3", "logo.mp3", "glitter.mp3", "fairy_sparkle.mp3",
                                                      "sparkle_touch.mp3")]
if CLEAN:   # actions that only the take audio used to carry (times measured on the picture, at authored speed)
    VQ = SFXA / "vidiq"
    EVENTS += [
        (SFXA / "splat.mp3", "4", 1.84, -7),           # YouTube smacks into the window (motion stops at 1.86)
        (SFXA / "paracaidas.mp3", "6", 0.75, -15),     # parachute canopy opens (closed at 0.5 s, open at 1.0 s)
        (VQ / "soft_impact_heavy.wav", "6", 2.75, -13), # Instagram bumps the glass dome (arms up, canopy collapses)
        (VQ / "slide_whistle.wav", "6", 8.55, -15),    # slips off the side of the dome...
        (VQ / "soft_impact_heavy.wav", "6", 9.30, -9), # ...and drops out of frame into the snow
        (VQ / "soft_impact_heavy.wav", "8", 3.50, -7), # TikTok hits the ground (motion peak 3.50)
    ]
# music dips (shot, t0, t1, dB): hits read through, "do not disturb" hush, the reveal breathes
DUCKS = [("3", 0.0, 3.0, -6), ("4", 1.75, 2.35, -6), ("6", 1.85, 2.40, -5), ("8", 3.4, 4.0, -5), ("10", 0.0, 1.4, -2)]
if CLEAN:   # dips only where a hit must read; the door hush stays
    DUCKS = [("3", 0.0, 3.0, -5), ("4", 1.75, 2.35, -4), ("6", 2.65, 3.10, -4), ("6", 9.15, 9.85, -4),
             ("8", 3.4, 4.0, -4)]
# outside shots faster (client feedback); rescale every per-shot time that was authored at the old speed
RESPEED = {"1a": 1.35, "1c": 1.1, "6": 1.6, "8": 1.4, "9": 1.2, "10": 1.8, "12": 1.3}
_F = {}
for _k, _sh in enumerate(SHOTS):
    if _sh[0] in RESPEED:
        _F[_sh[0]] = _sh[7] / RESPEED[_sh[0]]; SHOTS[_k] = _sh[:7] + (RESPEED[_sh[0]],)
EVENTS = [(fp, n, tt * _F.get(n, 1.0), g) for fp, n, tt, g in EVENTS]
DUCKS = [(n, a * _F.get(n, 1.0), b * _F.get(n, 1.0), g) for n, a, b, g in DUCKS]
REALIGN = {n: [(a * _F.get(n, 1.0), b * _F.get(n, 1.0)) for a, b in v] for n, v in REALIGN.items()}


def load(path, a=0.0, d=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a else []) + (["-t", str(d)] if d else []) + \
          ["-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
    if d:
        n = int(round(d * SR)); y = np.pad(y, (0, max(0, n - len(y))))[:n]
    return y


def movavg(x, n):
    """Centred moving average ('same' length) via cumulative sum: O(N) instead of np.convolve's O(N*n)."""
    n = max(1, int(n)); c = np.cumsum(np.r_[np.zeros(n // 2 + 1), x, np.zeros(n - n // 2)])
    return (c[n:n + len(x)] - c[:len(x)]) / n


def rms_db(y):
    return 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)


def gain_to(y, db):
    return y * 10 ** ((db - rms_db(y)) / 20) if np.any(y) else y


def lp(y, hz, order=4):
    return sosfilt(butter(order, hz, "low", fs=SR, output="sos"), y)


def hp(y, hz, order=2):
    return sosfilt(butter(order, hz, "high", fs=SR, output="sos"), y)


def fade(y, a=0.03, b=0.03):
    na, nb = int(a * SR), int(b * SR)
    if na: y[:na] *= np.linspace(0, 1, na)
    if nb: y[-nb:] *= np.linspace(1, 0, nb)
    return y


def shelf_high(y, hz=7000, db=2.5):
    return y + (10 ** (db / 20) - 1) * hp(y, hz, 2)


def realign(y, moves, win=0.22):
    """Move a hit inside the take: lift a window around src, duck it there, drop it at dst (same sound, on the frame)."""
    for src, dst in moves:
        a0, a1 = int((src - win / 2) * SR), int((src + win / 2) * SR)
        seg = y[a0:a1].copy(); env = np.hanning(len(seg)) ** 0.5
        y[a0:a1] -= seg * env * 0.85
        b0 = int((dst - win / 2) * SR); y[b0:b0 + len(seg)] += (seg * env)[: max(0, len(y) - b0)]
    return y


def step_variants():
    v = []
    for f in ("paso1.mp3", "paso2.mp3"):
        s = load(HERE / "audio" / f)
        s = s[np.argmax(np.abs(s) > 0.02 * np.abs(s).max()):][: int(0.35 * SR)]   # start on the transient, short
        s = hp(fade(s, 0.002, 0.08), 120)
        for st in (-1.5, 0.0, 1.5):
            v.append(librosa.effects.pitch_shift(s, sr=SR, n_steps=st))
    return v


def snow_pats(n=6, seed=3):
    """Dry little snow steps (no room, no hiss): a 70 ms band-passed noise crunch over a tiny low 'pat'."""
    r = np.random.default_rng(seed); out = []
    for k in range(n):
        L = int(0.09 * SR); t = np.arange(L) / SR
        env = (1 - np.exp(-t / 0.003)) * np.exp(-t / (0.022 + 0.006 * r.random()))
        grain = r.standard_normal(L) * (r.random(L) < 0.35)                  # granular = crunchy snow
        crunch = lp(hp(grain, 900 + 300 * r.random(), 2), 4200 + 800 * r.random(), 2) * env
        pat = np.sin(2 * np.pi * (110 + 25 * r.random()) * t) * np.exp(-t / 0.018) * 0.6
        out.append(fade(crunch + pat, 0.001, 0.02))
    return out


def plants(src, a, d):
    out = subprocess.run([sys.executable, "-I", str(HERE / "pasos_detect.py"), str(O / f"{src}.mp4"), str(a), str(d)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["todos"]


def main(vin, vout):
    rng = np.random.default_rng(7)
    steps = snow_pats() if CLEAN else step_variants()
    durs = [round(sh[3] / sh[7] * FPS) / FPS for sh in SHOTS]
    total = sum(durs) + CLOSE
    N = int(round(total * SR))
    take, foley = np.zeros(N), np.zeros(N)
    # --- place envelopes with J/L-cut crossfades only where the place changes --------------------------
    places = [sh[4] for sh in SHOTS] + ["out"]           # ambience: the close fades out on the snowy night
    # music zones: outside sneaky / inside cozy / festive from the snow angels to the end
    mzones = [("fest" if sh[0] == "12" else sh[4]) for sh in SHOTS] + ["fest"]
    if CLEAN:   # client: "still ugly" -> the theme switching on every in/out cut (8 switches) was the main offender
        names_ = [sh[0] for sh in SHOTS]; rv = names_.index("10")
        mzones = ["out"] * rv + ["fest"] * (len(SHOTS) - rv) + ["fest"]
    bounds = np.cumsum([0.0] + durs + [CLOSE])
    def envelopes(zs, keys, PRE=PRE, POST=POST):
        e = {k: np.zeros(N) for k in keys}
        for k, pl in enumerate(zs):
            e[pl][int(round(bounds[k] * SR)):int(round(bounds[k + 1] * SR))] = 1.0
        for k in range(1, len(zs)):
            if zs[k] != zs[k - 1]:
                c = int(round(bounds[k] * SR)); a0, a1 = c - int(PRE * SR), c + int(POST * SR)
                ramp = np.linspace(0, 1, a1 - a0)
                e[zs[k]][a0:a1] = ramp; e[zs[k - 1]][a0:a1] = 1 - ramp
        return e
    env = envelopes(places, ("out", "in"))
    menv = envelopes(mzones, ("out", "in", "fest"), *((1.0, 0.6) if CLEAN else (PRE, POST)))
    # --- continuous beds: each place's music only advances while that place is heard ------------------
    music = {"out": load(HERE / "audio" / "Sneaky_Snitch.mp3"), "in": load(HERE / "audio" / "mixkit_503.mp3"),
             "fest": load(HERE / "audio" / "mixkit_510.mp3")}
    wind = load(HERE / "audio" / "viento.mp3"); wind = np.tile(wind, int(np.ceil(N / len(wind))) + 1)[:N]
    bed_src = {"out": hp(wind, 80), "in": lp(wind, 350)}
    mus, bed = np.zeros(N), np.zeros(N)
    for pl in ("out", "in", "fest"):
        m = music[pl]; m = m[np.argmax(np.abs(m) > 0.01):]
        m = np.tile(m, 3)
        # slow level ride: each theme at a steady short-term level (stem QA C: up to 10 dB swings at re-entries)
        win = int(1.5 * SR); e = np.sqrt(movavg(m ** 2, win)) + 1e-6
        edb = 20 * np.log10(e); ref = np.median(edb)
        m = m * 10 ** (np.clip(ref - edb, -8, 8) * (0.3 if CLEAN else 0.8) / 20)
        m = gain_to(m, MUSIC_DB + (2 if pl == "fest" else 0))   # the festive ending sits a bit forward
        beats = librosa.frames_to_samples(librosa.beat.beat_track(y=m[::2][: 120 * SR // 2], sr=SR // 2)[1]) * 2
        # each run of this zone resumes the theme on a beat, with the beat landing on the picture cut
        on = menv[pl] > 0; d = np.diff(np.r_[0, on.astype(np.int8), 0]); runs = zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])
        ptr = 0
        for r0, r1 in runs:
            cut = r0 + int((1.0 if CLEAN else PRE) * SR) if r0 > 0 else r0
            nb = beats[beats >= ptr + (cut - r0)]
            if len(nb):
                ptr = int(nb[0]) - (cut - r0)
            seg = m[ptr:ptr + (r1 - r0)]
            mus[r0:r0 + len(seg)] += menv[pl][r0:r0 + len(seg)] * seg
            ptr += r1 - r0
    for pl in ("out", "in"):
        if not CLEAN:   # the wind bed is a constant hiss: out in the clean mix
            bed += env[pl] * gain_to(hp(bed_src[pl].copy(), 70, 4), WIND_OUT_DB if pl == "out" else WIND_IN_DB)
    # closing: inside music a touch up, everything fades to silence at the very end
    c0 = int(round(bounds[-2] * SR)); n = N - c0
    lift = np.ones(N); lift[c0:] = np.linspace(1, 10 ** (3 / 20), n)
    tailfade = np.ones(N); tailfade[-int(2.2 * SR):] = np.linspace(1, 0, int(2.2 * SR)) ** 1.3
    mus *= lift * tailfade; bed *= tailfade
    # --- the takes: their own per-cut music removed, foley kept, levelled by role ----------------------
    log = []
    for (name, src, a, d_src, place, role, walking, speed), d, t0 in zip(SHOTS, durs, bounds):
        if CLEAN:
            if walking:   # client: "un poquito de pisaditas": dry, soft, on the detected foot plants
                pl_t = [tp / speed for tp in plants(src, a, d_src) if tp / speed < d - 0.05]
                for tp in pl_t:
                    st_ = gain_to(steps[rng.integers(len(steps))].copy(), STEP_DB[role] - 2 + rng.uniform(-1.5, 1.0))
                    j = max(0, int(round((t0 + tp) * SR)))
                    foley[j:j + len(st_)] += st_[: max(0, N - j)]
                log.append((name, len(pl_t)))
            continue
        tail = TAILS.get(name, TAIL)
        y = gain_to(load(O / f"{src}.mp4", a, d_src + tail * speed), TARGET[role] + TRIM.get(name, 0.0))  # level, then strip its music
        if speed != 1.0:
            y = librosa.effects.time_stretch(y, rate=speed)
        n = int(round((d + tail) * SR)); y = np.pad(y, (0, max(0, n - len(y))))[:n]
        if name in REALIGN:
            y = realign(y, REALIGN[name])
        H, P = librosa.effects.hpss(y, margin=2.0)
        y = H * 10 ** (-35 / 20) + P * (10 ** (-15 / 20) if walking else 1.0)   # -35: no per-take music left (stem QA B)
        y = hp(y, 70, 4)                                   # rumble out: phones can't play it, it only eats headroom
        y = lp(y, 6000, 2) if place == "in" else shelf_high(y)   # inside warm, outside a bit of cold air
        y = fade(y, 0.03, tail)                            # L-cut tail fades out over the next shot
        i0 = int(round(t0 * SR)); y = y[: max(0, N - i0)]; take[i0:i0 + len(y)] += y
        if walking:
            pl_t = [tp / speed for tp in plants(src, a, d_src) if tp / speed < d - 0.05]
            for tp in pl_t:
                s = steps[rng.integers(len(steps))].copy()
                s = gain_to(s, STEP_DB[role] + rng.uniform(-2, 1.5))
                if role == "walk_far":
                    s = lp(s, 4500)
                j = max(0, int(round((t0 + tp) * SR)) - int(0.005 * SR))
                foley[j:j + len(s)] += s[: max(0, N - j)]
            log.append((name, len(pl_t)))
    # dialogue-style leveler on the takes stem: evens out quiet heads/loud tails across cuts (QA pass 1),
    # corrects 60% of the deviation, max +-6 dB, slow (0.4 s window, 0.3 s smoothing) so hits keep their punch
    win = int(0.4 * SR); e = np.sqrt(movavg(take ** 2, win)) + 1e-6
    edb = 20 * np.log10(e); ref = np.median(edb[edb > -60])
    g = np.clip(0.6 * (ref - edb), -6, 6); g[edb < -60] = 0
    sm = int(0.3 * SR); g = movavg(g, sm)
    take *= 10 ** (g / 20) if not CLEAN else 1.0
    starts = {sh[0]: t for sh, t in zip(SHOTS, bounds)}; starts["close"] = bounds[-2]
    # music ducks, smoothed
    dk = np.zeros(N)
    for name_, a_, b_, db_ in DUCKS:
        dk[int((starts[name_] + a_) * SR):int((starts[name_] + b_) * SR)] = db_
    sm = int(0.12 * SR); dk = movavg(dk, sm); mus *= 10 ** (dk / 20)
    # event SFX aligned on their own transient
    sfx = np.zeros(N); placed = []; own = []
    for fpath, name_, tt, db_ in EVENTS:
        z = load(fpath); z = hp(z, 90, 2)
        env = librosa.onset.onset_strength(y=z[: int(2.5 * SR)], sr=SR, hop_length=256)
        on = int(np.argmax(env) * 256)                                # the sound's strongest transient
        z = gain_to(z, -24 + db_)
        j = int((starts[name_] + tt) * SR) - on
        z = z[max(0, -j):]; j = max(0, j); z = z[: max(0, N - j)]
        sfx[j:j + len(z)] += fade(z.copy(), 0.002, 0.15); own.append((j, fade(z.copy(), 0.002, 0.15)))
        placed.append((fpath.name, name_, round(starts[name_] + tt, 2)))
    # verify each event on the isolated SFX stem (same measure as QA) and nudge the residual offset
    fixed = np.zeros(N)
    for k_ev, ((fname, name_, tt0), (fpath, _n, tt, db_)) in enumerate(zip(placed, EVENTS)):
        # measured on THIS event's own signal: neighbours (splat->dazzle, slide->thud) no longer pull it off
        oj, oz = own[k_ev]
        w0 = int((tt0 - 0.3) * SR); w = np.zeros(int(0.6 * SR))
        a_, b_ = max(w0, oj), min(w0 + len(w), oj + len(oz))
        if b_ > a_: w[a_ - w0:b_ - w0] = oz[a_ - oj:b_ - oj]
        env = librosa.onset.onset_strength(y=w, sr=SR, hop_length=128)
        off = int(round((tt0 - 0.3 + np.argmax(env) * 128 / SR - tt0) * SR))
        z = load(fpath); z = hp(z, 90, 2); envz = librosa.onset.onset_strength(y=z[: int(2.5 * SR)], sr=SR, hop_length=256)
        z = gain_to(z, -24 + db_); j = int(tt0 * SR) - int(np.argmax(envz) * 256) - off
        z = z[max(0, -j):]; j = max(0, j); z = z[: max(0, N - j)]; fixed[j:j + len(z)] += fade(z.copy(), 0.002, 0.15)
    sfx = fixed
    import json as _j
    (HERE / "final" / "eventos_sfx.json").write_text(_j.dumps(placed))
    ceil = np.zeros(N); gk, lv = [], []
    for k in range(len(bounds) - 2):
        a0, a1 = int(bounds[k] * SR), int(bounds[k + 1] * SR)
        sc = 20 * np.log10(np.sqrt(np.mean((take[a0:a1] + foley[a0:a1]) ** 2)) + 1e-9)
        mu = 20 * np.log10(np.sqrt(np.mean(mus[a0:a1] ** 2)) + 1e-9)
        gk.append(float(np.clip((sc - 3) - mu, -6, 0))); lv.append(mu)
    # music level continuity across cuts (stem QA C): resulting levels may differ <= 3 dB shot to shot;
    # only ever lowers the louder side, so the music still never rises above the scene
    for _ in range(20):
        for k in range(1, len(gk)):
            a, b = lv[k - 1] + gk[k - 1], lv[k] + gk[k]
            if a - b > 3: gk[k - 1] -= (a - b - 3)
            elif b - a > 3: gk[k] -= (b - a - 3)
    for k in range(len(gk)):
        ceil[int(bounds[k] * SR):int(bounds[k + 1] * SR)] = max(gk[k], -10) if not CLEAN else 0.0
    sm = int(0.4 * SR); ceil = movavg(ceil, sm); mus *= 10 ** (ceil / 20)
    if NOMUSIC:
        mus[:] = 0.0
    mix = take + foley + bed + mus + sfx
    if len(sys.argv) > 3:   # optional: dump stems for analysis
        np.savez_compressed(sys.argv[3], take=take.astype(np.float32), foley=foley.astype(np.float32),
                            bed=bed.astype(np.float32), mus=mus.astype(np.float32), sfx=sfx.astype(np.float32),
                            bounds=np.array(bounds), menv_out=menv["out"].astype(np.float32),
                            menv_in=menv["in"].astype(np.float32), menv_fest=menv["fest"].astype(np.float32))
    # master: gentle bus level, then true-peak-safe limiting and loudness by ffmpeg
    wav = HERE / "final" / "_contraste.wav"
    import wave
    pcm = np.clip(mix / max(1e-9, np.abs(mix).max()) * 0.7, -1, 1)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())
    # two-pass loudness (audio-mixing-mastering skill): measure, then apply a linear correction to -15 LUFS / -1.5 dBTP
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(wav), "-af",
                           "loudnorm=I=%s:TP=-1.5:LRA=11:print_format=json" % LUFS + "", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rfind("{"):meas.rfind("}") + 1])
    ln = ("loudnorm=I=" + str(LUFS) + ":TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:"
          "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}").format(**m)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vin, "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-af", ln + ",aresample=192000,alimiter=limit=0.82:level=disabled,aresample=48000,aformat=channel_layouts=stereo",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", vout], check=True)
    wav.unlink()
    print("steps placed:", log, "->", vout)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
