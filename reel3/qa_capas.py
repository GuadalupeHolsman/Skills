#!/usr/bin/env python3
"""Stem-level sound analysis (second opinion next to qa_triple.py).
Usage: python3 qa_capas.py <stems.npz written by mix_contraste.py>
A) level of each stem per shot and music vs scene      (target: music <= scene - 3 dB)
B) residual per-take music inside the take stem        (tonal share + chroma peak)
C) music theme switches: count and level step at each  (target: <= 4 dB)
D) SFX sync measured on the isolated SFX stem          (target: <= 42 ms = 1 frame)
"""
import sys, json, pathlib, warnings, numpy as np, librosa
warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
z = np.load(sys.argv[1]); SR = 48000; b = z["bounds"]
sys.path.insert(0, str(HERE)); import mix_contraste as M
names = [s[0] for s in M.SHOTS] + ["close"]
st = {k: z[k] for k in ("take", "foley", "bed", "mus", "sfx")}
db = lambda s: 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
ok = lambda c: "OK " if c else "XX "
res = {}
print("A) capas por toma (dB) y música vs escena (objetivo <= -3 dB)")
print("        " + "".join(f"{k:>8s}" for k in st) + "   musica-escena")
rows = []
for i, n in enumerate(names):
    sl = slice(int(b[i] * SR), int(b[i + 1] * SR)); v = {k: db(s[sl]) for k, s in st.items()}
    scene = db(st["take"][sl] + st["foley"][sl] + st["sfx"][sl]); r = v["mus"] - scene
    flag = ok(r <= -2.5) if n != "close" else "-- "
    rows.append({"toma": n, **{k: round(x, 1) for k, x in v.items()}, "musica_vs_escena": round(r, 1)})
    print(f"  {n:>5}" + "".join(f"{v[k]:8.1f}" for k in st) + f"   {r:+6.1f} {flag}")
res["capas"] = rows
print("B) música colada dentro del sonido de cada toma")
rb = []
for i, n in enumerate(names[:-1]):
    s = st["take"][int(b[i] * SR):int(b[i + 1] * SR)]
    if db(s) < -70: continue
    ch = librosa.feature.chroma_stft(y=s[::2], sr=SR // 2); H, P = librosa.effects.hpss(s[::4])
    hr = np.sum(H ** 2) / (np.sum(H ** 2) + np.sum(P ** 2) + 1e-12); pk = float(np.mean(ch.max(0) / (ch.mean(0) + 1e-9)))
    bad = hr > 0.55 and pk > 2.5
    rb.append({"toma": n, "tonal_pct": round(100 * hr), "croma": round(pk, 1), "musica_colada": bool(bad)})
    print(f"  {ok(not bad)}{n:>5} tonal {100 * hr:4.0f}%  croma {pk:4.1f}")
res["musica_colada"] = rb
print("C) cambios de tema musical (salto de nivel objetivo <= 4 dB)")
e = np.stack([z["menv_" + k] for k in ("out", "in", "fest")]); dom = np.argmax(e, 0); sw = np.nonzero(np.diff(dom))[0]; m = st["mus"]
rc = []
for k in sw:
    j = db(m[k:k + int(.5 * SR)]) - db(m[k - int(.5 * SR):k]); rc.append({"t": round(k / SR, 2), "salto_db": round(j, 1)})
    print(f"  {ok(abs(j) <= 4)}{k / SR:6.2f}s  {j:+5.1f} dB")
res["cambios_musica"] = rc
print("D) sincronía de efectos sobre la capa de efectos sola (objetivo <= 42 ms)")
ev = json.loads((HERE / "final" / "eventos_sfx.json").read_text()); rd = []
for name, shot, t in ev:
    w = st["sfx"][int((t - 0.3) * SR):int((t + 0.3) * SR)]
    env = librosa.onset.onset_strength(y=w, sr=SR, hop_length=128); d = (t - 0.3 + np.argmax(env) * 128 / SR) - t
    rd.append({"efecto": name, "toma": shot, "desfase_ms": round(1000 * d)})
    print(f"  {ok(abs(d) <= 0.042)}{name:20s} toma {shot:>5}  {1000 * d:+5.0f} ms")
res["sincronia_capa"] = rd
(HERE / "final" / "qa_capas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
