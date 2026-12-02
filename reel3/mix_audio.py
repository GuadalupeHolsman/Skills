#!/usr/bin/env python3
"""Mix music + sound effects onto the final cut (timings match build_final.py's current edit).

Usage: python3 mix_audio.py <video_in.mp4> <video_out.mp4>
Audio files live in ./audio (ElevenLabs generations).
"""
import sys, subprocess, pathlib

A = pathlib.Path(__file__).resolve().parent / "audio"
END = 38.0

# (file, start_in_timeline, trim_from, trim_len, gain_db, fade_out_at or None)
# trim_from skips silence/lead-in inside the file; times are seconds of the final timeline.
SFX = [
    ("pasos.mp3",      0.00, 0.0, 5.0,  2, None),    # 1: sneaky footsteps in the snow
    ("pasos.mp3",      4.90, 0.2, 0.75, 2, 5.55),
    ("puerta.mp3",     6.86, 0.0, 3.4,  0, 10.1),    # door latch lands at 8.25 (scene 3 start), sign creaks
    ("whoosh.mp3",    10.53, 0.0, 2.0, -2, None),    # 4: sprint + leap
    ("splat.mp3",     11.12, 0.0, 3.0,  0, None),    # 4: smack on the glass at 12.06
    ("paracaidas.mp3",12.61, 0.0, 4.9, -2, 17.3),    # 6: parachute descending
    ("splat.mp3",     15.96, 0.0, 1.6, -7, None),    # 6: soft splat on the dome
    ("cavar.mp3",     19.25, 3.6, 2.45, -2, None),   # 8: digging, thud at ~20.8
    ("mareo.mp3",     20.20, 0.0, 2.05, -1, 22.2),   # 8: dizzy stars
    ("brillo.mp3",    23.85, 0.0, 5.0,  6, None),    # 9->10: glow swells, peaks ~26.0
    ("destello.mp3",  30.20, 0.0, 2.0, -3, None),    # 11: happy blink
    ("destello.mp3",  32.60, 0.0, 2.0, -6, None),    # 12: card appears above the dome
    ("logo.mp3",      35.43, 0.0, 2.6, -4, None),    # 13: logo
]


def main(vin, vout):
    inputs, chains, labels = [], [], []
    # music: duck hard during scene 3 (8.21-10.21, "do not disturb"), soft fade at the end
    inputs += ["-i", str(A / "musica.mp3")]
    chains.append(
        "[0:a]atrim=0:%.2f,asetpts=N/SR/TB,loudnorm=I=-20:TP=-2:LRA=11,"
        "volume='if(between(t,8.15,10.25),0.12,1)':eval=frame,"
        "afade=t=in:st=0:d=0.4,afade=t=out:st=%.2f:d=2.5[m]" % (END, END - 2.5))
    labels.append("[m]")
    # wind bed: outdoors only (low), silent in interior scenes
    inputs += ["-stream_loop", "1", "-i", str(A / "viento.mp3")]
    interiors = [(5.62, 10.21), (12.62, 14.42), (17.42, 19.21), (28.71, 30.92)]
    cond = "+".join("between(t,%.2f,%.2f)" % s for s in interiors)
    chains.append("[1:a]atrim=0:%.2f,asetpts=N/SR/TB,loudnorm=I=-30,volume='if(%s,0.05,1)':eval=frame[w]" % (END, cond))
    labels.append("[w]")
    for i, (f, st, tf, tl, g, fo) in enumerate(SFX, start=2):
        inputs += ["-i", str(A / f)]
        c = "[%d:a]atrim=%.2f:%.2f,asetpts=N/SR/TB,loudnorm=I=-18:TP=-2,volume=%ddB" % (i, tf, tf + tl, g)
        if fo:
            c += ",afade=t=out:st=%.2f:d=0.35" % max(0, fo - st - 0.35)
        c += ",adelay=%d:all=1[s%d]" % (int(st * 1000), i)
        chains.append(c)
        labels.append("[s%d]" % i)
    mix = "".join(labels) + "amix=inputs=%d:normalize=0:dropout_transition=0,alimiter=limit=0.89,aresample=48000[aout]" % len(labels)
    graph = ";".join(chains + [mix])
    # audio inputs come after the video (input 0), so shift every audio index by one (highest first)
    for i in range(len(labels), -1, -1):
        graph = graph.replace("[%d:a]" % i, "[%d:a]" % (i + 1))
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vin] + inputs + [
        "-filter_complex", graph, "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", vout]
    subprocess.run(cmd, check=True)
    print("mixed", vout)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
