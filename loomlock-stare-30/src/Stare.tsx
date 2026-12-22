import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { C, DISPLAY, MONO, P, S0, S1, TM } from "./timeline";

// The stare (narrated): "You have no idea what happens when you stare at this dot." (how long is the reveal) Then 30 real seconds of the dot, a countdown and
// a tick a second. Time's up on the drop: "felt like forever, right? now imagine 30 minutes. take back 30 minutes a day."
// The dot stays the anchor of every frame, then grows into the yellow end card.

const fontHandle = delayRender("fonts");
const faces = [
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-900-normal.woff2")})`, { weight: "900" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-700-normal.woff2")})`, { weight: "700" }),
];
Promise.all(faces.map((f) => f.load().then((l) => document.fonts.add(l)))).then(() => continueRender(fontHandle));

const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const out = Easing.bezier(0.16, 1, 0.3, 1);
const RISE = 6; // frames a line takes to rise out of its mask

// ---------------------------------------------------------------- type
// Big lines are written as "plain *yellow* text\nsecond line": *...* is the accent, \n a line break.
// Every line sits in a mask with room around the glyphs (accents, descenders, shadow), so nothing is cut.
type Mode = "rise" | "slam" | "pop" | "drop" | "scatter" | "wipe";
const backOut = Easing.bezier(0.34, 1.56, 0.64, 1);
const MASK: React.CSSProperties = { overflow: "hidden", padding: "0.25em 0.3em 0.32em", margin: "-0.25em -0.3em -0.32em" };

const parse = (text: string) =>
  text.split("\n").map((line) => line.split("*").map((t, i) => ({ t, accent: i % 2 === 1 })));

/** Per-letter animated text. at = null: already in place (no animation). */
const Kinetic: React.FC<{
  f: number;
  at: number | null;
  text: string;
  style: React.CSSProperties;
  mode?: Mode;
  stagger?: number;
  dur?: number;
  wave?: number | null; // frame at which the accent letters do one hop
}> = ({ f, at, text, style, mode = "rise", stagger = 1.1, dur = 8, wave = null }) => {
  if (at !== null && f < at) return null;
  let k = 0;
  return (
    <div style={style}>
      {parse(text).map((segs, li) => (
        <div
          key={li}
          style={{
            ...(mode === "rise" || mode === "drop" ? MASK : {}),
            whiteSpace: "nowrap",
            ...(mode === "wipe"
              ? (() => {
                  const w = at === null ? 1 : out(interpolate(f - at - li * 4, [0, 9], [0, 1], clamp));
                  return { clipPath: `inset(-0.3em ${(1 - w) * 100}% -0.35em -0.3em)`, transform: `translateX(${(1 - w) * -40}px)` };
                })()
              : {}),
          }}
        >
          {segs.map((seg, si) =>
            seg.t.split("").map((ch, ci) => {
              const idx = k++;
              const t = at === null ? 99 : f - at - idx * stagger;
              const p = interpolate(t, [0, dur], [0, 1], clamp);
              const e = backOut(p);
              let tr = "";
              let vis = t >= 0;
              if (mode === "rise") tr = `translateY(${(1 - e) * 115}%) rotate(${(1 - p) * 12}deg)`;
              if (mode === "slam") tr = `translateY(${(1 - e) * -18}%) scale(${1 + (1 - e) * 0.45})`;
              if (mode === "drop") tr = `translateY(${(1 - e) * -115}%) rotate(${(1 - p) * -10}deg)`;
              if (mode === "scatter") {
                const rx = Math.sin(idx * 91.7 + 3) * 260, ry = Math.sin(idx * 47.3 + 1) * 320, rr = Math.sin(idx * 13.1) * 70;
                tr = `translate(${(1 - e) * rx}px, ${(1 - e) * ry}px) rotate(${(1 - e) * rr}deg)`;
              }
              if (mode === "wipe") vis = true;
              if (mode === "pop") tr = `scale(${1 + (1 - e) * 0.6}) translateY(${(1 - e) * 20}%)`;
              if (wave !== null && seg.accent && f >= wave) {
                const w = interpolate(f - wave - idx * 1.2, [0, 9], [0, 1], clamp);
                tr += ` translateY(${-Math.sin(w * Math.PI) * 22}%)`;
              }
              return (
                <span
                  key={`${si}-${ci}`}
                  style={{
                    display: "inline-block",
                    whiteSpace: "pre",
                    color: seg.accent ? C.yellow : undefined,
                    transform: tr,
                    transformOrigin: "50% 80%",
                    visibility: vis ? "visible" : "hidden",
                  }}
                >
                  {ch}
                </span>
              );
            })
          )}
        </div>
      ))}
    </div>
  );
};

/** The small Space Mono line types itself on, one letter a frame, with a block cursor while it types. */
const Typed: React.FC<{ f: number; at: number | null; text: string; style: React.CSSProperties }> = ({ f, at, text, style }) => {
  if (at !== null && f < at) return null;
  const n = at === null ? text.length : Math.min(text.length, Math.floor((f - at) * 1.5) + 1);
  return (
    <div style={{ ...style, whiteSpace: "pre" }}>
      {text.slice(0, n)}
      {n < text.length && <span style={{ display: "inline-block", width: "0.55em", height: "0.9em", background: style.color, verticalAlign: "-0.1em", marginLeft: 4 }} />}
    </div>
  );
};

const smallStyle = (color = C.yellow): React.CSSProperties => ({
  fontFamily: MONO,
  fontWeight: 700,
  fontSize: 58,
  letterSpacing: 1,
  color,
  lineHeight: 1.3,
});
const bigStyle = (size = 132, color = "white"): React.CSSProperties => ({
  fontFamily: DISPLAY,
  fontWeight: 900,
  fontSize: size,
  letterSpacing: -size * 0.035,
  lineHeight: 1.0,
  color,
});
const shadow = "0 4px 30px rgba(0,0,0,0.45)";

const mono = (size = 52, color = C.yellow): React.CSSProperties => ({ ...smallStyle(color), fontSize: size });
const kick = (f: number, at: number, k = 0.08) => (f >= at ? k * Math.exp(-(f - at) / 3) : 0);
const fadeOut = (f: number, a: number, b: number) => 1 - interpolate(f, [a, b], [0, 1], clamp);
const win = (f: number, a: number, b: number) => f >= a && f < b;

const CX = W / 2, CY = 1000, R = 34; // the dot
const Above: React.FC<{ children: React.ReactNode; top?: number; o?: number }> = ({ children, top = 360, o = 1 }) => (
  <div style={{ position: "absolute", left: 0, width: W, top, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", opacity: o }}>{children}</div>
);
const Below: React.FC<{ children: React.ReactNode; top?: number; o?: number }> = ({ children, top = 1110, o = 1 }) => (
  <div style={{ position: "absolute", left: 0, width: W, top, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", opacity: o }}>{children}</div>
);

const Dot: React.FC<{ f: number }> = ({ f }) => {
  const breathe = win(f, S0, S1) ? 1 + 0.05 * Math.sin(((f - S0) / 30) * ((2 * Math.PI) / 4)) : 1;
  const pop = backOut(interpolate(f, [0, 6], [0.6, 1], clamp));
  const grow = interpolate(f, [P(14.5) - 2, P(14.5) + 9], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const r = R * pop * breathe * (1 + kick(f, S1, 0.6)) * Math.pow(1200 / R, grow);
  const ring = interpolate(f, [S0, S1], [0, 1], clamp);
  const ringO = win(f, S0, S1 + 12) ? (f < S1 ? 0.35 : 0.35 + 0.65 * fadeOut(f, S1, S1 + 12)) : 0;
  const rr = 74, circ = 2 * Math.PI * rr;
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {ringO > 0 && (
          <circle cx={CX} cy={CY} r={rr} fill="none" stroke={C.yellow} strokeWidth={4} opacity={ringO}
            strokeDasharray={`${circ * ring} ${circ}`} transform={`rotate(-90 ${CX} ${CY})`} strokeLinecap="round" />
        )}
        <circle cx={CX} cy={CY} r={r} fill={C.yellow} />
      </svg>
    </AbsoluteFill>
  );
};

// 0 s to "Go.": the dare, revealed with the narration ("You have no idea what happens when you stare at this dot.
// Ready? Go."). How long is not said: "30 seconds" is the reveal after the drop.
const Dare: React.FC<{ f: number }> = ({ f }) => {
  if (f >= S0 + 30) return null;
  const o = fadeOut(f, TM.ready - 4, TM.ready + 6);
  const goO = fadeOut(f, S0 + 18, S0 + 30);
  return (
    <>
      <Above top={260} o={o}>
        <Typed f={f} at={null} text="you have no idea" style={mono(60, "white")} />
        <Typed f={f} at={TM.what} text="what happens when you" style={mono(60, "white")} />
        <div style={{ height: 16 }} />
        <div style={{ transform: `scale(${1 + kick(f, TM.stare, 0.08)})` }}>
          <Kinetic f={f} at={TM.stare} text="*stare* at" style={{ ...bigStyle(180), lineHeight: 0.95 }} mode="slam" stagger={0.6} dur={4} />
        </div>
        <div style={{ transform: `scale(${1 + kick(f, TM.this, 0.08)})` }}>
          <Kinetic f={f} at={TM.this} text="this *dot.*" style={{ ...bigStyle(180), lineHeight: 0.95 }} mode="slam" stagger={0.6} dur={4} />
        </div>
      </Above>
      {f >= TM.ready && f < S0 && (
        <Below top={1140}>
          <Typed f={f} at={TM.ready} text="ready?" style={mono(70, "white")} />
        </Below>
      )}
      {f >= S0 - 1 && (
        <Below top={1110} o={goO}>
          <div style={{ transform: `scale(${1 + kick(f, S0 - 1, 0.12)})` }}>
            <Kinetic f={f} at={S0 - 1} text="*go.*" style={bigStyle(220)} mode="slam" stagger={0.8} dur={4} />
          </div>
        </Below>
      )}
    </>
  );
};

// 3.5-33.5 s: the stare
const PROMPTS: [number, string][] = [[5, "stare at this dot."], [15, "keep staring."], [21, "still with me?"], [26, "almost."]];
const Stare30: React.FC<{ f: number }> = ({ f }) => {
  if (!win(f, S0, S1 + 8)) return null;
  const sec = Math.floor((f - S0) / 30);
  const left = f >= S1 ? 0 : 30 - sec;
  const p = PROMPTS.find(([s]) => win(f, S0 + s * 30, S0 + s * 30 + 60));
  const pO = p ? Math.min(interpolate(f - S0 - p[0] * 30, [0, 8], [0, 1], clamp), fadeOut(f - S0 - p[0] * 30, 50, 60)) : 0;
  return (
    <>
      {left <= 3 && left > 0 && (
        <Below top={1090}>
          <div style={{ ...mono(110, C.yellow), transform: `scale(${1 + kick(f, S0 + (30 - left) * 30, 0.2)})` }}>{left}</div>
        </Below>
      )}
      {p && (
        <Below top={1260} o={pO}>
          <div style={{ ...mono(46, "white"), opacity: 0.6 }}>{p[1]}</div>
        </Below>
      )}
    </>
  );
};

// 33.5 s on: the payoff, on the beat
const Payoff: React.FC<{ f: number }> = ({ f }) => (
  <>
    {win(f, S1, P(6)) && (
      <>
        <Above top={300}>
          <div style={{ transform: `scale(${1 + kick(f, S1, 0.12)})` }}>
            <Kinetic f={f} at={S1} text="*30*" style={{ ...bigStyle(440), lineHeight: 0.9, letterSpacing: -18 }} mode="slam" stagger={1.2} dur={4} />
          </div>
          <Kinetic f={f} at={S1 + 8} text="seconds." style={bigStyle(150)} mode="wipe" />
        </Above>
        <Below top={1120}>
          <Kinetic f={f} at={P(2)} text={"felt like\nforever, right?"} style={{ ...bigStyle(100), textAlign: "center" }} mode="wipe" />
        </Below>
      </>
    )}
    {win(f, P(6), P(10)) && (
      <>
        <Above top={300}>
          <Typed f={f} at={P(6)} text="now imagine" style={mono(64, "white")} />
          <div style={{ transform: `scale(${1 + kick(f, P(6) + 16, 0.1)})` }}>
            <Kinetic f={f} at={P(6) + 16} text="*30*" style={{ ...bigStyle(440), lineHeight: 0.9, letterSpacing: -18 }} mode="slam" stagger={1.2} dur={4} />
          </div>
        </Above>
        <Below top={1120}>
          <Kinetic f={f} at={P(6) + 24} text="minutes." style={bigStyle(170)} mode="wipe" />
        </Below>
      </>
    )}
    {win(f, P(10), P(14.5)) && (
      <>
        <Above top={700}>
          <Kinetic f={f} at={P(10)} text="take back" style={bigStyle(150)} stagger={0.5} dur={6} />
        </Above>
        <Below top={1120}>
          <Kinetic f={f} at={P(10) + 15} text="*30 minutes*" style={bigStyle(150)} mode="slam" stagger={0.5} dur={4} />
          <Kinetic f={f} at={P(10) + 30} text="a day." style={bigStyle(150)} stagger={0.5} dur={6} />
        </Below>
      </>
    )}
  </>
);

// end card: the dot became the yellow screen
const End: React.FC<{ f: number }> = ({ f }) => {
  const at = P(14.5) + 6;
  if (f < at) return null;
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 80, top: 220 }}>
        <Typed f={f} at={at} text="#DoYour30" style={{ ...smallStyle(C.ink), fontSize: 52 }} />
      </div>
      <div style={{ position: "absolute", left: 80, top: 330 }}>
        <Kinetic f={f} at={at} text="Do your" style={bigStyle(150, C.ink)} />
        <Kinetic f={f} at={TM.thirty_end} text="30." mode="slam" stagger={1.5} dur={6} style={{ ...bigStyle(560, C.ink), letterSpacing: -36, marginLeft: -16, lineHeight: 0.86 }} />
      </div>
      <div style={{ position: "absolute", left: 80, top: 1080 }}>
        <Kinetic f={f} at={P(17.5)} text="Scan a key." style={bigStyle(132, C.ink)} />
        <div style={{ height: 18 }} />
        <Typed f={f} at={TM.live} text="Live now, post later." style={{ ...smallStyle(C.ink), fontSize: 48 }} />
      </div>
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ zIndex: 200, pointerEvents: "none", opacity: 0.05, mixBlendMode: "overlay" }}>
      <svg width={W} height={H}>
        <filter id={`g${f}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} />
        </filter>
        <rect width={W} height={H} filter={`url(#g${f})`} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- assembly
export const Stare: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: C.screen }}>
      <Audio src={staticFile("mix.wav")} />
      <Dot f={f} />
      <AbsoluteFill style={{ textShadow: shadow }}>
        <Dare f={f} />
        <Stare30 f={f} />
        <Payoff f={f} />
      </AbsoluteFill>
      <End f={f} />
      <Grain />
    </AbsoluteFill>
  );
};
