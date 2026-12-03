#!/usr/bin/env python3
"""Triple check of the final reel: TEXTS (content, placement, legibility) and SOUND (levels, sync, master).
Usage: python3 qa_triple.py final/reel3_contraste_con_textos.mp4   -> prints a report and writes final/qa.json
Thresholds come from the benchmark (Reels safe area, reading speed, WCAG contrast, social loudness).
"""
import sys, json, pathlib, subprocess, warnings, numpy as np, librosa
warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mix_contraste as M

F = sys.argv[1]; SR = 48000
y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", F, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
durs = [round(s[3] / s[7] * M.FPS) / M.FPS for s in M.SHOTS]; b = np.cumsum([0] + durs)
db = lambda s: 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
out = {"textos": [], "sonido": {}}
ok = lambda c: "OK " if c else "XX "

print("=================== TEXTOS ===================")
rep = json.loads((HERE / "final" / "reporte_textos.json").read_text())
first = min(r["inicio_s"] for r in rep)
print(f"gancho: primer texto a {first:.2f} s  {ok(first <= 1.0)}(<= 1 s)")
for r in rep:
    c1 = r["cps"] <= 15 and r["dur_s"] >= 1.0
    c2 = r["en_zona_segura"] and r.get("sujeto", 0) <= 0.10
    c3 = r["contraste"] >= 4.5 and r["alto_px"] >= 60
    r.update({"1_contenido": c1, "2_ubicacion": c2, "3_legibilidad": c3}); out["textos"].append(r)
    print(f"[{r['escena']:>2}] {r['texto'][:44]:44s} | 1 {ok(c1)}{r['cps']:4.1f} cps {r['dur_s']:.1f}s"
          f" | 2 {ok(c2)}y={r['y']} sujeto {r.get('sujeto', 0):.2f} | 3 {ok(c3)}contraste {r['contraste']}:1"
          f"{' (con sombra)' if r['sombra_detras'] else ''}")

print("=================== SONIDO ===================")
print("1) niveles por toma y saltos en cortes del mismo lugar (objetivo <= 4 dB)")
rows = []
for i, sh in enumerate(M.SHOTS):
    s = y[int(b[i] * SR):int(b[i + 1] * SR)]
    jump = None
    if i:
        jump = db(y[int(b[i] * SR):int((b[i] + .3) * SR)]) - db(y[int((b[i] - .3) * SR):int(b[i] * SR)])
    same = i and M.SHOTS[i - 1][4] == sh[4]
    flag = "" if jump is None else (ok(abs(jump) <= 4) if same else "-- ")
    rows.append({"toma": sh[0], "lugar": sh[4], "nivel_db": round(db(s), 1), "salto_db": None if jump is None else round(jump, 1),
                 "mismo_lugar": bool(same)})
    print(f"  {sh[0]:>3} {sh[4]:3s} {db(s):6.1f} dB  " + ("" if jump is None else f"salto {jump:+5.1f} dB {flag}{'(mismo lugar)' if same else '(cambio adentro/afuera: contraste buscado)'}"))
out["sonido"]["niveles"] = rows

print("2) sincronía de cada efecto con su evento (objetivo <= 1 cuadro = 42 ms)")
ev = json.loads((HERE / "final" / "eventos_sfx.json").read_text()); sync = []
for name, shot, t in ev:
    s = y[int((t - 0.25) * SR):int((t + 0.25) * SR)]
    env = librosa.onset.onset_strength(y=s, sr=SR, hop_length=128)
    pk = librosa.util.peak_pick(env, pre_max=3, post_max=3, pre_avg=5, post_avg=5, delta=0.5 * env.max(), wait=5)
    if len(pk) == 0:
        pk = [int(np.argmax(env))]
    ts = t - 0.25 + np.array(pk) * 128 / SR; d = float(ts[np.argmin(np.abs(ts - t))] - t)
    sync.append({"efecto": name, "toma": shot, "t": t, "desfase_ms": round(1000 * d)})
    print(f"  {ok(abs(d) <= 0.042)}{name:20s} toma {shot:>5} @ {t:6.2f}s  desfase {1000 * d:+5.0f} ms")
out["sonido"]["sincronia"] = sync

print("3) master")
ebu = subprocess.run(["ffmpeg", "-nostdin", "-i", F, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(ebu.split("I:")[-1].split("LUFS")[0]); TP = float(ebu.split("Peak:")[-1].split("dBFS")[0])
loc = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, "same")) + 1e-4
clicks = int((np.abs(np.diff(y)) / loc[1:] > 6).sum())
print(f"  {ok(-16.5 <= I <= -13.5)}loudness {I} LUFS (-16..-14)   {ok(TP <= -1.0)}pico {TP} dBTP (<= -1)   {ok(clicks == 0)}clics {clicks}")
out["sonido"]["master"] = {"lufs": I, "pico_dbtp": TP, "clics": clicks}
(HERE / "final" / "qa.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
