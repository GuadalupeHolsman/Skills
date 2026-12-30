import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, OpenBook, SHADOW, W, H, big, fadeIn, inOut, kick, lerp, mono, out, rnd, backOut } from "./lib";
import T from "./timing/v3/fits.json";

// "What fits in 30 minutes of reading?" v3. The same nightstand as Page 12. A 30:00 clock at the top; on every
// line one thing lands on the nightstand and eats its share of the clock, until the last pages land on 30:00.

const w = T.w as number[];
const END = (T as unknown as Record<string, number>).end;
const cap = (size = 110): React.CSSProperties => ({ ...big(size), textAlign: "center", textShadow: "0 6px 40px rgba(0,0,0,0.8)" });
type Item = { at: number; land: number; done: number; min: number; label: string };
const ITEMS: Item[] = [
  { at: w[7], land: w[8], done: w[8], min: 10, label: "a *chapter.*" },
  { at: w[9], land: w[11], done: w[11], min: 15, label: "a short *story.*" },
  { at: w[12], land: w[14], done: w[14], min: 18, label: "a few *poems.*" },
  { at: w[15], land: w[16] + 4, done: w[23], min: 24, label: "the first pages of\nthe book you\n*never started.*" },
  { at: w[24], land: w[26] + 2, done: w[32], min: 30, label: "or the last pages\nof the one\n*you did.*" },
];
const minutes = (f: number) => {
  let m = 0;
  ITEMS.forEach((it, i) => { const prev = i ? ITEMS[i - 1].min : 0; if (f >= it.done - 6) m = prev + (it.min - prev) * out(lerp(f, it.done - 6, it.done + 8, 0, 1)); });
  return m;
};
const lines = (n: number, ww: number, seed: number, color = C.line, center = false) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: center ? "center" : "flex-start", gap: 18 }}>
    {Array.from({ length: n }, (_, i) => <div key={i} style={{ height: 12, borderRadius: 6, background: color, width: ww * (center ? 0.35 + 0.5 * rnd(seed * 13 + i) : i === n - 1 ? 0.5 : 0.85 + 0.15 * rnd(seed + i)), marginBottom: center && i % 4 === 3 ? 22 : 0 }} />)}
  </div>
);

const Obj: React.FC<{ i: number; f: number }> = ({ i, f }) => {
  const it = ITEMS[i];
  if (i === 0) return (
    <div style={{ width: 620, height: 820, background: C.paper, borderRadius: 8, padding: "70px 64px", boxSizing: "border-box", transform: "rotate(-4deg)", boxShadow: "0 50px 100px rgba(0,0,0,0.55)" }}>
      <div style={mono(28, "#8f846e", 400)}>chapter</div>
      <div style={{ ...big(150, C.blue), lineHeight: 0.9, marginBottom: 40 }}>7</div>
      {lines(13, 490, 4)}
    </div>
  );
  if (i === 1) return (
    <div style={{ position: "relative", width: 420, height: 600, transform: "rotate(5deg)" }}>
      <div style={{ position: "absolute", left: 16, top: 10, width: 420, height: 600, background: C.paperDark, borderRadius: 8 }} />
      <div style={{ position: "absolute", inset: 0, background: C.yellow, borderRadius: "6px 16px 16px 6px", boxShadow: "0 40px 90px rgba(0,0,0,0.55), inset 22px 0 0 rgba(0,0,0,0.12)", padding: "64px 52px", boxSizing: "border-box" }}>
        <div style={mono(26, C.ink)}>a short story</div>
        <div style={{ ...big(76, C.ink), marginTop: 36, lineHeight: 0.95 }}>the<br />night<br />swim</div>
        <div style={{ position: "absolute", right: 46, bottom: 56, ...mono(24, C.ink) }}>12 pages</div>
      </div>
    </div>
  );
  if (i === 2) { const fan = out(lerp(f, it.land - 2, it.land + 10, 0, 1)); return (
    <div style={{ position: "relative", width: 420, height: 600 }}>
      {[-1, 0, 1].map((k, j) => (
        <div key={j} style={{ position: "absolute", inset: 0, background: C.paper, borderRadius: 20, boxShadow: "0 30px 70px rgba(0,0,0,0.45)", transformOrigin: "50% 130%",
          transform: `rotate(${k * 15 * fan}deg)`, padding: "60px 40px", boxSizing: "border-box", border: `4px solid ${C.ink}` }}>
          <div style={{ ...mono(24, C.blue), textAlign: "center", marginBottom: 34 }}>{["i.", "ii.", "iii."][j]}</div>
          {lines(11, 320, 9 + j, C.ink, true)}
        </div>
      ))}
    </div>
  ); }
  if (i === 3) { const open = lerp(f, w[22], w[23] + 8, 0, 1, inOut); return (
    <div style={{ position: "relative", width: 440, height: 640, perspective: 2400, transform: `translateX(${200 * open}px)` }}>
      <div style={{ position: "absolute", inset: 0, background: C.paper, borderRadius: 8, padding: "76px 54px", boxSizing: "border-box", boxShadow: "0 40px 90px rgba(0,0,0,0.55)" }}>
        <div style={{ ...big(110, C.blue), lineHeight: 0.9, marginBottom: 36 }}>1</div>
        {lines(12, 330, 21)}
      </div>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "0% 50%", transform: `rotateY(${-open * 150}deg)`, transformStyle: "preserve-3d" }}>
        <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden", background: "#3A3F8F", borderRadius: "6px 16px 16px 6px", boxShadow: "inset 22px 0 0 rgba(0,0,0,0.15)", padding: "66px 52px", boxSizing: "border-box" }}>
          <div style={{ ...big(62, C.paper), lineHeight: 0.98 }}>the<br />first<br />light</div>
          <div style={{ position: "absolute", left: 38, right: 38, top: 28, bottom: 28, borderRadius: 10, border: `4px solid ${C.yellow}` }} />
          <div style={{ position: "absolute", inset: 0, borderRadius: "6px 16px 16px 6px", background: "linear-gradient(115deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.3) 42%, rgba(255,255,255,0) 54%)",
            backgroundSize: "200% 100%", backgroundPosition: `${100 - 100 * lerp(f, it.at, w[22], 0, 1)}% 0` }} />
          <div style={{ position: "absolute", right: 30, top: 30, padding: "6px 14px", borderRadius: 20, background: C.yellow, ...mono(22, C.ink) }}>new</div>
        </div>
        <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden", transform: "rotateY(180deg)", background: C.paperDark, borderRadius: 8 }} />
      </div>
    </div>
  ); }
  return (
    <div style={{ position: "relative", width: 900, height: 640 }}>
      <OpenBook x={450} y={320} w={900} page={312} ribbon
        right={<div style={{ position: "absolute", left: 50, right: 50, top: 70 }}>{lines(6, 340, 33)}
          {f >= w[31] && <div style={{ ...big(70, C.ink), marginTop: 90, opacity: fadeIn(f, w[31], w[31] + 6) }}>the end.</div>}</div>} />
    </div>
  );
};

export const Fitsv3: React.FC = () => {
  const f = useCurrentFrame();
  const m = minutes(f);
  const sec = Math.round(m * 60);
  const cur = ITEMS.reduce((acc, it, i) => (f >= it.at - 6 ? i : acc), -1);
  const blur = lerp(f, ITEMS[0].at - 10, ITEMS[0].at, 0, 10);
  const full = m >= 29.99;
  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Audio src={staticFile("v3/fits/mix.wav")} />
      <AbsoluteFill style={{ transform: `scale(${Math.pow(1.12, lerp(f, 0, END, 0, 1, (x) => x))})`, transformOrigin: "75% 78%" }}>
        <Img src={staticFile("photos/v3/flat_night.jpg")} style={{ position: "absolute", left: -40, top: -40, width: W + 80, height: H + 80, filter: `blur(${blur}px) brightness(${1 - blur / 25})` }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 38%)" }} />

      {/* the clock */}
      <Center top={90}>
        <div style={{ ...mono(150, full ? C.yellow : "white"), letterSpacing: -6, lineHeight: 1, textShadow: SHADOW, transform: `scale(${1 + kick(f, ITEMS[4].done, 0.18)})` }}>
          {`${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`}
        </div>
        <div style={{ position: "relative", width: 820, height: 22, borderRadius: 11, background: "rgba(255,255,255,0.2)", marginTop: 18, overflow: "hidden" }}>
          <div style={{ width: `${(m / 30) * 100}%`, height: "100%", background: C.yellow }} />
          {ITEMS.slice(0, 4).map((it) => <div key={it.min} style={{ position: "absolute", left: `${(it.min / 30) * 100}%`, top: 0, width: 4, height: "100%", background: C.screen, opacity: m >= it.min ? 0.7 : 0 }} />)}
        </div>
        <div style={{ ...mono(30, "rgba(255,255,255,0.75)", 400), marginTop: 12 }}>of 30:00</div>
      </Center>

      {/* the question */}
      {f < ITEMS[0].at && (
        <Center top={560} o={1 - lerp(f, ITEMS[0].at - 6, ITEMS[0].at, 0, 1)}>
          <Kinetic f={f} at={w[0]} text="what fits in" style={cap(96)} stagger={0.4} dur={6} />
          <div style={{ transform: `scale(${1 + kick(f, w[3], 0.12)})` }}><Kinetic f={f} at={w[3]} text="*30 minutes*" style={cap(140)} mode="slam" stagger={0.5} dur={4} /></div>
          <Kinetic f={f} at={w[5]} text="of reading?" style={cap(110)} stagger={0.4} dur={6} />
        </Center>
      )}

      {/* one thing at a time lands on the nightstand */}
      {ITEMS.map((it, i) => {
        if (i < cur - 1 || i > cur || f >= END + 10) return null;
        const drop = backOut(lerp(f, it.at - 6, it.land, 0, 1));
        const nxt = ITEMS[i + 1];
        const gone = nxt ? lerp(f, nxt.at - 6, nxt.at + 2, 0, 1, inOut) : 0;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: 0, width: W, top: 1240, display: "flex", justifyContent: "center", alignItems: "center", height: 0,
              transform: `translate(${-gone * 1300}px, ${(1 - drop) * -1100}px) rotate(${(1 - drop) * 10 - gone * 14}deg) scale(${1 + kick(f, it.land, 0.04)})` }}>
              <Obj i={i} f={f} />
            </div>
            {gone < 1 && (
              <Center top={490} o={1 - gone}>
                <Kinetic f={f} at={it.at} text={it.label} style={cap(i < 3 ? 120 : 88)} stagger={0.4} dur={5} />
              </Center>
            )}
          </React.Fragment>
        );
      })}

      <EndCard f={f} at={END} t30={w[35]} scan={w[35] + 16} live={w[35] + 34} />
      <Grain o={0.06} />
    </AbsoluteFill>
  );
};
