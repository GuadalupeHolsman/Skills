# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
"""Measure each music bed: tempo, beat times, and loudness per half second (to find drops and endings)."""
import json, sys, numpy as np, librosa
for name in sys.argv[1:]:
    y, sr = librosa.load(f"music/{name}.mp3", sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
    rms = librosa.feature.rms(y=y, frame_length=11025, hop_length=11025)[0]
    db = (20 * np.log10(rms + 1e-9)).round(1)
    json.dump({"tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b), 3) for b in beats]}, open(f"music/{name}_beats.json", "w"))
    per = np.diff(beats)
    print(name, "tempo", np.round(np.atleast_1d(tempo)[0], 1), "beats", len(beats), "first", np.round(beats[:4], 3), "median per", round(float(np.median(per)), 4))
    print("   dB/0.5s:", " ".join(f"{d:.0f}" for d in db))
