import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
    OffthreadVideo,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { C, DISPLAY, MONO, T, fr } from "./timeline";

// The dare: "I bet you can't do 30 minutes of ONE thing." A fast list of what those 30 minutes could be,
// one per beat, then "Prove it." on the drop, a clock racing to 30:00, a tag, and the end card.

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

/** Bottom-left label block: the one place words live over footage. */
const Label: React.FC<{
  f: number;
  small: string;
  big: string;
  smallAt: number | null;
  bigAt: number | null;
  size?: number;
  mode?: Mode;
}> = ({ f, small, big, smallAt, bigAt, size, mode }) => (
  <div style={{ position: "absolute", left: 80, bottom: 500, textShadow: shadow }}>
    <Typed f={f} at={smallAt} text={small} style={smallStyle()} />
    <Kinetic f={f} at={bigAt} text={big} style={bigStyle(size)} mode={mode} stagger={mode === "pop" ? 0.5 : 0.55} dur={mode === "pop" ? 4 : 7} />
  </div>
);

// ---------------------------------------------------------------- footage
const Clip: React.FC<{ name: string; startFrom: number; rate?: number; style?: React.CSSProperties }> = ({ name, startFrom, rate = 1, style }) => (
  <OffthreadVideo
    src={staticFile(`clips/${name}.mp4`)}
    startFrom={Math.max(0, startFrom)}
    playbackRate={rate}
    muted
    style={{ position: "absolute", width: W, height: H, objectFit: "cover", ...style }}
  />
);

const Shade: React.FC<{ k?: number }> = ({ k = 0.6 }) => (
  <AbsoluteFill
    style={{
      background: `linear-gradient(180deg, rgba(0,0,0,${k * 0.35}) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 42%, rgba(0,0,0,${k}) 72%, rgba(0,0,0,${k * 0.85}) 100%)`,
    }}
  />
);

const mono = (size = 52, color = C.yellow): React.CSSProperties => ({ ...smallStyle(color), fontSize: size });

/** "40" drawn as an outline that fills up with yellow from the bottom. */
const OutlineNum: React.FC<{ f: number; at: number; text: string; size: number }> = ({ f, at, text, size }) => {
  const draw = backOut(interpolate(f - at, [0, 6], [0, 1], clamp));
  const fill = out(interpolate(f - at, [5, 16], [0, 1], clamp));
  const st: React.CSSProperties = { ...bigStyle(size), lineHeight: 0.9, letterSpacing: -size * 0.04 };
  return (
    <div style={{ position: "relative", transform: `scale(${0.8 + 0.2 * draw})`, transformOrigin: "100% 100%", opacity: draw > 0 ? 1 : 0 }}>
      <div style={{ ...st, color: "transparent", WebkitTextStroke: "7px white" }}>{text}</div>
      <div style={{ ...st, position: "absolute", inset: 0, color: C.yellow, clipPath: `inset(${(1 - fill) * 100}% 0 0 0)` }}>{text}</div>
    </div>
  );
};

/** Ink text on yellow bars that wipe in first, line by line. */
const Boxed: React.FC<{ f: number; at: number; lines: string[]; size: number }> = ({ f, at, lines, size }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
    {lines.map((l, i) => {
      const bar = out(interpolate(f - at - i * 4, [0, 7], [0, 1], clamp));
      return (
        <div key={i} style={{ position: "relative", padding: "0.06em 0.28em 0.12em" }}>
          <div style={{ position: "absolute", inset: 0, background: C.yellow, transform: `scaleX(${bar}) rotate(${i % 2 ? 1.5 : -1.5}deg)`, transformOrigin: i % 2 ? "right" : "left" }} />
          <Kinetic f={f} at={at + 4 + i * 4} text={l} style={{ ...bigStyle(size, C.ink), position: "relative" }} stagger={0.6} dur={6} />
        </div>
      );
    })}
  </div>
);

/** The footage is only seen through the letters; then the camera flies through them. */
const Knockout: React.FC<{ f: number; at: number; end: number; text: string }> = ({ f, at, end, text }) => {
  const pop = backOut(interpolate(f - at, [0, 5], [0, 1], clamp));
  const fly = interpolate(f, [end - 13, end - 2], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const sc = (0.6 + 0.4 * pop) * Math.pow(26, fly);
  return (
    <AbsoluteFill style={{ background: "black", mixBlendMode: "multiply", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...bigStyle(560), color: "white", letterSpacing: -30, lineHeight: 1, transform: `scale(${sc})`, transformOrigin: "47% 52%" }}>{text}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- twist: one held shot on the break
const fmt = (min: number) => {
  const sec = Math.max(0, Math.min(1800, Math.round(min * 60)));
  return `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;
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

// ---------------------------------------------------------------- scenes
// Every scene gets the global frame f, so all timings read in beats: fr(b).
const Inner: React.FC<{ off: number; render: (f: number) => React.ReactNode }> = ({ off, render }) => {
  const f = useCurrentFrame() + off;
  return <AbsoluteFill>{render(f)}</AbsoluteFill>;
};
const Part: React.FC<{ b0: number; b1: number; render: (f: number) => React.ReactNode }> = ({ b0, b1, render }) => (
  <Sequence from={fr(b0)} durationInFrames={fr(b1) - fr(b0)}>
    <Inner off={fr(b0)} render={render} />
  </Sequence>
);
const pos = (st: React.CSSProperties, kids: React.ReactNode) => <div style={{ position: "absolute", textShadow: shadow, ...st }}>{kids}</div>;
const kick = (f: number, at: number, k = 0.08) => (f >= at ? k * Math.exp(-(f - at) / 3) : 0);

// b0-2: the dare. Frame 0 already reads "I bet"; the dare lands over someone about to jump.
const Open = (f: number) => (
  <>
    <Clip name="jump2" startFrom={0} style={{ filter: "brightness(0.6) saturate(1.1)" }} />
    <Shade k={0.5} />
    <div style={{ position: "absolute", left: 0, width: W, top: 470, textAlign: "center", textShadow: shadow }}>
      <div style={{ transform: `scale(${1 + kick(f, 0, 0.12)})` }}>
        <Kinetic f={f} at={null} text="I bet" style={{ ...bigStyle(320), lineHeight: 0.95 }} />
      </div>
      <div style={{ transform: `scale(${1 + kick(f, fr(1), 0.1)})` }}>
        <Kinetic f={f} at={fr(1)} text={"you\n*can't.*"} style={{ ...bigStyle(320), lineHeight: 0.95 }} mode="slam" stagger={0.6} dur={4} />
      </div>
    </div>
  </>
);

// b2-4: what the dare is.
const Minutes = (f: number) => (
  <>
    <Clip name="puzzle1" startFrom={0} />
    <Shade k={0.75} />
    {pos(
      { left: 80, top: 280 },
      <>
        <Typed f={f} at={fr(2)} text="do" style={mono(70, "white")} />
        <div style={{ transform: `scale(${1 + kick(f, fr(2) + 2)})`, transformOrigin: "left center" }}>
          <Kinetic f={f} at={fr(2) + 2} text="*30*" style={{ ...bigStyle(520), lineHeight: 0.9, letterSpacing: -20 }} mode="slam" stagger={1.2} dur={4} />
        </div>
        <Kinetic f={f} at={fr(2) + 6} text="minutes" style={bigStyle(190)} mode="wipe" />
      </>
    )}
    {pos({ left: 0, width: W, bottom: 330 }, <Boxed f={f} at={fr(3)} lines={["of ONE", "thing."]} size={130} />)}
  </>
);

// b4-12: one dare per beat; the words move round the frame and change size and entrance with the picture.
type Dare = { clip: string; start: number; rate?: number; k?: number; filter?: string; look: (f: number, at: number) => React.ReactNode };
const LIST: Dare[] = [
  { clip: "climb1", start: 180, look: (f, at) => pos({ right: 90, top: 420, textAlign: "right" }, <Kinetic f={f} at={at} text="climb." style={bigStyle(280)} mode="drop" stagger={0.6} dur={5} />) },
  { clip: "jump1", start: 120, look: (f, at) => pos({ left: 80, bottom: 420 }, <Kinetic f={f} at={at} text={"jump\n*in.*"} style={bigStyle(300)} mode="slam" stagger={0.6} dur={4} />) },
  { clip: "paint1", start: 80, look: (f, at) => pos({ left: 0, width: W, top: 1180 }, <Boxed f={f} at={at} lines={["paint."]} size={200} />) },
  { clip: "knit2", start: 0, k: 0.85, look: (f, at) => pos({ left: 0, width: W, top: 300, textAlign: "center" }, <Kinetic f={f} at={at} text="*knit.*" style={bigStyle(330)} mode="scatter" stagger={0.35} dur={6} />) },
  { clip: "skip2", start: 30, look: (f, at) => pos({ right: 90, bottom: 420, textAlign: "right" }, <Kinetic f={f} at={at} text="*skip.*" style={bigStyle(330)} mode="wipe" />) },
  { clip: "bike2", start: 60, look: (f, at) => pos({ left: 0, width: W, top: 760, display: "flex", justifyContent: "center" }, <OutlineNum f={f} at={at} text="ride." size={380} />) },
  { clip: "stars1", start: 0, filter: "brightness(1.7) contrast(1.1)", look: (f, at) => pos({ left: 80, top: 420 }, <Kinetic f={f} at={at} text={"star\n*gaze.*"} style={bigStyle(260)} mode="wipe" />) },
  { clip: "puzzle2", start: 30, look: (f, at) => pos({ left: 80, bottom: 460 }, <Kinetic f={f} at={at} text="*puzzle.*" style={bigStyle(200)} mode="pop" stagger={0.5} dur={4} />) },
];

// b12-14: the build.
const Whole = (f: number) => (
  <AbsoluteFill style={{ background: C.blue }}>
    <div style={{ position: "absolute", left: 0, width: W, top: 300, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <Typed f={f} at={fr(T.whole)} text="for" style={mono(70, "white")} />
      <div style={{ transform: `scale(${1 + kick(f, fr(T.whole) + 2, 0.1)})` }}>
        <Kinetic f={f} at={fr(T.whole) + 2} text="*30*" style={{ ...bigStyle(620), lineHeight: 0.9, letterSpacing: -24 }} mode="slam" stagger={1.2} dur={4} />
      </div>
      <Kinetic f={f} at={fr(T.whole) + 7} text={"whole\nminutes?"} style={{ ...bigStyle(170), textAlign: "center" }} mode="wipe" />
    </div>
  </AbsoluteFill>
);
const Rules = (f: number) => (
  <AbsoluteFill style={{ background: C.screen }}>
    {pos(
      { left: 80, top: 640 },
      <>
        <Typed f={f} at={fr(T.rules)} text="the rules:" style={mono(60)} />
        <div style={{ height: 20 }} />
        <Kinetic f={f} at={fr(T.rules) + 3} text="one thing." style={bigStyle(150)} stagger={0.6} dur={6} />
        <Kinetic f={f} at={fr(T.rules + 1)} text="*no switching.*" style={bigStyle(115)} stagger={0.5} dur={6} />
      </>
    )}
  </AbsoluteFill>
);

// b16: the drop.
const Prove = (f: number) => (
  <AbsoluteFill style={{ background: C.yellow }}>
    <div style={{ position: "absolute", left: 80, top: 600, transformOrigin: "left center", transform: `scale(${1 + kick(f, fr(T.prove), 0.08)})` }}>
      <Kinetic f={f} at={fr(T.prove)} text={"Prove\nit."} style={{ ...bigStyle(320, C.ink), lineHeight: 0.95 }} mode="slam" stagger={0.8} dur={4} />
    </div>
  </AbsoluteFill>
);

// b17-21: the clock races to 30:00 over half-beat cuts.
const RUN: [string, number, number?][] = [
  ["climb2", 30], ["skip1", 60], ["bike1", 150], ["paint2", 30], ["knit1", 60], ["five1", 340], ["puzzle1", 330], ["jump2", 40],
];
const Clock: React.FC<{ f: number }> = ({ f }) => {
  const m = interpolate(f, [fr(T.run), fr(T.done)], [0, 30], { ...clamp, easing: Easing.in(Easing.quad) });
  const done = f >= fr(T.done);
  const up = out(interpolate(f, [fr(T.tag), fr(T.tag) + 9], [0, 1], clamp));
  const sc = (1 + kick(f, fr(T.done), 0.25)) * (1 - 0.45 * up);
  return (
    <div style={{ position: "absolute", left: 0, width: W, top: 760 - 520 * up, textAlign: "center", transform: `scale(${sc})`, textShadow: shadow }}>
      <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 220, letterSpacing: 4, color: done ? C.yellow : "white", lineHeight: 1 }}>{fmt(m)}</div>
    </div>
  );
};
const RunOver = (f: number) => (
  <>
    {pos(
      { left: 80, top: 300 },
      <>
        <Typed f={f} at={fr(T.run)} text="30 minutes. go." style={mono(56)} />
        <Kinetic f={f} at={fr(T.run) + 2} text="Scan a key." style={bigStyle(130)} stagger={0.5} dur={6} />
      </>
    )}
    <Clock f={f} />
  </>
);

// b21-25: 30:00, then the tag.
const Tag = (f: number) => (
  <>
    <Clip name="cheer1" startFrom={150} />
    <Shade k={0.7} />
    <Clock f={f} />
    {f < fr(T.tag) && pos({ left: 0, width: W, top: 1010, textAlign: "center" }, <Kinetic f={f} at={fr(T.done) + 2} text="*done.*" style={bigStyle(170)} mode="slam" stagger={0.8} dur={4} />)}
    {pos(
      { left: 80, bottom: 400 },
      <>
        <Typed f={f} at={fr(T.tag)} text="tag someone" style={mono(64, "white")} />
        <Kinetic f={f} at={fr(T.tag) + 5} text={"who'd quit\nat *10*."} style={bigStyle(150)} stagger={0.5} dur={6} />
      </>
    )}
  </>
);

// b25: end card.
const End = (f: number) => (
  <AbsoluteFill style={{ background: C.yellow }}>
    {pos({ left: 80, top: 220, textShadow: "none" }, <Typed f={f} at={fr(T.end)} text="#DoYour30" style={{ ...smallStyle(C.ink), fontSize: 52 }} />)}
    <div style={{ position: "absolute", left: 80, top: 330 }}>
      <Kinetic f={f} at={fr(T.end)} text="Do your" style={bigStyle(150, C.ink)} />
      <Kinetic f={f} at={fr(T.end + 0.5)} text="30." mode="slam" stagger={1.5} dur={6} style={{ ...bigStyle(560, C.ink), letterSpacing: -36, marginLeft: -16, lineHeight: 0.86 }} />
    </div>
    <div style={{ position: "absolute", left: 80, top: 1080 }}>
      <Kinetic f={f} at={fr(T.scan)} text="Scan a key." style={bigStyle(132, C.ink)} />
      <div style={{ height: 18 }} />
      <Typed f={f} at={fr(T.scan) + 10} text="Live now, post later." style={{ ...smallStyle(C.ink), fontSize: 48 }} />
    </div>
  </AbsoluteFill>
);

// ---------------------------------------------------------------- assembly
export const Dare: React.FC = () => (
  <AbsoluteFill style={{ background: "black" }}>
    <Audio src={staticFile("mix.wav")} />
    <Part b0={0} b1={T.minutes} render={Open} />
    <Part b0={T.minutes} b1={T.list} render={Minutes} />
    {LIST.map((d, i) => (
      <Part
        key={i}
        b0={T.list + i}
        b1={T.list + i + 1}
        render={(f) => (
          <>
            <Clip name={d.clip} startFrom={d.start} rate={d.rate} style={d.filter ? { filter: d.filter } : undefined} />
            <Shade k={d.k ?? 0.65} />
            {pos({ left: 80, top: 210 }, <Typed f={f} at={i === 0 ? fr(T.list) : null} text="30 min of" style={mono(52)} />)}
            {d.look(f, fr(T.list + i))}
          </>
        )}
      />
    ))}
    <Part b0={T.whole} b1={T.rules} render={Whole} />
    <Part b0={T.rules} b1={T.prove} render={Rules} />
    <Part b0={T.prove} b1={T.run} render={Prove} />
    {RUN.map(([clip, start, rate], k) => (
      <Part key={clip} b0={T.run + k / 2} b1={T.run + (k + 1) / 2} render={() => (<><Clip name={clip} startFrom={start} rate={rate} /><Shade k={0.7} /></>)} />
    ))}
    <Part b0={T.run} b1={T.done} render={RunOver} />
    <Part b0={T.done} b1={T.end} render={Tag} />
    <Sequence from={fr(T.end)}>
      <Inner off={fr(T.end)} render={End} />
    </Sequence>
    <Grain />
  </AbsoluteFill>
);
