import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, OpenBook, SHADOW, Typed, W, H, big, clamp, fadeIn, fadeOut, inOut, kick, lerp, mono, out, rnd, win, DISPLAY, backOut } from "./lib";
import T from "./timing/v3/reflex.json";

// "The reflex" v3. A page of "the long summer" on the nightstand. Three times a real phone comes up in front of the
// book (nobody asked for it: no notification), and each time the place on the page is lost. A key, the feed goes
// quiet, the phone slides away, and the sentence reads whole.

const w = T.w as number[];
const we = T.we as number[];
const TM = T as unknown as Record<string, number>;
const UP: [number, number][] = [[TM.p1a, TM.p1b], [TM.p2a, TM.p2b], [TM.p3a, 1e9]];
const K0 = w[32], K1 = w[35];               // "So, scan a key."  K1 = contact
const Q0 = w[36], LEAVE = w[40], READ = w[45];

// ---------------------------------------------------------------- the page
const SENT = "The tide pulled back slowly, and for the first time all summer, she could hear the whole sea.".split(" ");
const REST = "It came in long, patient breaths, the way it must have sounded before anyone was here to listen.".split(" ");
const READS: [number, number, number, number][] = [[4, 9, 0, UP[0][0]], [16, 19, UP[0][1], UP[1][0]], [22, 23, UP[1][1], UP[2][0]], [45, 62, LEAVE, 1e9]];
const progressOf = (f: number, i: number) => {
  let p = 0;
  for (const [a, b, start, lost] of READS) {
    const k = a + i;
    if (k > b || f < start) continue;
    const pr = interpolate(f, [w[k] - 1, Math.max(w[k] + 2, we[k])], [0, 1], clamp);
    if (f < lost + 6) p = Math.max(p, pr * (lost < 1e9 ? fadeOut(f, lost, lost + 6) : 1));
  }
  return p;
};
const Page: React.FC<{ f: number }> = ({ f }) => (
  <div style={{ position: "absolute", left: 70, top: 330, width: 940, height: 1330, background: C.paper, borderRadius: 10, boxShadow: "0 50px 120px rgba(0,0,0,0.6)", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: 80, right: 80, top: 70, display: "flex", justifyContent: "space-between", ...mono(26, "#8f846e", 400) }}>
      <span>the long summer</span><span>1</span>
    </div>
    <div style={{ position: "absolute", left: 80, top: 160, ...big(40, C.blue), letterSpacing: 0 }}>one</div>
    <div style={{ position: "absolute", left: 80, right: 80, top: 250, fontFamily: DISPLAY, fontWeight: 700, fontSize: 64, lineHeight: 1.42, color: C.ink, letterSpacing: -0.5 }}>
      {SENT.map((word, i) => {
        const p = progressOf(f, i);
        return (
          <React.Fragment key={i}>
            <span style={{ whiteSpace: "nowrap", backgroundImage: `linear-gradient(${C.yellow}, ${C.yellow})`, backgroundRepeat: "no-repeat",
              backgroundSize: `${p * 100}% 62%`, backgroundPosition: "0 78%", padding: "0 4px", margin: "0 -4px" }}>{word}</span>{" "}
          </React.Fragment>
        );
      })}
      <span style={{ opacity: 0.38 }}>{REST.join(" ")}</span>
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 50, textAlign: "center", ...mono(26, "#8f846e", 400) }}>· 1 ·</div>
    {/* paper grain + the lamp falling across the page */}
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 90% 70% at 20% 0%, rgba(255,200,120,0.18), rgba(0,0,0,0) 60%), linear-gradient(180deg, rgba(0,0,0,0) 60%, rgba(60,40,10,0.12) 100%)" }} />
  </div>
);

// ---------------------------------------------------------------- the phone (hardware only; the screen shows a generic photo feed, no app, no logo)
// close crops of things that are not the book: the city at dawn, night bokeh, a mug, the lamp, a window, sheets
const SHOTS: [string, number, number, number][] = [["photos/v3/flat_morning.jpg", 92, 28, 330], ["photos/v3/flat_night.jpg", 90, 36, 380], ["photos/v3/flat_dusty.jpg", 38, 60, 420],
  ["photos/v3/flat_morning.jpg", 8, 18, 300], ["photos/reading.png", 8, 80, 260], ["photos/v3/flat_night.jpg", 72, 58, 460], ["photos/v3/flat_morning.jpg", 70, 52, 340], ["photos/v3/flat_dusty.jpg", 86, 64, 420]];
const NAMES = ["jules.m", "theo_r", "anna.lu", "sam.k", "mira.o", "leo.b", "nina.t", "kai.w"];
const Post: React.FC<{ i: number }> = ({ i }) => {
  const h = 560 + Math.round(rnd(i * 5) * 160);
  return (
    <div style={{ marginBottom: 26 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "0 28px 16px" }}>
        <div style={{ width: 58, height: 58, borderRadius: 29, background: `linear-gradient(135deg, hsl(${(i * 67) % 360} 55% 55%), hsl(${(i * 67 + 60) % 360} 60% 40%))`, border: "3px solid #222" }} />
        <div style={{ fontFamily: "Helvetica, Arial, sans-serif", fontWeight: 700, fontSize: 30, color: "#f2f2f2" }}>{NAMES[i % NAMES.length]}</div>
        <div style={{ marginLeft: "auto", color: "#bbb", fontSize: 36, letterSpacing: 2 }}>···</div>
      </div>
      <div style={{ height: h, backgroundImage: `url(${staticFile(SHOTS[i % SHOTS.length][0])})`, backgroundSize: `${SHOTS[i % SHOTS.length][3]}%`, backgroundPosition: `${SHOTS[i % SHOTS.length][1]}% ${SHOTS[i % SHOTS.length][2]}%`,
        filter: `saturate(1.25) hue-rotate(${((rnd(i + 1) - 0.5) * 50).toFixed(0)}deg)` }} />
      <svg width={760} height={70} style={{ display: "block", margin: "14px 0 0 24px" }} fill="none" stroke="#f2f2f2" strokeWidth={4} strokeLinejoin="round" strokeLinecap="round">
        <path d="M30 56 C 4 38 4 16 18 12 C 26 10 30 16 30 20 C 30 16 34 10 42 12 C 56 16 56 38 30 56 Z" />
        <path d="M96 22 a 20 18 0 1 1 6 26 l -10 6 l 2 -11 a 20 18 0 0 1 2 -21 Z" />
      </svg>
      <div style={{ padding: "0 28px", display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ width: 380 + 200 * rnd(i + 11), height: 18, borderRadius: 9, background: "#3a3a3e" }} />
        <div style={{ width: 220 + 200 * rnd(i + 13), height: 18, borderRadius: 9, background: "#2c2c30" }} />
      </div>
    </div>
  );
};
const PW = 860, PH = 1760;
const Phone: React.FC<{ f: number; scroll: number; blur: number; quiet: number }> = ({ f, scroll, blur, quiet }) => {
  const posts = Array.from({ length: 14 }, (_, i) => i);
  return (
    <div style={{ position: "relative", width: PW, height: PH, borderRadius: 128, padding: 12, boxSizing: "border-box",
      background: "linear-gradient(135deg, #b9bcc2 0%, #5d6066 18%, #2b2d31 50%, #6c6f75 82%, #c4c7cc 100%)", boxShadow: "0 80px 160px rgba(0,0,0,0.7), 0 0 0 2px rgba(0,0,0,0.6)" }}>
      {[[-7, 380, 120], [-7, 540, 120], [PW - 5, 470, 200]].map(([x, y, h], i) => (
        <div key={i} style={{ position: "absolute", left: x, top: y, width: 12, height: h, borderRadius: 6, background: "linear-gradient(90deg, #6a6d73, #2a2c30)" }} />
      ))}
      <div style={{ position: "absolute", inset: 12, borderRadius: 116, background: "#000", padding: 14, boxSizing: "border-box" }}>
        <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: 104, overflow: "hidden", background: "#000" }}>
          <div style={{ position: "absolute", left: 0, top: 150 - scroll, width: "100%", filter: blur > 0.3 ? `blur(${blur}px)` : undefined }}>
            {posts.map((i) => <Post key={i} i={i} />)}
          </div>
          {/* the feed going quiet: grey, then dim */}
          <div style={{ position: "absolute", inset: 0, backdropFilter: quiet > 0 ? `grayscale(${quiet})` : undefined, background: `rgba(0,0,0,${0.55 * quiet})` }} />
          {/* top bar: status + a plain header */}
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 150, background: "linear-gradient(180deg, #000 70%, rgba(0,0,0,0))" }} />
          <div style={{ position: "absolute", left: 64, top: 40, fontFamily: "Helvetica, Arial, sans-serif", fontWeight: 700, fontSize: 34, color: "white" }}>11:48</div>
          <svg width={150} height={40} style={{ position: "absolute", right: 56, top: 42 }} fill="white">
            {[0, 1, 2, 3].map((k) => <rect key={k} x={k * 11} y={24 - k * 6} width={8} height={8 + k * 6} rx={2} />)}
            <path d="M62 14 a 20 20 0 0 1 28 0 l -4 4 a 14 14 0 0 0 -20 0 Z M68 21 a 11 11 0 0 1 16 0 l -8 8 Z" />
            <rect x={100} y={8} width={40} height={20} rx={6} fill="none" stroke="white" strokeWidth={2.5} /><rect x={104} y={12} width={26} height={12} rx={3} /><rect x={142} y={14} width={3} height={8} rx={1} />
          </svg>
          <div style={{ position: "absolute", left: "50%", top: 26, width: 250, height: 74, marginLeft: -125, borderRadius: 37, background: "#000", boxShadow: "inset 0 0 0 1px #111" }} />
          {/* glass */}
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(115deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0) 32%, rgba(255,255,255,0) 70%, rgba(255,255,255,0.05) 100%)" }} />
        </div>
      </div>
    </div>
  );
};

// how far the phone is up (0..1), and how far the feed has scrolled
const upOf = (f: number) => {
  let u = 0;
  UP.forEach(([a, b]) => { u = Math.max(u, lerp(f, a - 2, a + 6, 0, 1, inOut) * (b < 1e9 ? 1 - lerp(f, b - 4, b + 4, 0, 1, inOut) : 1)); });
  return u;
};
const FREEZE = w[26];
const scrollOf = (f: number) => {
  let s = 0;
  UP.forEach(([a, b], k) => { const v = [22, 30, 40][k]; const e = Math.min(f, b < 1e9 ? b : FREEZE); if (e > a) s += v * (e - a); });
  return s + (f > FREEZE ? 40 * 6 * (1 - Math.exp(-(f - FREEZE) / 6)) : 0);
};
const speedOf = (f: number) => UP.reduce((acc, [a, b], k) => acc + (f >= a && f < Math.min(b < 1e9 ? b : FREEZE, 1e9) ? [22, 30, 40][k] : 0), 0);

const cap = (size = 118): React.CSSProperties => ({ ...big(size), textAlign: "center", textShadow: SHADOW });

export const Reflexv3: React.FC = () => {
  const f = useCurrentFrame();
  const up = upOf(f);
  const toKey = lerp(f, K0, K1, 0, 1, inOut);                 // the phone goes down to the key
  const away = lerp(f, LEAVE, w[44], 0, 1, inOut);             // and then slides out of the frame
  const quiet = lerp(f, Q0, w[39] + 4, 0, 1);
  // phone placement: up = covering the book, held a little tilted; toKey = small, over the key
  const sc = 1 - 0.56 * toKey;
  const drop = lerp(f, FREEZE, FREEZE + 10, 0, 1, inOut) * (1 - toKey);   // makes room for "it's just the reflex"
  const py = (1 - up) * 2100 + 120 * (1 - toKey) + 760 * drop - 490 * toKey + away * 2200;
  const rot = (1 - toKey) * (-3 + Math.sin(f / 19) * 0.8) + (1 - up) * 8;
  const showPhone = up > 0.001 && f < w[44] + 2;
  const spd = speedOf(f);
  const g = Math.min(1.2, UP.reduce((acc, [a], i) => acc + (f >= a ? (0.5 + 0.3 * i) * Math.exp(-(f - a) / 4) : 0), 0));
  const jx = g > 0.02 ? Math.sin(f * 4.7) * 18 * g : 0;
  const reading = f >= READ - 4;
  const flipping = f >= w[63] - 2;
  const pageDim = 0.55 * up * (1 - away) + 0.3 * lerp(f, FREEZE, FREEZE + 10, 0, 1) * (1 - lerp(f, K0, K0 + 8, 0, 1)) + 0.3 * (win(f, K0, LEAVE + 10) ? 1 - away : 0);

  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Audio src={staticFile("v3/reflex/mix.wav")} />
      {/* the nightstand behind the page */}
      <Img src={staticFile("photos/v3/flat_night.jpg")} style={{ position: "absolute", left: -60, top: -60, width: W + 120, height: H + 120, filter: "blur(26px) brightness(0.42)" }} />

      <AbsoluteFill style={{ transform: `translateX(${jx}px) translate(${Math.sin(f / 41) * 5}px, ${Math.cos(f / 53) * 5}px)` }}>
        {!flipping && (
          <div style={{ position: "absolute", inset: 0, transform: `scale(${reading ? Math.pow(1.1, lerp(f, READ, w[62] + 10, 0, 1, (x) => x)) : 1 - 0.04 * up})`, transformOrigin: "50% 55%",
            filter: pageDim > 0.01 ? `brightness(${1 - pageDim})` : undefined }}>
            <Page f={f} />
            {/* the screen's cold light on the page */}
            <div style={{ position: "absolute", left: 70, top: 330, width: 940, height: 1330, borderRadius: 10, background: "radial-gradient(ellipse 80% 60% at 50% 100%, rgba(120,170,255,0.35), rgba(0,0,0,0) 70%)", opacity: up * (1 - toKey) * (1 - away), mixBlendMode: "screen" }} />
          </div>
        )}
        {win(f, K1 - 24, LEAVE + 12) && <KeyScan f={f} at={K1} y={1640} phone={false} o={fadeOut(f, LEAVE, LEAVE + 10)} />}
        {showPhone && (
          <div style={{ position: "absolute", left: (W - PW) / 2, top: 210 + py, width: PW, height: PH, transform: `rotate(${rot}deg) scale(${sc})`, transformOrigin: "50% 100%" }}>
            <Phone f={f} scroll={scrollOf(f)} blur={Math.min(6, spd / 7)} quiet={quiet} />
          </div>
        )}
      </AbsoluteFill>

      {/* "Nothing buzzed.": the bell that never rang */}
      {win(f, FREEZE, K0) && (() => {
        const p = lerp(f, w[26], w[26] + 10, 0, 1), q = lerp(f, w[27], w[27] + 8, 0, 1);
        return (
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: fadeOut(f, K0 - 8, K0) }}>
            <g transform={`translate(${W / 2} 380) scale(${0.8 + 0.2 * backOut(p)})`} fill="none" stroke="white" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round">
              <path d="M -70 40 C -70 -40 -50 -90 0 -90 C 50 -90 70 -40 70 40 L 90 70 L -90 70 Z" strokeDasharray={`${700 * p} 900`} />
              <path d="M -22 95 Q 0 120 22 95" strokeDasharray={`${80 * p} 100`} />
              <line x1={-110} y1={-110} x2={110} y2={110} stroke={C.yellow} strokeWidth={18} strokeDasharray={`${320 * q} 400`} />
            </g>
          </svg>
        );
      })()}

      {/* the narrator's lines on screen (the muted version) */}
      <AbsoluteFill style={{ textShadow: SHADOW }}>
        {win(f, 0, UP[0][0]) && <Center top={130}><Typed f={f} at={w[0]} text="you open a book." style={mono(52, "white")} /></Center>}
        {UP.map(([a], k) => win(f, a + 2, (k < 2 ? UP[k][1] : FREEZE)) && (
          <Center key={k} top={90}>
            <div style={{ background: "rgba(11,11,16,0.85)", padding: "16px 38px", borderRadius: 60, transform: `scale(${1 + kick(f, a + 4, 0.15)})` }}>
              <Typed f={f} at={a + 3} text={["just checking.", "one sec.", "real quick."][k]} style={mono(60, C.yellow)} speed={2} />
            </div>
          </Center>
        ))}
        {win(f, w[12], UP[1][0]) && <Center top={130}><Typed f={f} at={w[12]} text="wait... where was I?" style={mono(52, C.yellow)} /></Center>}
        {win(f, FREEZE, K0) && (
          <Center top={110} o={fadeOut(f, K0 - 8, K0)}>
            <Kinetic f={f} at={w[26]} text={"nothing *buzzed.*"} style={cap(112)} mode="slam" stagger={0.5} dur={4} />
            <div style={{ height: 300 }} />
            {f >= w[28] && <Kinetic f={f} at={w[28]} text={"it's just\nthe *reflex.*"} style={cap(130)} stagger={0.5} dur={6} />}
          </Center>
        )}
        {win(f, K0, Q0 + 4) && <Center top={150} o={fadeOut(f, Q0 - 4, Q0 + 4)}><Kinetic f={f} at={K0} text={"*scan* a key."} style={cap(130)} mode="slam" stagger={0.5} dur={4} /></Center>}
        {win(f, Q0, READ) && (
          <>
            {f < LEAVE + 4 && <Center top={110} o={fadeOut(f, LEAVE - 2, LEAVE + 4)}><Kinetic f={f} at={Q0} text={"the feed\ngoes *quiet...*"} style={cap(100)} stagger={0.5} dur={6} /></Center>}
            {f >= LEAVE && <Center top={110} o={fadeOut(f, READ - 8, READ)}><Kinetic f={f} at={LEAVE} text={"and the reflex\n*lets go.*"} style={cap(100)} stagger={0.5} dur={6} /></Center>}
          </>
        )}
      </AbsoluteFill>

      {/* finally reading: warm light and dust */}
      {win(f, READ, w[63] + 10) && (
        <AbsoluteFill style={{ pointerEvents: "none", opacity: lerp(f, READ, READ + 14, 0, 1) * fadeOut(f, w[63], w[63] + 10) }}>
          <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 45% at 30% 20%, rgba(255,214,140,0.28), rgba(255,214,140,0) 70%)", mixBlendMode: "screen" }} />
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            {Array.from({ length: 40 }, (_, i) => {
              const x = rnd(i) * W, y = (rnd(i + 40) * H - f * (0.3 + rnd(i + 9) * 0.6) + 4000) % H;
              return <circle key={i} cx={x + Math.sin(f / 30 + i) * 14} cy={y} r={1.5 + rnd(i + 2) * 3} fill="#FFE7B0" opacity={0.2 + 0.4 * rnd(i + 5)} />;
            })}
          </svg>
        </AbsoluteFill>
      )}

      {/* thirty minutes: the pages turn */}
      {flipping && f < TM.end + 10 && (() => {
        const turns = [w[63] + 3, w[65], w[68]];
        let page = 2, flip = 0;
        turns.forEach((t, i) => { if (f >= t + 9) page = 2 + (i + 1) * 2; else if (f >= t) flip = (f - t) / 9; });
        const inP = lerp(f, w[63] - 2, w[63] + 10, 0, 1, out);
        return (
          <AbsoluteFill style={{ opacity: inP }}>
            <AbsoluteFill style={{ background: C.screen, opacity: 0.6 }} />
            <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 58%, rgba(252,206,33,0.18), rgba(252,206,33,0) 60%)" }} />
            <div style={{ position: "absolute", inset: 0, transform: `scale(${1.25 - 0.25 * inP})` }}>
              <OpenBook x={W / 2} y={1130} w={1000} page={page} flip={flip} />
            </div>
            <Center top={210} style={{ textShadow: SHADOW }}>
              <Kinetic f={f} at={w[63]} text={"*30 minutes.*"} style={cap(124)} mode="slam" stagger={0.5} dur={4} />
              {f >= w[65] && <Kinetic f={f} at={w[65]} text={"just you\nand the page."} style={{ ...cap(96), marginTop: 20 }} mode="wipe" />}
            </Center>
          </AbsoluteFill>
        );
      })()}
      <EndCard f={f} at={TM.end} t30={w[72]} scan={w[72] + 16} live={w[72] + 34} />
      <Grain o={0.06} />
    </AbsoluteFill>
  );
};
