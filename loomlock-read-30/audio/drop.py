# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "librosa>=0.10", "numba>=0.60", "llvmlite>=0.43", "soundfile"]
# ///
import numpy as np, librosa
y, sr = librosa.load("music/chapter.mp3", sr=22050, mono=True)
hop = 220
rms = librosa.feature.rms(y=y, frame_length=882, hop_length=hop)[0]
low = librosa.feature.rms(y=librosa.effects.preemphasis(y, coef=-0.97), frame_length=882, hop_length=hop)[0]
t = np.arange(len(rms)) * hop / sr
for a in np.arange(6.6, 8.6, 0.04):
    i = int(a * sr / hop); print(f"{a:.2f} {20*np.log10(rms[i]+1e-9):6.1f} {20*np.log10(low[i]+1e-9):6.1f}")
