# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
import sys, numpy as np, librosa
from scipy.signal import butter, sosfilt
y, sr = librosa.load(f"music/{sys.argv[1]}.mp3", sr=22050, mono=True)
low = sosfilt(butter(4, 150, "lowpass", fs=sr, output="sos"), y)   # kicks / log drum
env = librosa.onset.onset_strength(y=low, sr=sr, hop_length=110)
t = librosa.times_like(env, sr=sr, hop_length=110)
pk = librosa.util.peak_pick(env, pre_max=20, post_max=20, pre_avg=40, post_avg=40, delta=env.max() * 0.15, wait=30)
a, b = float(sys.argv[2]), float(sys.argv[3])
sel = [round(float(t[p]), 3) for p in pk if a <= t[p] <= b]
print(sel)
d = np.diff(sel); print("diffs", np.round(d, 3))
