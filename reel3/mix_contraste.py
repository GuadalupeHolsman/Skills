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

# name, source, in, dur(s), place (out/in), role, walking?
SHOTS = [
    ("1a", "182524", 0.0, 4.21, "out", "walk_far", True),
    ("1b", "182524", 6.96, 3.08, "out", "walk_close", True),
    ("1c", "183112", 3.04, 2.00, "out", "walk_close", True),
    ("2", "182753", 0.0, 5.04, "in", "room", False),
    ("3", "182727", 0.0, 3.00, "in", "room", False),
    ("4", "183112", 0.0, 2.42, "out", "hero", False),
    ("5", "175446", 0.0, 5.04, "in", "room", False),
    ("6", "184135", 0.0, 4.40, "out", "hero", False),
    ("7", "184712", 0.0, 5.04, "in", "room", False),
    ("8", "185119", 0.0, 5.04, "out", "hero", False),
    ("9", "185207", 6.8, 3.24, "out", "bed", False),
    ("10", "185647", 0.0, 10.04, "out", "bed", False),
    ("11", "190048", 0.0, 10.04, "in", "room", False),
    ("12", "190728", 0.0, 6.04, "out", "bed", False),
]
CLOSE = 3.6
# RMS targets (dBFS) per role: quiet beds, hero hits louder but never jumping
TARGET = {"walk_far": -30, "walk_close": -29, "room": -22, "hero": -24, "bed": -29}
STEP_DB = {"walk_far": -36, "walk_close": -32}   # synced snow steps: soft, under everything else
WIND_OUT_DB, WIND_IN_DB = -41, -50
MUSIC_DB = -38   # background music: well under the scene (was the loudest thing)


def load(path, a=0.0, d=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a else []) + (["-t", str(d)] if d else []) + \
          ["-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
    if d:
        n = int(round(d * SR)); y = np.pad(y, (0, max(0, n - len(y))))[:n]
    return y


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


def step_variants():
    v = []
    for f in ("paso1.mp3", "paso2.mp3"):
        s = load(HERE / "audio" / f)
        s = s[np.argmax(np.abs(s) > 0.02 * np.abs(s).max()):][: int(0.35 * SR)]   # start on the transient, short
        s = hp(fade(s, 0.002, 0.08), 120)
        for st in (-1.5, 0.0, 1.5):
            v.append(librosa.effects.pitch_shift(s, sr=SR, n_steps=st))
    return v


def plants(src, a, d):
    out = subprocess.run([sys.executable, "-I", str(HERE / "pasos_detect.py"), str(O / f"{src}.mp4"), str(a), str(d)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["todos"]


def main(vin, vout):
    rng = np.random.default_rng(7)
    steps = step_variants()
    wind = load(HERE / "audio" / "viento.mp3")
    durs = [round(s[3] * FPS) / FPS for s in SHOTS]
    total = sum(durs) + CLOSE
    N = int(round(total * SR))
    take, foley, bed = np.zeros(N), np.zeros(N), np.zeros(N)
    wind_long = np.tile(wind, int(np.ceil(N / len(wind))) + 1)[:N]
    wind_out = hp(wind_long, 80); wind_in = lp(wind_long, 350)
    # two continuous music beds: one for OUTSIDE, one for INSIDE. Each resumes where it left off,
    # so every shot in the same place shares the same running music.
    music = {"out": load(HERE / "audio" / "Sneaky_Snitch.mp3"), "in": load(HERE / "audio" / "mixkit_503.mp3")}
    for k in music:
        m = music[k]; m = m[np.argmax(np.abs(m) > 0.01):]          # skip leading silence
        music[k] = np.tile(m, 3)
        music[k] = gain_to(music[k], MUSIC_DB)
    ptr = {"out": 0, "in": 0}
    mus = np.zeros(N)
    t0 = 0.0
    log = []
    for (name, src, a, d0, place, role, walking), d in zip(SHOTS, durs):
        y = gain_to(load(O / f"{src}.mp4", a, d), TARGET[role])   # level the take first, then strip its music
        H, P = librosa.effects.hpss(y, margin=2.0)
        # H = the take's own (per-cut) music/tonal bed -> removed; P = foley, crackle, impacts -> kept
        y = H * 10 ** (-20 / 20) + P * (10 ** (-15 / 20) if walking else 1.0)
        if place == "in":
            y = lp(y, 6000, 2)     # warmer, closer
        y = fade(y, 0.04, 0.04)
        i0 = int(round(t0 * SR)); take[i0:i0 + len(y)] += y
        if walking:
            pl = plants(src, a, d)
            for k, tp in enumerate(pl):
                s = steps[rng.integers(len(steps))].copy()
                s = gain_to(s, STEP_DB[role] + rng.uniform(-2, 1.5))
                if role == "walk_far":
                    s = lp(s, 4500)
                j = int(round((t0 + tp) * SR)) - int(0.005 * SR)   # transient a hair before the contact frame
                j = max(0, j); foley[j:j + len(s)] += s[: max(0, N - j)]
            log.append((name, len(pl)))
        # wind bed: open outside, occluded through the walls inside
        seg = slice(i0, i0 + int(round(d * SR)))
        w = wind_out[seg] if place == "out" else wind_in[seg]
        w = fade(gain_to(w.copy(), WIND_OUT_DB if place == "out" else WIND_IN_DB), 0.12, 0.12)
        bed[seg] += w
        n = seg.stop - seg.start; m = music[place][ptr[place]:ptr[place] + n].copy(); ptr[place] += n
        mus[seg] += fade(m, 0.15, 0.15)
        t0 += d
    # closing card: wind tail fades to silence
    i0 = int(round(t0 * SR)); n = N - i0
    tail = gain_to(wind_out[i0:N].copy(), WIND_OUT_DB - 4); tail *= np.linspace(1, 0, n) ** 1.5
    bed[i0:] += tail
    # closing card: Locky's warm inside music carries the message, then fades out
    m = music["in"][ptr["in"]:ptr["in"] + n].copy() * 10 ** (3 / 20)
    m[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR)); m[-int(2.2 * SR):] *= np.linspace(1, 0, int(2.2 * SR)) ** 1.3
    mus[i0:] += m
    mix = take + foley + bed + mus
    # master: gentle bus level, then true-peak-safe limiting and loudness by ffmpeg
    wav = HERE / "final" / "_contraste.wav"
    import wave
    pcm = np.clip(mix / max(1e-9, np.abs(mix).max()) * 0.7, -1, 1)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())
    # two-pass loudness (audio-mixing-mastering skill): measure, then apply a linear correction to -15 LUFS / -1.5 dBTP
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(wav), "-af",
                           "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rfind("{"):meas.rfind("}") + 1])
    ln = ("loudnorm=I=-15:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:"
          "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}").format(**m)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vin, "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-af", ln + ",alimiter=limit=0.84:level=disabled,aformat=channel_layouts=stereo",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", vout], check=True)
    wav.unlink()
    print("steps placed:", log, "->", vout)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
