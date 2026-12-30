import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, OpenBook, SHADOW, Typed, W, big, clamp, fadeIn, inOut, kick, lerp, mono, out, rnd, win, backOut } from "./lib";
import T from "./timing/fits.json";

// "What fits in 30 minutes of reading?" A chapter, a short story, a handful of poems (fanned like a hand of cards),
// the first pages of the book you never started (it cracks open), the last pages of the one you did (the end),
// thirty minutes every day (a week fills up). A new picture and colour on every item, cut on the narrator's word.

const w = T.w as number[];
const cap = (size = 118, color = "white"): React.CSSProperties => ({ ...big(size, color), textAlign: "center", textShadow: color === "white" ? SHADOW : undefined });
const CUTS = [0, w[7], w[9], w[12], w[16], w[25], w[33], T.end];
const BG = [C.screen, C.blue, C.screen, C.yellow, C.screen, C.blue, C.screen];
const part = (f: number) => { let i = 0; CUTS.forEach((c, k) => { if (f >= c) i = k; }); return Math.min(i, 6); };
// the new picture slides in from the right over the old one on every cut (a whip with both on screen)
const slide = (f: number, at: number) => (1 - lerp(f, at - 4, at + 5, 0, 1, inOut)) * W;

const Lines: React.FC<{ n: number; w: number; at: number; f: number; center?: boolean; color?: string; seed?: number }> = ({ n, w: ww, at, f, center = false, color = C.line, seed = 1 }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: center ? "center" : "flex-start", gap: 20 }}>
    {Array.from({ length: n }, (_, i) => {
      const len = center ? 0.35 + 0.5 * rnd(seed * 13 + i) : i === n - 1 ? 0.5 : 0.85 + 0.15 * rnd(seed + i);
      const p = lerp(f, at + i * 1.5, at + i * 1.5 + 8, 0, 1);
      return <div key={i} style={{ height: 14, borderRadius: 7, background: color, width: ww * len * p, marginBottom: center && i % 4 === 3 ? 26 : 0 }} />;
    })}
  </div>
);

const Question: React.FC<{ f: number }> = ({ f }) => {
  const sweep = lerp(f, w[3], w[6] + 20, 0, 1, inOut);
  const r = 230, circ = 2 * Math.PI * r;
  return (
    <>
      <Center top={250}>
        <Typed f={f} at={w[0]} text="what fits in" style={mono(64, "white")} />
        <div style={{ transform: `scale(${1 + kick(f, w[3], 0.12)})` }}><Kinetic f={f} at={w[3]} text="*30 minutes*" mode="slam" style={cap(150)} stagger={0.5} dur={4} /></div>
        <Kinetic f={f} at={w[5]} text="of reading?" style={cap(120)} stagger={0.5} dur={6} />
      </Center>
      <svg width={W} height={1920} style={{ position: "absolute" }}>
        <circle cx={W / 2} cy={1240} r={r} fill="none" stroke="#22222c" strokeWidth={30} />
        <circle cx={W / 2} cy={1240} r={r} fill="none" stroke={C.yellow} strokeWidth={30} strokeLinecap="round" strokeDasharray={`${circ * sweep} ${circ}`} transform={`rotate(-90 ${W / 2} 1240)`} opacity={sweep > 0.01 ? 1 : 0} />
        <rect x={W / 2 - 30} y={960} width={60} height={34} rx={8} fill="#22222c" />
        <line x1={W / 2} y1={1240} x2={W / 2 + Math.sin(sweep * 2 * Math.PI) * 170} y2={1240 - Math.cos(sweep * 2 * Math.PI) * 170} stroke="white" strokeWidth={14} strokeLinecap="round" />
        <circle cx={W / 2} cy={1240} r={20} fill="white" />
      </svg>
    </>
  );
};

const Chapter: React.FC<{ f: number }> = ({ f }) => (
  <>
    <Center top={230}><Kinetic f={f} at={w[7]} text="a *chapter.*" style={cap(150)} mode="slam" stagger={0.6} dur={4} /></Center>
    <div style={{ position: "absolute", left: 170, top: 620, width: 740, height: 1000, background: C.paper, borderRadius: 10, boxShadow: "0 50px 120px rgba(0,0,0,0.45)",
      transform: `rotate(${-3 + 3 * out(lerp(f, w[7], w[8] + 6, 0, 1))}deg)`, padding: "90px 80px", boxSizing: "border-box" }}>
      <div style={{ ...mono(30, "#8f846e", 400) }}>chapter</div>
      <div style={{ ...big(170, C.blue), lineHeight: 0.9, marginBottom: 50 }}>1</div>
      <Lines n={14} w={580} at={w[8]} f={f} seed={4} />
    </div>
  </>
);

const Story: React.FC<{ f: number }> = ({ f }) => {
  const land = backOut(lerp(f, w[10], w[11] + 4, 0, 1));
  return (
    <>
      <Center top={230}><Kinetic f={f} at={w[9]} text={"a short\n*story.*"} style={cap(150)} stagger={0.6} dur={6} /></Center>
      <div style={{ position: "absolute", left: W / 2 - 220, top: 760, width: 440, height: 640, transform: `translateY(${(1 - land) * -500}px) rotate(${(1 - land) * 12 + 4}deg)` }}>
        <div style={{ position: "absolute", left: 18, top: 10, width: 440, height: 640, background: C.paperDark, borderRadius: 8 }} />
        <div style={{ position: "absolute", inset: 0, background: C.yellow, borderRadius: "6px 16px 16px 6px", boxShadow: "0 40px 90px rgba(0,0,0,0.5), inset 22px 0 0 rgba(0,0,0,0.12)", padding: "70px 56px", boxSizing: "border-box" }}>
          <div style={{ ...mono(28, C.ink) }}>a short story</div>
          <div style={{ ...big(78, C.ink), marginTop: 40, lineHeight: 0.95 }}>the<br />night<br />swim</div>
          <div style={{ position: "absolute", left: 56, bottom: 70, width: 120, height: 12, borderRadius: 6, background: C.ink }} />
          <div style={{ position: "absolute", right: 50, bottom: 60, ...mono(26, C.ink) }}>12 pages</div>
        </div>
      </div>
    </>
  );
};

// "a handful of poems": three little poems fanned like a hand of cards
const Poems: React.FC<{ f: number }> = ({ f }) => {
  const fan = out(lerp(f, w[13], w[15] + 6, 0, 1));
  return (
    <>
      <Center top={230}><Kinetic f={f} at={w[12]} text={"a handful\nof *poems.*"} style={cap(150, C.ink)} accent={C.blue} stagger={0.6} dur={6} /></Center>
      {[-1, 0, 1].map((k, i) => (
        <div key={i} style={{ position: "absolute", left: W / 2 - 230, top: 800, width: 460, height: 660, background: C.paper, borderRadius: 22, boxShadow: "0 30px 70px rgba(0,0,0,0.25)",
          transformOrigin: "50% 130%", transform: `rotate(${k * 16 * fan}deg) translateY(${(1 - fan) * 40}px)`, padding: "70px 40px", boxSizing: "border-box", border: `5px solid ${C.ink}` }}>
          <div style={{ ...mono(26, C.blue), textAlign: "center", marginBottom: 40 }}>{["i.", "ii.", "iii."][i]}</div>
          <Lines n={12} w={340} at={w[13] + i * 4} f={f} center color={C.ink} seed={9 + i} />
        </div>
      ))}
    </>
  );
};

// "the book you never started": shrink-wrapped new, then the cover cracks open on "started"
const NewBook: React.FC<{ f: number }> = ({ f }) => {
  const open = lerp(f, w[23], w[24] + 8, 0, 1, inOut);
  return (
    <>
      <Center top={210}>
        <Kinetic f={f} at={w[16]} text="the first pages of" style={cap(88)} stagger={0.4} dur={6} />
        {f >= w[19] && <Kinetic f={f} at={w[19]} text={"the book you\n*never started.*"} style={{ ...cap(116), marginTop: 10 }} stagger={0.4} dur={6} />}
      </Center>
      <div style={{ position: "absolute", left: W / 2 - 230 + 200 * open, top: 860, width: 460, height: 660, perspective: 2400 }}>
        {/* first page under the cover */}
        <div style={{ position: "absolute", inset: 0, background: C.paper, borderRadius: 8, padding: "80px 56px", boxSizing: "border-box", boxShadow: "0 40px 90px rgba(0,0,0,0.5)" }}>
          <div style={{ ...big(120, C.blue), lineHeight: 0.9, marginBottom: 40 }}>1</div>
          <Lines n={13} w={350} at={w[24]} f={f} seed={21} />
        </div>
        <div style={{ position: "absolute", inset: 0, transformOrigin: "0% 50%", transform: `rotateY(${-open * 150}deg)`, transformStyle: "preserve-3d" }}>
          <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden", background: C.blue, borderRadius: "6px 16px 16px 6px", boxShadow: "inset 22px 0 0 rgba(0,0,0,0.15)", padding: "70px 56px", boxSizing: "border-box" }}>
            <div style={{ ...big(64, C.paper), lineHeight: 0.98 }}>the<br />long<br />summer</div>
            <div style={{ position: "absolute", left: 40, right: 40, top: 30, bottom: 30, borderRadius: 10, border: `4px solid ${C.yellow}` }} />
            {/* shrink-wrap shine: still brand new */}
            <div style={{ position: "absolute", inset: 0, borderRadius: "6px 16px 16px 6px", background: "linear-gradient(115deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.28) 42%, rgba(255,255,255,0) 54%)",
              backgroundSize: "200% 100%", backgroundPosition: `${100 - 100 * lerp(f, w[16], w[22], 0, 1)}% 0` }} />
          </div>
          <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden", transform: "rotateY(180deg)", background: C.paperDark, borderRadius: 8 }} />
        </div>
      </div>
    </>
  );
};

const TheEnd: React.FC<{ f: number }> = ({ f }) => (
  <>
    <Center top={210}>
      <Kinetic f={f} at={w[25]} text="the last pages of" style={cap(88)} stagger={0.4} dur={6} />
      {f >= w[29] && <Kinetic f={f} at={w[29]} text={"*the one\nyou did.*"} style={{ ...cap(130), marginTop: 10 }} stagger={0.4} dur={6} />}
    </Center>
    <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + 0.04 * lerp(f, w[25], w[33], 0, 1)})` }}>
      <OpenBook x={W / 2} y={1250} w={1000} page={312} ribbon
        right={(
          <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ position: "absolute", left: 56, right: 56, top: 70 }}><Lines n={5} w={360} at={w[25]} f={f} seed={33} /></div>
            {f >= w[31] && <Kinetic f={f} at={w[31]} text="the end." style={{ ...big(76, C.ink), marginTop: 120 }} mode="wipe" />}
            {f >= w[32] && <div style={{ width: 60 * lerp(f, w[32], w[32] + 8, 0, 1), height: 6, borderRadius: 3, background: C.blue, marginTop: 26 }} />}
          </div>
        )} />
    </div>
  </>
);

const DAYS = ["M", "T", "W", "T", "F", "S", "S"];
const Week: React.FC<{ f: number }> = ({ f }) => (
  <>
    <Center top={260}>
      <div style={{ transform: `scale(${1 + kick(f, w[33], 0.1)})` }}><Kinetic f={f} at={w[33]} text="*30 minutes.*" mode="slam" style={cap(140)} stagger={0.5} dur={4} /></div>
      {f >= w[35] && <Kinetic f={f} at={w[35]} text="every day." style={{ ...cap(120), marginTop: 10 }} stagger={0.5} dur={6} />}
    </Center>
    <div style={{ position: "absolute", left: 60, top: 1050, width: 960, display: "flex", justifyContent: "space-between" }}>
      {DAYS.map((d, i) => {
        const at = w[35] + i * 3.6;
        const p = backOut(lerp(f, at, at + 6, 0, 1));
        return (
          <div key={i} style={{ width: 118, display: "flex", flexDirection: "column", alignItems: "center", gap: 20 }}>
            <div style={mono(36, "white")}>{d}</div>
            <div style={{ width: 118, height: 150, borderRadius: 22, background: "#1F1F29", position: "relative", overflow: "hidden" }}>
              <div style={{ position: "absolute", inset: 0, background: C.yellow, transform: `scale(${f >= at ? p : 0})`, borderRadius: 22 }} />
              {f >= at && (
                <svg width={118} height={150} style={{ position: "absolute" }}>
                  <path d="M 30 55 L 59 63 L 88 55 L 88 100 L 59 108 L 30 100 Z" fill="none" stroke={C.ink} strokeWidth={6} strokeLinejoin="round" opacity={p} />
                  <line x1={59} y1={63} x2={59} y2={108} stroke={C.ink} strokeWidth={6} opacity={p} />
                </svg>
              )}
            </div>
          </div>
        );
      })}
    </div>
  </>
);

const PARTS = [Question, Chapter, Story, Poems, NewBook, TheEnd, Week];

// the music's beat (measured): the backgrounds breathe on it
const BEAT_S = 0.6966, BEAT0 = 1.068;
const beatKick = (f: number) => { const t = f / 30 - BEAT0; if (t < 0) return 0; const ph = (t % BEAT_S) * 30; return Math.exp(-ph / 4); };

// one part on screen: arrives in 3-D with motion blur, then the camera keeps creeping in
const Shot: React.FC<{ f: number; i: number; x: number; children: React.ReactNode }> = ({ f, i, x, children }) => {
  const a = CUTS[i], b = CUTS[i + 1] ?? a + 90;
  const push = Math.pow(1.07, lerp(f, a, b, 0, 1, (q) => q));
  const speed = Math.abs(x) / W;                                // 0..1 while sliding
  const ry = (x / W) * -28;
  const bk = beatKick(f);
  return (
    <AbsoluteFill style={{ background: BG[i], transform: `translateX(${x}px)`, overflow: "hidden" }}>
      {/* a big faint ring that breathes on the beat */}
      <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <circle cx={W / 2} cy={1150} r={620 + 30 * bk} fill="none" stroke={BG[i] === C.yellow ? "rgba(22,22,28,0.08)" : "rgba(255,255,255,0.05)"} strokeWidth={90} />
        <circle cx={W / 2} cy={1150} r={420 + 18 * bk} fill="none" stroke={BG[i] === C.yellow ? "rgba(22,22,28,0.06)" : "rgba(252,206,33,0.06)"} strokeWidth={24} />
      </svg>
      <AbsoluteFill style={{ perspective: 2200 }}>
        <AbsoluteFill style={{ transform: `rotateY(${ry}deg) scale(${push * (1 - 0.08 * speed)})`, transformOrigin: "50% 55%", filter: speed > 0.03 ? `blur(${speed * 10}px)` : undefined }}>
          {children}
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Fits: React.FC = () => {
  const f = useCurrentFrame();
  const i = part(f);
  const Cur = PARTS[i];
  const Prev = i > 0 ? PARTS[i - 1] : null;
  const x = i > 0 ? slide(f, CUTS[i]) : 0;
  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Audio src={staticFile("fits/mix.wav")} />
      {Prev && x > 0 && <Shot f={f} i={i - 1} x={x - W}><Prev f={f} /></Shot>}
      <Shot f={f} i={i} x={x}><Cur f={f} /></Shot>
      <EndCard f={f} at={T.end} t30={w[39]} scan={w[40]} live={w[43]} />
      <Grain />
    </AbsoluteFill>
  );
};
