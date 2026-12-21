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
import { C, DISPLAY, MONO, SHOTS, T, fr } from "./timeline";

// v3: cuts follow the bars, the picture never bounces, and only four moments hit hard
// (the open, the break, "Exactly." on the drop, the end card). One text system throughout:
// a small Space Mono line over a big Montserrat line, bottom left, rising out of a mask.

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
type Mode = "rise" | "slam" | "pop";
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
        <div key={li} style={{ ...(mode === "rise" ? MASK : {}), whiteSpace: "nowrap" }}>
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
    src={staticFile(`v3/${name}.mp4`)}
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

// ---------------------------------------------------------------- hook + montage + burst
const Shots: React.FC = () => (
  <>
    {SHOTS.map((s, i) => (
      <Sequence key={i} from={s.f0} durationInFrames={s.f1 - s.f0}>
        <AbsoluteFill>
          <Clip name={s.clip} startFrom={s.startFrom} rate={s.rate} />
          <Shade k={i === 0 ? 0.7 : 0.6} />
        </AbsoluteFill>
      </Sequence>
    ))}
  </>
);

const Words: React.FC = () => {
  const f = useCurrentFrame();
  if (f >= fr(T.twist)) return null;
  // hook: the whole question is on screen from the very first frame
  if (f < fr(T.montage)) {
    return (
      <div style={{ position: "absolute", left: 80, bottom: 500, textShadow: shadow }}>
        <Kinetic f={f} at={null} text={"What can\nyou do in\n*30 minutes?*"} style={bigStyle(125)} wave={fr(2)} />
      </div>
    );
  }
  const i = SHOTS.findIndex((s) => f >= s.f0 && f < s.f1);
  const s = SHOTS[i];
  const burst = s.from >= T.burst;
  // "30 min =" rises once, then holds; the big line rises on every montage cut and hard-swaps in the burst
  return (
    <Label
      f={f}
      small={s.small}
      big={s.big}
      smallAt={fr(T.montage)}
      bigAt={s.f0}
      size={burst ? 170 : 132}
      mode={burst ? "pop" : "rise"}
    />
  );
};

// ---------------------------------------------------------------- twist: one held shot on the break
const fmt = (min: number) => {
  const sec = Math.max(0, Math.min(1800, Math.round(min * 60)));
  return `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;
};

const Twist: React.FC = () => {
  const f = useCurrentFrame() + fr(T.twist);
  // the clock runs, it doesn't tick: 00:00 -> 30:00 accelerating over the first bar, then sits there
  const run = interpolate(f, [fr(T.twist) + 4, fr(T.twist2)], [0, 30], { ...clamp, easing: Easing.in(Easing.cubic) });
  const done = f >= fr(T.twist2);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <Clip name="scroll2" startFrom={20} style={{ filter: "saturate(0.6) brightness(0.85)" }} />
      <Shade k={0.75} />
      <div style={{ position: "absolute", top: 250, width: W, display: "flex", justifyContent: "center" }}>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 18,
            padding: "14px 34px 14px 28px",
            borderRadius: 999,
            background: "rgba(11,11,16,0.85)",
          }}
        >
          <div style={{ width: 20, height: 20, borderRadius: 10, background: done ? C.yellow : "#ff4d3d" }} />
          <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 60, color: "white", letterSpacing: 2 }}>{fmt(run)}</div>
        </div>
      </div>
      {f < fr(T.twist2) ? (
        <Label f={f} small="or" big={"30 min\nof this."} smallAt={fr(T.twist)} bigAt={fr(T.twist)} />
      ) : (
        <Label f={f} small="felt like" big={"*30 seconds*,\nright?"} smallAt={fr(T.twist2)} bigAt={fr(T.twist2)} />
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the drop
const Exactly: React.FC = () => {
  const f = useCurrentFrame();
  const punch = 1 + 0.07 * Math.exp(-f / 3);
  return (
    <AbsoluteFill style={{ background: C.screen }}>
      <div style={{ position: "absolute", left: 80, top: 840, transformOrigin: "left center", transform: `scale(${punch})` }}>
        <Kinetic f={f} at={0} text={"Exactly*.*"} style={bigStyle(210)} mode="slam" stagger={0.8} dur={5} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- real life
const Live: React.FC = () => {
  const f = useCurrentFrame() + fr(T.live);
  return (
    <AbsoluteFill>
      <Clip name="hug1" startFrom={20} />
      <Shade k={0.6} />
      <Label f={f} small="apps pause," big="life doesn't." smallAt={fr(T.live)} bigAt={fr(T.live) + 5} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end card: Do your 30. / Scan a key.
const EndCard: React.FC = () => {
  const f = useCurrentFrame() + fr(T.end);
  return (
    <AbsoluteFill style={{ background: C.yellow }}>
      <div style={{ position: "absolute", left: 80, top: 330 }}>
        <Kinetic f={f} at={fr(T.end)} text="Do your" style={bigStyle(150, C.ink)} />
        <Kinetic
          f={f}
          at={fr(T.end + 1)}
          text="30."
          mode="slam"
          stagger={1.5}
          dur={6}
          style={{ ...bigStyle(560, C.ink), letterSpacing: -36, marginLeft: -16, lineHeight: 0.86 }}
        />
      </div>
      <div style={{ position: "absolute", left: 80, top: 1080 }}>
        <Kinetic f={f} at={fr(T.scan)} text="Scan a key." style={bigStyle(132, C.ink)} />
        <div style={{ height: 18 }} />
        <Typed f={f} at={fr(T.scan) + 12} text="Live now, post later." style={{ ...smallStyle(C.ink), fontSize: 48 }} />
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
export const Reel: React.FC = () => (
  <AbsoluteFill style={{ background: "black" }}>
    <Audio src={staticFile("mix.wav")} />
    <Shots />
    <Words />
    <Sequence from={fr(T.twist)} durationInFrames={fr(T.exactly) - fr(T.twist)}>
      <Twist />
    </Sequence>
    <Sequence from={fr(T.exactly)} durationInFrames={fr(T.live) - fr(T.exactly)}>
      <Exactly />
    </Sequence>
    <Sequence from={fr(T.live)} durationInFrames={fr(T.end) - fr(T.live)}>
      <Live />
    </Sequence>
    <Sequence from={fr(T.end)}>
      <EndCard />
    </Sequence>
    <Grain />
  </AbsoluteFill>
);
