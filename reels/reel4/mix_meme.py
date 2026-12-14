"""Reel 4, "Yep, that's me" cut: the trend audio (voice 0.86-5.38 s, music from 5.56 s at 126.6 BPM)
plus SFX placed on the meme time map (scene.html, MSEG).
usage: python3 mix_meme.py <trend audio> <sfx_dir> <out_dir>"""
import sys, subprocess, numpy as np
SR, FPS, TOTAL = 48000, 30, 448
src_path, sfx_dir, out = sys.argv[1:4]
def _load(p):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
MB0, MBP = 166.9, 14.217
KB = lambda k: MB0 + MBP * k
MSEG = [(0, 11, 238, 250), (11, 152, 250, 250), (152, KB(0), 250, 8), (KB(0), KB(1), 8, 26), (KB(1), KB(3), 26, 62),
        (KB(3), KB(5), 70, 98), (KB(5), 272, 99, 155), (272, KB(8), 200, 208), (KB(8), KB(11), 208, 290),
        (KB(11), KB(13), 318, 360), (KB(13), KB(16), 360, 404), (KB(16), KB(17), 433, 455), (KB(17), TOTAL, 455, 500)]
def out_of(s):  # story frame -> output frame (first forward segment that contains it, rewind excluded)
    for o0, o1, s0, s1 in MSEG:
        if o0 >= KB(0) - 1 and s0 <= s <= s1: return o0 + (s - s0) / (s1 - s0) * (o1 - o0)
    raise ValueError(s)
n = int(round(TOTAL / FPS * SR)); tt = np.arange(n) / SR
mus = _load(src_path)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
# the TikTok export ends hard at 14.93 s: 20 ms fade so it never clicks
f = int(0.02 * SR); mus[-f:] *= np.linspace(1, 0, f)[:, None]
PEAK = {'600': .119, '1490': .725, '772': .517, '2364': .047, '2894': .082, '746': .051, '395': .80, '2155': .137, '2344': .106, '2149': .203}
def crash(dur=1.6):
    from scipy.signal import butter, sosfilt
    r = np.random.default_rng(1); nn = int(dur * SR); w = r.standard_normal((nn, 2)).astype(np.float32)
    w = sosfilt(butter(2, [3500, 14000], 'band', fs=SR, output='sos'), w, axis=0)
    return (w * np.exp(-np.arange(nn) / SR * 3.2)[:, None] * np.minimum(1, np.arange(nn) / 40)[:, None] * 0.9).astype(np.float32)
story = [(26, '2364', .45), (41, '600', .55), (75, '2894', .55), (90, '1490', .7), (99, '395', .35),
         (208, '2364', 1.0), (208, '2894', .55), (209, '746', .5), (239, '2149', .55),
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
    if t0 > 5.5: duck = np.minimum(duck, 1 - 0.3 * np.clip(1 - np.abs(tt - t0 - 0.05) / 0.18, 0, 1))
music = mus * duck[:, None]
def write(p, a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=a.astype(np.float32).tobytes())
write(f'{out}/music.wav', music); write(f'{out}/sfx.wav', fx)
print('events (out frame):', [(round(fo, 1), i) for fo, i, _ in events])
