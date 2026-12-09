"""Reel 4 audio: music at 124 BPM aligned to the cut + SFX on contact frames.
usage: python3 mix.py <music.mp3> <sfx_dir> <out_dir> [src_bpm]
writes music.wav, sfx.wav (48 kHz stereo float) and a report of the beat alignment."""
import os
import sys, subprocess, numpy as np, json
import librosa
from scipy.signal import butter, sosfilt

SR = 48000; FPS = 30; TOTAL = 537; DROP_F = 360; BPM = 124.0
BEAT = 60 / BPM; LOOP = 37 * BEAT          # 17.903 s: whole beats, so the music loops on the grid
DUR = TOTAL / FPS                           # 17.9 s of video
music_path, sfx_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]

def load(p, sr=SR):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).copy()

# --- tempo of the source, fitted on beat times (robust slope) ---
y, sr = librosa.load(music_path, sr=22050, duration=100)
oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
_, b = librosa.beat.beat_track(onset_envelope=oe, sr=sr, hop_length=256, start_bpm=124, tightness=200)
bt = librosa.frames_to_time(b, sr=sr, hop_length=256)
k = np.arange(len(bt)); slope, icpt = np.polyfit(k, bt, 1)
src_bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 60 / slope
while src_bpm > 160: src_bpm /= 2
while src_bpm < 90: src_bpm *= 2
ratio = BPM / src_bpm
# stretch (pitch kept)
st = subprocess.run(['ffmpeg', '-v', 'error', '-i', music_path, '-filter:a', f'atempo={ratio:.6f}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
m = np.frombuffer(st, np.float32).reshape(-1, 2).copy()
# beat grid in the stretched track
bts = (icpt + k * slope) / ratio
# downbeat phase: the phase (mod 4) with the most onset energy
mono = librosa.resample(m.mean(1), orig_sr=SR, target_sr=22050)
oe2 = librosa.onset.onset_strength(y=mono, sr=22050, hop_length=256)
def oe_at(t): i = int(t * 22050 / 256); return oe2[i] if 0 <= i < len(oe2) else 0
phase = max(range(4), key=lambda p: sum(oe_at(t) for t in bts[p::4]))
downs = bts[phase::4]
# drop: the downbeat (>=13 s in, room for the intro) with the largest rise in loudness over the next bar vs the bar before
rms = librosa.feature.rms(y=mono, hop_length=512)[0]; rt = librosa.frames_to_time(np.arange(len(rms)), sr=22050, hop_length=512)
def bar_e(t0, t1): s = (rt >= t0) & (rt < t1); return rms[s].mean() if s.any() else 0
MIN_DROP = float(os.environ.get("MIN_DROP", 13))  # seconds into the (stretched) track; raise it for tracks with a long intro
cands = [d for d in downs if d > MIN_DROP and d + 8 < len(m) / SR]
d = max(cands, key=lambda d: bar_e(d, d + 4 * BEAT) - 0.6 * bar_e(d - 4 * BEAT, d))
t_drop = DROP_F / FPS
off = d - t_drop                         # source time = reel time + off

n = int(round(DUR * SR)); tt = np.arange(n) / SR
# fine phase: shift so the track's onsets sit on the reel's beat grid
_oe = librosa.onset.onset_strength(y=mono, sr=22050, hop_length=128); _fr = 22050 / 128
_grid = t_drop + np.arange(-24, 12) * BEAT; _grid = _grid[(_grid > .2) & (_grid < DUR - .2)]
def _sc(o): return np.mean([_oe[max(0, int((g + off + o) * _fr) - 2):int((g + off + o) * _fr) + 3].max() for g in _grid])
_offs = np.linspace(-BEAT / 2, BEAT / 2, 81); off += _offs[int(np.argmax([_sc(o) for o in _offs]))]
def src(t):
    i = np.clip((t * SR).astype(int), 0, len(m) - 1); return m[i]
# section 11 (from 14.57 s) uses the music one loop earlier, so the end flows straight into the start
t11 = 433 / FPS
mus = np.where((tt < t11)[:, None], src(tt + off), src(tt + off - LOOP))

def lowpass(x, fc):
    sos = butter(2, fc, 'low', fs=SR, output='sos'); return sosfilt(sos, x, axis=0)
def env(t, pts):  # piecewise-linear gain envelope [(t, g), ...]
    ts, gs = zip(*pts); return np.interp(t, ts, gs)[:, None]
light = lowpass(mus, 1100) * 1.25
# "groove liviano" in 01-03 and 11, full groove from 04, break in 08, drop in 09, cut in 10
t04, t08, t10 = 99 / FPS, 302 / FPS, 404 / FPS
wl = env(tt, [(0, 1), (t04 - .05, 1), (t04, 0), (t11, 0), (t11 + .02, 1), (DUR, 1)])
full = mus * (1 - wl) + light * wl
# break: progressive low-pass + dip
brk = np.zeros(n, bool); brk[(tt >= t08) & (tt < t_drop)] = True
x = full.copy(); seg = (tt >= t08) & (tt < t_drop)
lp = lowpass(full, 500); g = env(tt, [(t08, 0), (t08 + .4, 1), (t_drop - .02, 1), (t_drop, 0)])
x = x * (1 - g) + lp * 0.55 * g
# cut in 10 (the deadpan): silence with 1-frame fades
cut = env(tt, [(0, 1), (t10 - .02, 1), (t10, 0), (t11 - .01, 0), (t11, 1), (DUR, 1)])
x = x * cut
music = x * 0.5

# --- SFX ---
def sfx(id_): return load(f'{sfx_dir}/{id_}.mp3')
PEAK = {'600': .119, '1490': .725, '772': .517, '2364': .047, '2894': .082, '746': .051, '395': .80, '566': 3.01, '2155': .137, '2344': .106, '2149': .203}
def crash(dur=1.6):
    r = np.random.default_rng(1); nn = int(dur * SR); w = r.standard_normal((nn, 2)).astype(np.float32)
    from scipy.signal import butter as b2
    w = sosfilt(b2(2, [3500, 14000], 'band', fs=SR, output='sos'), w, axis=0)
    e = np.exp(-np.arange(nn) / SR * 3.2)[:, None]; a = np.minimum(1, np.arange(nn) / 40)[:, None]
    return (w * e * a * 0.9).astype(np.float32)
def tom_roll(t0, t1):
    nn = int((t1 - t0) * SR); out = np.zeros((nn, 2), np.float32); t = 0.0; i = 0
    while t < t1 - t0 - 0.02:
        frac = t / (t1 - t0); step = BEAT / (2 if frac < .5 else 4 if frac < .8 else 8)
        L = int(0.18 * SR); s = np.arange(L) / SR
        f0 = 140 - 40 * (i % 3); tone = np.sin(2 * np.pi * (f0 * s + 30 * (1 - np.exp(-s * 25)) / 25)) * np.exp(-s * 18)
        k0 = int(t * SR); seg = out[k0:k0 + L]; seg += (tone[:len(seg)] * (0.35 + 0.5 * frac))[:, None]
        t += step; i += 1
    return out
events = []  # (frame, id or array, gain, peak_offset_s)
def ev(f, id_, g=1.0): events.append((f, id_, g))
ev(26, '2364', .45)                     # 01 Locky lands on top of the phone (on the beat)
ev(41, '600', .8)                       # 02 notification ding
ev(75, '2894', .7)                      # 03 boing (stretch starts)
ev(90, '1490', .9)                      # 03 whoosh peaks on the zoom/flash
ev(99, '395', .45)                      # 04 falling whistle as he enters the feed
ev(157, '772', 1.0); ev(157, 'crash', .5)   # 05 punch-in + cymbal
ev(208, '2364', 1.0); ev(208, '2894', .6); ev(209, '746', .55)  # 06 notification hits head + stars
ev(239, '2149', .7); ev(243, '600', .35)    # 07 clock lands / 9:14 reveal
ev(360, '772', 1.0); ev(360, 'crash', .7); ev(363, '2344', .6)  # 09 drop: landing + scan ring
ev(404, '2155', 1.0)                    # 10 dry hit
ev(434, '2344', .35)                    # 11 scan on the phone
ev(443, '600', .3)                      # 11 notification (ignored)
ev(463, '2364', .55)                    # 11 dismissed
ev(520, '1490', .4)                     # 11 outro: Locky leaps out of frame
fx = np.zeros((n, 2), np.float32)
hits = []
for f, id_, g in events:
    if id_ == 'crash': a = crash(); pk = 0.0
    else: a = sfx(id_); pk = PEAK[id_]
    st_ = int((f / FPS - pk) * SR); a = a * g
    s0 = max(0, st_); a = a[s0 - st_:]; e = min(n, s0 + len(a)); fx[s0:e] += a[:e - s0]
    hits.append(f)
roll = tom_roll(t08, t_drop); k0 = int(t08 * SR); fx[k0:k0 + len(roll)] += roll[:n - k0] * 0.9

# sidechain duck: music dips 6 dB around each hit
duck = np.ones(n)
for f in set(hits):
    t0 = f / FPS; duck = np.minimum(duck, 1 - 0.5 * np.clip(1 - np.abs(tt - t0 - 0.05) / 0.18, 0, 1))
music = music * duck[:, None]
# loop seam: tiny matching fades so the wrap never clicks (identical material on both sides)
fade = int(0.004 * SR); w = np.linspace(0, 1, fade)[:, None]
for arr in (music, fx): arr[:fade] *= w; arr[-fade:] *= w[::-1]

def write(p, a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=a.astype(np.float32).tobytes())
write(f'{out}/music.wav', music); write(f'{out}/sfx.wav', fx)
# beat check: reel beats vs cut frames
cuts = [41, 70, 99, 157, 200, 229, 302, 360, 404, 433]
grid = lambda f: min(abs(f - (DROP_F + i * BEAT * FPS / 2)) for i in range(-60, 30))
json.dump({'src_bpm': src_bpm, 'ratio': ratio, 'drop_src_s': d, 'offset_s': off,
           'cut_offbeat_frames': {c: round(grid(c), 2) for c in cuts}}, open(f'{out}/mix_report.json', 'w'), indent=1)
print(open(f'{out}/mix_report.json').read())
