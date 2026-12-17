"""Reel 4, "Yep, that's me" cut: the trend audio (voice 0.86-5.38 s, music from 5.56 s at 126.6 BPM)
plus SFX placed on the meme time map (scene.html, MSEG).
usage: python3 mix_meme.py <trend audio> <sfx_dir> <out_dir>"""
import sys, subprocess, numpy as np
SR, FPS = 48000, 30
src_path, sfx_dir, out = sys.argv[1:4]
def _load(p):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
MB0, MBP = 195.33, 14.217
KB = lambda k: MB0 + MBP * k
TOTAL = round(KB(30) + 95)
MSEG = [(0, 11, 238, 250), (11, 180, 250, 250), (180, KB(0), 250, 8), (KB(0), KB(1), 8, 26), (KB(1), KB(2.5), 26, 48),
        (KB(2.5), KB(4.5), 48, 60), (KB(4.5), KB(6), 60, 66), (KB(6), KB(8), 70, 98), (KB(8), KB(15.5), 99, 196),
        (KB(15.5), KB(16), 200, 208), (KB(16), KB(22), 208, 290), (KB(22), KB(27), 302, 360), (KB(27), KB(30), 360, 404),
        (KB(30), TOTAL, 433, 525)]
def out_of(s):  # story frame -> output frame (first forward segment that contains it, rewind excluded)
    for o0, o1, s0, s1 in MSEG:
        if o0 >= KB(0) - 1 and s0 <= s <= s1: return o0 + (s - s0) / (s1 - s0) * (o1 - o0)
    raise ValueError(s)
n = int(round(TOTAL / FPS * SR)); tt = np.arange(n) / SR
raw = _load(src_path)
# voice part of the trend audio plays as is; the music waits until Locky dives into the phone and the feed
# starts (KB(6), the flash), so the beat drops with the videos. Until then only a soft clock tick per beat.
BEATS = 60 / 126.6; M0 = 5.5635
i_v = int(M0 * SR); voice = raw[:i_v].copy(); fv = int(0.03 * SR); voice[-fv:] *= np.linspace(1, 0, fv)[:, None]
# the TikTok export stops at 14.93 s: at beat 19 jump back 8 beats (same spot in the phrase), 15 ms crossfade
T_SPLICE = M0 + 19 * BEATS; JUMP = 8 * BEATS
i_s, i_j = int(T_SPLICE * SR), int(JUMP * SR)
xf = int(0.015 * SR); w = np.linspace(0, 1, xf)[:, None]
loop = raw[i_s - i_j:i_s]; rm = raw[:i_s].copy()
for _ in range(3):  # each pass jumps back 8 beats again, so the track lasts as long as the video needs
    head = rm[-xf:].copy(); rm = np.vstack([rm, loop]); rm[len(rm) - len(loop) - xf:len(rm) - len(loop)] = head * (1 - w) + raw[i_s - i_j - xf:i_s - i_j] * w
mtrack = rm[i_v:].copy(); fi = int(0.01 * SR); mtrack[:fi] *= np.linspace(0, 1, fi)[:, None]
T_DROP = KB(8) / FPS
mus = np.zeros((n, 2), np.float32); mus[:len(voice)] += voice
i_d = int(T_DROP * SR); L = min(len(mtrack), n - i_d); mus[i_d:i_d + L] += mtrack[:L]
f = int(0.35 * SR); mus[-f:] *= np.linspace(1, 0, f)[:, None] ** 2   # gentle tail at the end
def tick(hi=1.0):
    from scipy.signal import butter, sosfilt
    nn = int(0.06 * SR); r = np.random.default_rng(7); w = r.standard_normal((nn, 1)).astype(np.float32)
    w = sosfilt(butter(2, [2500 * hi, 7000 * hi], 'band', fs=SR, output='sos'), w, axis=0)
    e = np.exp(-np.arange(nn) / SR * 90)[:, None]; return np.repeat(w * e * 0.5, 2, axis=1).astype(np.float32)
for k in range(0, 8):  # tick, tock... while he is still "just checking the time"
    t0 = int(KB(k) / FPS * SR); tk = tick(1.0 if k % 2 == 0 else 0.8); e = min(n, t0 + len(tk)); mus[t0:e] += tk[:e - t0] * 0.9
PEAK = {'600': .119, '1490': .725, '772': .517, '2364': .047, '2894': .082, '746': .051, '395': .80, '2155': .137, '2344': .106, '2149': .203}
def crash(dur=1.6):
    from scipy.signal import butter, sosfilt
    r = np.random.default_rng(1); nn = int(dur * SR); w = r.standard_normal((nn, 2)).astype(np.float32)
    w = sosfilt(butter(2, [3500, 14000], 'band', fs=SR, output='sos'), w, axis=0)
    return (w * np.exp(-np.arange(nn) / SR * 3.2)[:, None] * np.minimum(1, np.arange(nn) / 40)[:, None] * 0.9).astype(np.float32)
story = [(26, '2364', .45), (75, '2894', .55), (90, '1490', .7), (99, '395', .35), (157, '772', .7), (157, 'crash', .35),
         (206, '1490', .6), (209, '746', .5), (239, '2149', .55),
         (360, '772', .9), (360, 'crash', .45), (363, '2344', .5), (434, '2344', .3), (463, '2364', .5)]
events = [(out_of(s), i, g) for s, i, g in story] + [(KB(0) - 1, '1490', .5)]  # rewind whoosh lands on "situation" -> beat 1
fx = np.zeros((n, 2), np.float32); hits = []
for fo, id_, g in events:
    a = crash() if id_ == 'crash' else _load(f'{sfx_dir}/{id_}.mp3'); pk = 0 if id_ == 'crash' else PEAK[id_]
    st = int((fo / FPS - pk) * SR); a = a * g; s0 = max(0, st); a = a[s0 - st:]; e = min(n, s0 + len(a)); fx[s0:e] += a[:e - s0]
    hits.append(fo / FPS)
# light duck (-3 dB) on the music under the hits; never during the voice
duck = np.ones(n)
for t0 in hits:
    if t0 > T_DROP: duck = np.minimum(duck, 1 - 0.3 * np.clip(1 - np.abs(tt - t0 - 0.05) / 0.18, 0, 1))
music = mus * duck[:, None]
def write(p, a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=a.astype(np.float32).tobytes())
write(f'{out}/music.wav', music); write(f'{out}/sfx.wav', fx)
print('events (out frame):', [(round(fo, 1), i) for fo, i, _ in events])
