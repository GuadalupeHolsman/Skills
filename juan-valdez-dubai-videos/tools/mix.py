# Mix music + SFX for each Reel and mux onto the draft video.
# usage: python3 -I mix.py <srcdir> <videodir> <outdir>
import subprocess, sys
src, vid, out = sys.argv[1:4]
MEAN = {'m_797': -19.1, 'm_101': -14.7, 'm_766': -11.2, 's_2472': -28.0, 's_2427': -20.3, 's_2430': -33.8,
        's_3000': -20.2, 's_2678': -30.4, 's_1109': -23.2, 's_444': -24.4, 's_1393': -27.7, 's_1059': -32.4,
        's_2933': -26.4, 's_154': -38.4, 's_425': -30.1, 's_2354': -31.7, 's_1318': -34.8, 's_153': -40.2, 's_2836': -24.9}
# (name, src_start, dur, at, target_mean_db, extra_filter, fade_in, fade_out)
REELS = {
 1: (16, [
  ('m_797', 0, 16, 0, -24, '', 1.0, 2.0),
  ('s_2472', 20, 3.4, 0, -32, '', 0.4, 0.6),
  ('s_2427', 2, 3.4, 0, -30, '', 0.4, 0.6),
  ('s_2430', 0, 1.3, 3.3, -27, '', 0, 0.3),
  ('s_3000', 0, 1.1, 7.6, -22, 'asetrate=44100*0.8,aresample=44100', 0, 0.2),
  ('s_2678', 10, 3.2, 9, -33, 'lowpass=f=900', 0.4, 0.5),
  ('s_1109', 0, 0.6, 13.0, -24, '', 0, 0.1)]),
 2: (14, [
  ('m_101', 8, 5.2, 0, -30, 'lowpass=f=450', 1.0, 0.15),
  ('m_101', 13, 9, 5, -23, '', 0, 1.5),
  ('s_444', 15, 3.2, 0, -32, 'lowpass=f=1200', 0.3, 0.4),
  ('s_1393', 0, 3.0, 0.2, -34, '', 0, 0.3),
  ('s_1059', 0, 2.0, 3, -28, '', 0, 0.2),
  ('s_2933', 0, 1.0, 6.2, -26, '', 0, 0.2),
  ('s_154', 0, 1.5, 7.2, -26, '', 0, 0.3),
  ('s_425', 0, 1.0, 7.7, -30, '', 0, 0.3)]),
 3: (15, [
  ('s_2354', 0, 0.6, 0.10, -28, '', 0, 0.1), ('s_2354', 0, 0.6, 0.26, -28, '', 0, 0.1),
  ('s_2354', 0, 0.6, 0.42, -28, '', 0, 0.1), ('s_2354', 0, 0.6, 0.58, -28, '', 0, 0.1),
  ('s_2354', 0, 0.6, 0.74, -28, '', 0, 0.1), ('s_2354', 0, 0.6, 0.90, -28, '', 0, 0.1),
  ('s_1318', 2, 3.2, 2.0, -24, '', 0.2, 0.4),
  ('s_153', 0, 2.0, 8.6, -24, '', 0, 0.3),
  ('m_766', 20, 4.2, 10.8, -23, '', 0.6, 1.5)]),
}
for r, (total, items) in REELS.items():
    cmd = ['ffmpeg', '-loglevel', 'error', '-y']
    for it in items:
        cmd += ['-i', f'{src}/{it[0]}.mp3']
    parts = []
    for k, (n, ss, d, at, tgt, ex, fi, fo) in enumerate(items):
        g = tgt - MEAN[n]
        f = f'[{k}:a]atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo'
        if ex: f += ',' + ex
        f += f',volume={g:.1f}dB'
        if fi: f += f',afade=t=in:d={fi}'
        if fo: f += f',afade=t=out:st={max(0,d-fo):.2f}:d={fo}'
        f += f',adelay={int(at*1000)}|{int(at*1000)}[a{k}]'
        parts.append(f)
    ins = ''.join(f'[a{k}]' for k in range(len(items)))
    parts.append(f'{ins}amix=inputs={len(items)}:normalize=0:duration=longest,atrim=0:{total},apad=whole_dur={total},loudnorm=I=-16:TP=-1.5:LRA=11[mix]')
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[mix]', '-ar', '48000', '-c:a', 'pcm_s16le', f'{out}/reel{r}.wav']
    subprocess.run(cmd, check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{vid}/borrador_reel{r}.mp4', '-i', f'{out}/reel{r}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                    f'{out}/borrador_reel{r}.mp4'], check=True)
    print('ok reel', r)
