import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, OpenBook, SHADOW, Typed, W, big, clamp, fadeIn, fadeOut, inOut, kick, lerp, mono, out, rnd, win, DISPLAY, backOut } from "./lib";
import T from "./timing/reflex.json";

// "The reflex". Reading a page of "the long summer", the thumb keeps going to the feed: no notification, nothing
// buzzed, just the reflex. Each time the place on the page is lost (the highlight is gone). Scan a key: the feed
// pauses, the cards fall away, and the sentence reads whole. Every beat lands on the narrator's words.

const w = T.w as number[];
const we = T.we as number[];

// the page. The first sentence is the one read aloud; the rest of the paragraph is just the page.
const SENT = "The tide pulled back slowly, and for the first time all summer, she could hear the whole sea.".split(" ");
const REST = "It came in long, patient breaths, the way it must have sounded before anyone was here to listen.".split(" ");
// readings: which narration word each page word is read on, for each attempt
const READS: [number, number, number][] = [[4, 9, 0], [16, 19, 0], [22, 23, 0], [45, 62, 0]]; // narr a..b covers page words 0..
const lostAt = [w[12], w[22] - 6, w[24]];      // where the place is lost

const progressOf = (f: number, i: number) => {
  // highlight of page word i: from the latest attempt that has reached it, cleared when the place is lost
  let p = 0;
  READS.forEach(([a, b], r) => {
    const k = a + i;
    if (k > b) return;
    const start = r === 0 ? 0 : r === 1 ? lostAt[0] : r === 2 ? lostAt[1] : w[40];
    if (f < start) return;
    const end = r < 3 ? lostAt[r] : 1e9;
    const pr = interpolate(f, [w[k] - 1, Math.max(w[k] + 2, we[k])], [0, 1], clamp);
    const fade = r < 3 ? fadeOut(f, end, end + 8) : 1;
    if (f < end + 8) p = Math.max(p, pr * fade);
  });
  return p;
};

const Page: React.FC<{ f: number }> = ({ f }) => (
  <div style={{ position: "absolute", left: 70, top: 330, width: 940, height: 1330, background: C.paper, borderRadius: 10, boxShadow: "0 50px 120px rgba(0,0,0,0.6)", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 40, background: "linear-gradient(180deg, rgba(60,40,10,0.08), rgba(0,0,0,0))" }} />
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
  </div>
);

// ---- the feed: generic cards (no app, no logos), scrolled by a thumb
const TINTS = ["#2A3170", "#4A3A5E", "#2F4C55", "#5A4A2E", "#3A2F4F", "#274A3C"];
const Card: React.FC<{ i: number; h: number; gray: number }> = ({ i, h, gray }) => (
  <div style={{ width: 900, height: h, borderRadius: 34, background: "#1B1B24", marginBottom: 30, padding: 30, boxSizing: "border-box", filter: `grayscale(${gray})` }}>
    <div style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 24 }}>
      <div style={{ width: 66, height: 66, borderRadius: 33, background: TINTS[(i + 2) % 6] }} />
      <div>
        <div style={{ width: 200 + 140 * rnd(i), height: 18, borderRadius: 9, background: "#3A3A48", marginBottom: 12 }} />
        <div style={{ width: 120 + 80 * rnd(i + 9), height: 14, borderRadius: 7, background: "#2C2C38" }} />
      </div>
    </div>
    <div style={{ height: h - 210, borderRadius: 22, background: `linear-gradient(${140 + 60 * rnd(i + 3)}deg, ${TINTS[i % 6]}, ${TINTS[(i + 3) % 6]})` }} />
    <div style={{ display: "flex", gap: 18, marginTop: 24 }}>
      {[0, 1, 2].map((k) => <div key={k} style={{ width: 46, height: 18, borderRadius: 9, background: "#2C2C38" }} />)}
    </div>
  </div>
);
const HEIGHTS = Array.from({ length: 40 }, (_, i) => 520 + Math.round(rnd(i * 5) * 320));
const Feed: React.FC<{ y: number; gray?: number; fall?: number }> = ({ y, gray = 0, fall = 0 }) => {
  let acc = 0;
  return (
    <div style={{ position: "absolute", left: 90, top: 0, width: 900 }}>
      {HEIGHTS.map((h, i) => {
        const top = acc - y; acc += h + 30;
        if (top > 2000 || top + h < -100) return null;
        const d = Math.max(0, fall - (i % 4) * 0.08) ;
        return (
          <div key={i} style={{ position: "absolute", left: 0, top, transform: `translateY(${d * d * 2400}px) rotate(${d * (rnd(i) - 0.5) * 50}deg)`, opacity: 1 - Math.min(1, d * 1.2) }}>
            <Card i={i} h={h} gray={gray} />
          </div>
        );
      })}
    </div>
  );
};

// the three checks; the third never comes back on its own
const CHECKS: [number, number, string][] = [[T.f1, T.f1e, "just checking."], [T.f2, T.f2e, "one sec."], [T.f3, 1e9, "real quick."]];
const FREEZE = w[26];
const feedState = (f: number) => {
  for (let k = 0; k < 3; k++) {
    const [a, b, label] = CHECKS[k];
    if (f >= a - 6 && f < (k < 2 ? b + 8 : 1e9)) {
      const inP = lerp(f, a - 6, a + 4, 0, 1, inOut);
      const outP = k < 2 ? lerp(f, b - 2, b + 8, 0, 1, inOut) : 0;
      // scroll speed: picks up, faster each time; the third freezes on "Nothing buzzed."
      const v = [26, 34, 44][k];
      const tEnd = k === 2 ? Math.min(f, FREEZE) : f;
      const y = 400 * k + v * Math.max(0, tEnd - a) + (k === 2 && f > FREEZE ? v * 6 * (1 - Math.exp(-(f - FREEZE) / 6)) : 0);
      return { k, inP, outP, y, label, a };
    }
  }
  return null;
};

const cap = (size = 118): React.CSSProperties => ({ ...big(size), textAlign: "center", textShadow: SHADOW });

export const Reflex: React.FC = () => {
  const f = useCurrentFrame();
  const fs = feedState(f);
  const cover = fs ? fs.inP * (1 - fs.outP) : 0;          // how much of the screen the feed has taken
  // after "lets go": the page rises back for the whole sentence
  const back = lerp(f, w[44] - 4, w[44] + 14, 0, 1, inOut);
  const pageIn = f < 30 ? lerp(f, 0, 14, 0, 1, out) : 1;
  const pageY = f >= FREEZE ? (1 - back) * 1700 : cover * 1500 + (1 - pageIn) * 900;
  const gray = lerp(f, w[37], w[39], 0, 1);
  const fall = f >= w[40] ? lerp(f, w[40], w[44] + 10, 0, 1, (x) => x) : 0;
  const reading = win(f, w[44], T.end);
  const flipping = f >= w[63] - 2;
  // the pull of the reflex: a jolt, a colour split and glitch bands each time the thumb goes to the feed (stronger each time)
  const hits = [...CHECKS.map((c, i) => [c[0], 0.6 + 0.3 * i]), ...lostAt.map((a) => [a, 0.35])] as [number, number][];
  const g = Math.min(1.4, hits.reduce((acc, [a, k]) => acc + (f >= a ? k * Math.exp(-(f - a) / 4) : 0), 0));
  const jx = g > 0.02 ? Math.sin(f * 4.7) * 26 * g : 0;
  const split = g > 0.02 ? `drop-shadow(${10 * g}px 0 0 rgba(255,40,90,0.65)) drop-shadow(${-10 * g}px 0 0 rgba(40,200,255,0.65))` : undefined;
  // camera: a slow handheld drift, and a push into the page while the sentence is finally read
  const drift = `translate(${Math.sin(f / 41) * 6}px, ${Math.cos(f / 53) * 6}px)`;
  return (
    <AbsoluteFill style={{ background: C.screen }}>
      <Audio src={staticFile("reflex/mix.wav")} />
      <AbsoluteFill style={{ transform: `translateX(${jx}px) ${drift}`, filter: split }}>
      {/* the page */}
      {!flipping && (
        <div style={{ position: "absolute", inset: 0, zIndex: f >= w[44] - 4 ? 5 : 0, transform: `translateY(${pageY}px) scale(${reading ? Math.pow(1.12, lerp(f, w[44], w[62] + 10, 0, 1, (x) => x)) : 1}) rotate(${f >= FREEZE ? 0 : cover * 4}deg)`, transformOrigin: "50% 60%" }}>
          <Page f={f} />
        </div>
      )}
      {/* the feed, coming up from below as the page goes down */}
      {f < w[44] + 16 && (fs || win(f, FREEZE, w[44] + 14)) && (() => {
        const st = fs ?? feedState(FREEZE + 1)!;
        const yy = (1 - (fs ? cover : 1)) * 1900;
        const dim = f >= FREEZE ? 0.35 * lerp(f, FREEZE, FREEZE + 8, 0, 1) + 0.25 * gray : 0;
        return (
          <AbsoluteFill style={{ transform: `translateY(${yy}px)` }}>
            <AbsoluteFill style={{ background: "#0E0E14", opacity: 1 - fall }} />
            <div style={{ position: "absolute", inset: 0, filter: f < FREEZE ? `blur(${Math.min(3, (st.k + 1) * 0.9)}px)` : undefined }}>
              <Feed y={st.y} gray={gray} fall={fall} />
            </div>
            <AbsoluteFill style={{ background: `rgba(5,5,9,${dim * (1 - fall)})` }} />
            {f < FREEZE && (
              <Center top={860}>
                <div style={{ background: "rgba(11,11,16,0.85)", padding: "18px 40px", borderRadius: 60, transform: `scale(${1 + kick(f, st.a + 3, 0.15)})` }}>
                  <Typed f={f} at={st.a + 2} text={st.label} style={mono(66, C.yellow)} speed={2} />
                </div>
              </Center>
            )}
          </AbsoluteFill>
        );
      })()}
      {/* the pause, on "The feed pauses..." */}
      {win(f, w[37], w[41] + 4) && (
        <Center top={760} o={fadeOut(f, w[40], w[41] + 4)}>
          <div style={{ display: "flex", gap: 44, transform: `scale(${backOut(lerp(f, w[38], w[38] + 8, 0, 1))})` }}>
            <div style={{ width: 70, height: 250, borderRadius: 20, background: C.yellow }} />
            <div style={{ width: 70, height: 250, borderRadius: 20, background: C.yellow }} />
          </div>
        </Center>
      )}
      {win(f, w[33] - 20, w[37] + 10) && <KeyScan f={f} at={w[36]} y={1060} o={fadeOut(f, w[37] - 4, w[37] + 8)} />}
      </AbsoluteFill>
      {/* glitch bands */}
      {g > 0.15 && Array.from({ length: 6 }, (_, i) => {
        const y = rnd(Math.floor(f / 2) * 7 + i) * 1920, h = 8 + rnd(f + i * 3) * 60 * g;
        return <div key={i} style={{ position: "absolute", left: 0, top: y, width: W, height: h, background: i % 3 ? "rgba(255,255,255,0.08)" : "rgba(252,206,33,0.35)", transform: `translateX(${(rnd(f * 3 + i) - 0.5) * 120 * g}px)`, mixBlendMode: "screen" }} />;
      })}
      {/* "No notification.": a bell that never rang, crossed out */}
      {win(f, w[28] - 2, w[33] - 4) && (() => {
        const p = lerp(f, w[28], w[28] + 10, 0, 1), q = lerp(f, w[29], w[29] + 8, 0, 1);
        return (
          <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: fadeOut(f, w[33] - 12, w[33] - 4) }}>
            <g transform={`translate(${W - 230} 1610) scale(${0.8 + 0.2 * backOut(p)})`} fill="none" stroke="white" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" opacity={0.9}>
              <path d="M -70 40 C -70 -40 -50 -90 0 -90 C 50 -90 70 -40 70 40 L 90 70 L -90 70 Z" strokeDasharray={`${700 * p} 900`} />
              <path d="M -22 95 Q 0 120 22 95" strokeDasharray={`${80 * p} 100`} />
              <line x1={-110} y1={-110} x2={110} y2={110} stroke={C.yellow} strokeWidth={18} strokeDasharray={`${320 * q} 400`} />
            </g>
          </svg>
        );
      })()}
      {/* the narrator's lines on screen */}
      <AbsoluteFill style={{ textShadow: SHADOW }}>
        {win(f, 0, w[10] - 6) && <Center top={130}><Typed f={f} at={w[0]} text="you open a book." style={mono(52, "white")} /></Center>}
        {win(f, w[12], w[16] + 30) && <Center top={130} o={fadeOut(f, w[16] + 20, w[16] + 30)}><Typed f={f} at={w[12]} text="wait... where was I?" style={mono(52, C.yellow)} /></Center>}
        {win(f, FREEZE, w[33] - 4) && (
          <Center top={300} o={fadeOut(f, w[33] - 12, w[33] - 4)}>
            <Kinetic f={f} at={w[26]} text={"nothing\n*buzzed.*"} style={cap(150)} mode="slam" stagger={0.6} dur={4} />
            <div style={{ height: 40 }} />
            <Typed f={f} at={w[28]} text="no notification." style={mono(56, "white")} />
            <div style={{ height: 70 }} />
            {f >= w[30] && <Kinetic f={f} at={w[30]} text={"just the\n*reflex.*"} style={cap(170)} stagger={0.6} dur={6} />}
          </Center>
        )}
        {win(f, w[33], w[37] + 4) && <Center top={260} o={fadeOut(f, w[37] - 4, w[37] + 4)}><Kinetic f={f} at={w[33]} text={"so:"} style={cap(90)} /><Kinetic f={f} at={w[34]} text={"*scan* a key."} style={cap(130)} mode="slam" stagger={0.5} dur={4} /></Center>}
        {win(f, w[37], w[44] + 6) && (
          <Center top={260} o={fadeOut(f, w[44] - 6, w[44] + 4)}>
            <Kinetic f={f} at={w[37]} text={"the feed *pauses.*"} style={cap(110)} stagger={0.5} dur={6} />
            {f >= w[40] && <Kinetic f={f} at={w[40]} text={"the reflex\n*lets go.*"} style={{ ...cap(130), marginTop: 900 }} stagger={0.5} dur={6} />}
          </Center>
        )}
      </AbsoluteFill>

      {/* finally reading: warm light, dust in it */}
      {win(f, w[44], w[63] + 10) && (
        <AbsoluteFill style={{ pointerEvents: "none", opacity: lerp(f, w[44], w[45] + 10, 0, 1) * fadeOut(f, w[63], w[63] + 10) }}>
          <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 45% at 30% 20%, rgba(255,214,140,0.28), rgba(255,214,140,0) 70%)", mixBlendMode: "screen" }} />
          <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
            {Array.from({ length: 40 }, (_, i) => {
              const x = rnd(i) * W, y = (rnd(i + 40) * 1920 - f * (0.3 + rnd(i + 9) * 0.6) + 4000) % 1920;
              return <circle key={i} cx={x + Math.sin(f / 30 + i) * 14} cy={y} r={1.5 + rnd(i + 2) * 3} fill="#FFE7B0" opacity={0.2 + 0.4 * rnd(i + 5)} />;
            })}
          </svg>
        </AbsoluteFill>
      )}

      {/* 30 minutes: the pages turn */}
      {flipping && f < T.end + 10 && (() => {
        const turns = [w[63] + 3, w[65], w[68]];
        let page = 2, flip = 0;
        turns.forEach((t, i) => { if (f >= t + 9) page = 2 + (i + 1) * 2; else if (f >= t) flip = (f - t) / 9; });
        const inP = lerp(f, w[63] - 2, w[63] + 10, 0, 1, out);
        return (
          <AbsoluteFill style={{ opacity: inP }}>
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
      <EndCard f={f} at={T.end} t30={w[72]} scan={w[73]} live={w[76]} />
      <Grain />
    </AbsoluteFill>
  );
};
