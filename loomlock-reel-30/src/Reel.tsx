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

type Look = (f: number, s: (typeof SHOTS)[number]) => React.ReactNode;
const pos = (st: React.CSSProperties, kids: React.ReactNode) => <div style={{ position: "absolute", textShadow: shadow, ...st }}>{kids}</div>;

// One look per shot: the words move around the frame and change size and entrance with the picture.
const LOOKS: Record<string, Look> = {
  pasta2: (f, s) =>
    pos({ left: 80, top: 300 }, <>
      <Typed f={f} at={s.f0} text="30 min =" style={mono()} />
      <Kinetic f={f} at={s.f0 + 2} text={"cook\n*dinner*"} style={bigStyle(190)} stagger={0.6} dur={7} />
    </>),
  call2: (f, s) =>
    pos({ left: 0, width: W, top: 980, display: "flex", flexDirection: "column", alignItems: "center", textShadow: "none" }, <>
      <Typed f={f} at={null} text="30 min =" style={{ ...mono(), textShadow: shadow, marginBottom: 18 }} />
      <Boxed f={f} at={s.f0} lines={["call", "grandma"]} size={150} />
    </>),
  book2: (f, s) =>
    pos({ right: 110, top: 420, display: "flex", flexDirection: "column", alignItems: "flex-end" }, <>
      <Typed f={f} at={null} text="30 min =" style={mono()} />
      <OutlineNum f={f} at={s.f0} text="40" size={520} />
      <Kinetic f={f} at={s.f0 + 6} text="pages" style={bigStyle(130)} mode="drop" stagger={0.7} dur={7} />
    </>),
  run1: (f, s) => (
    <>
      {pos({ left: 0, width: W, top: 640, textAlign: "center" }, <Kinetic f={f} at={s.f0} text="*5K*" style={{ ...bigStyle(520), lineHeight: 0.9 }} mode="slam" stagger={1.5} dur={5} />)}
      {pos({ left: 0, width: W, top: 560, textAlign: "center" }, <Typed f={f} at={null} text="30 min = a" style={mono(56, "white")} />)}
    </>
  ),
  sunset1: (f, s) => {
    const tr = interpolate(f, [s.f0, s.f1], [-0.04, 0.1]);
    return (
      <>
        {pos({ right: 120, top: 300 }, <Typed f={f} at={null} text="30 min =" style={mono()} />)}
        {pos(
          { left: 150, top: 1500, transform: "rotate(-90deg)", transformOrigin: "0 0" },
          <Kinetic f={f} at={s.f0} text="doing *nothing*" style={{ ...bigStyle(150), letterSpacing: `${tr}em` }} mode="wipe" />
        )}
      </>
    );
  },
  dog2: (f, s) =>
    pos({ right: 120, bottom: 560, textAlign: "right", display: "flex", flexDirection: "column", alignItems: "flex-end" }, <>
      <Typed f={f} at={null} text="30 min =" style={mono()} />
      <Kinetic f={f} at={s.f0} text={"walk\nthe *dog*"} style={bigStyle(170)} mode="scatter" stagger={0.5} dur={9} />
    </>),
  cards1: (f, s) =>
    pos({ left: 0, width: W, top: 720, display: "flex", flexDirection: "column", alignItems: "center" }, <>
      <Typed f={f} at={null} text="30 min =" style={mono()} />
      <Kinetic f={f} at={s.f0} text="a round of" style={bigStyle(110)} mode="wipe" />
      <Kinetic f={f} at={s.f0 + 5} text="*cards*" style={bigStyle(300)} mode="slam" stagger={1} dur={5} />
    </>),
};

// The burst: one word per half beat, each in a new place, size and entrance.
const BURST: { st: React.CSSProperties; size: number; mode: Mode; accent?: boolean }[] = [
  { st: { left: 80, top: 330 }, size: 230, mode: "pop" },
  { st: { right: 120, top: 760, textAlign: "right" }, size: 180, mode: "drop", accent: true },
  { st: { left: 0, width: W, top: 820, textAlign: "center" }, size: 330, mode: "slam" },
  { st: { left: 80, bottom: 560 }, size: 200, mode: "pop", accent: true },
  { st: { right: 120, top: 360, textAlign: "right" }, size: 260, mode: "drop" },
  { st: { left: 80, top: 860 }, size: 300, mode: "slam", accent: true },
  { st: { left: 0, width: W, top: 640, textAlign: "center" }, size: 380, mode: "pop" },
  { st: { right: 120, bottom: 600, textAlign: "right" }, size: 250, mode: "slam", accent: true },
];

/** The hook. Frame 0 already reads the whole question: a giant "30" you see the dancing couple through,
 *  punching on the beat; on beat 2 the camera flies through the 0 into the clip and the question lands small. */
const Hook: React.FC<{ f: number }> = ({ f }) => {
  const flyA = fr(2) + 2, flyB = fr(2) + 14;
  const fly = interpolate(f, [flyA, flyB], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const kick = (b: number) => (f >= fr(b) ? 0.07 * Math.exp(-(f - fr(b)) / 3) : 0);
  const punch = 1 + 0.1 * Math.exp(-f / 4) + kick(1) + kick(2);
  const sc = punch * Math.pow(2.6, fly);
  const fade = 1 - interpolate(f, [flyA, flyA + 6], [0, 1], clamp);
  const after = f >= flyB;
  return (
    <>
      {!after && (
        <AbsoluteFill style={{ background: `rgba(0,0,0,${1 - fly})`, mixBlendMode: "multiply" }}>
          <div style={{ position: "absolute", left: 0, width: W, top: 560, textAlign: "center", transform: `scale(${sc})`, transformOrigin: "50% 50%" }}>
            <span style={{ ...bigStyle(740), color: "white", letterSpacing: -10, lineHeight: 1 }}>30</span>
          </div>
        </AbsoluteFill>
      )}
      {!after && (
        <div style={{ position: "absolute", left: 0, width: W, opacity: fade, transform: `scale(${1 + fly * 0.6})` }}>
          <div style={{ position: "absolute", top: 400, width: W, textAlign: "center", ...mono(64, "white") }}>what can you do in</div>
          <div style={{ position: "absolute", top: 1330, width: W, textAlign: "center", ...bigStyle(210, C.yellow) }}>minutes?</div>
        </div>
      )}
      {after && (
        <div style={{ position: "absolute", left: 80, bottom: 500, textShadow: shadow }}>
          <Typed f={f} at={null} text="what can you do in" style={mono(52)} />
          <Kinetic f={f} at={flyB} text={"*30 minutes?*"} style={bigStyle(150)} mode="slam" stagger={0.5} dur={4} />
        </div>
      )}
    </>
  );
};

const Words: React.FC = () => {
  const f = useCurrentFrame();
  if (f >= fr(T.twist)) return null;
  if (f < fr(T.montage)) return <Hook f={f} />;
  const i = SHOTS.findIndex((s) => f >= s.f0 && f < s.f1);
  const s = SHOTS[i];
  if (s.from < T.burst) return <>{LOOKS[s.clip](f, s)}</>;
  const b = BURST[(i - SHOTS.findIndex((x) => x.from >= T.burst)) % BURST.length];
  return (
    <>
      {pos({ left: 80, top: 220 }, <Typed f={f} at={null} text="30 min =" style={mono(46)} />)}
      {pos(b.st, <Kinetic f={f} at={s.f0} text={b.accent ? `*${s.big}*` : s.big} style={bigStyle(b.size)} mode={b.mode} stagger={0.35} dur={4} />)}
    </>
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
        <div style={{ position: "absolute", left: 0, width: W, top: 760, display: "flex", flexDirection: "column", alignItems: "center", textShadow: shadow }}>
          <Typed f={f} at={fr(T.twist2)} text="felt like" style={mono(58)} />
          <Kinetic f={f} at={fr(T.twist2) + 3} text="*30*" style={{ ...bigStyle(420), lineHeight: 0.9 }} mode="slam" stagger={1.2} dur={5} />
          <Kinetic f={f} at={fr(T.twist2) + 8} text="seconds," style={bigStyle(150)} mode="wipe" />
          <Kinetic f={f} at={fr(T.twist2) + 16} text="right?" style={bigStyle(110)} stagger={0.7} />
        </div>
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
      <div style={{ position: "absolute", right: 120, top: 300, display: "flex", flexDirection: "column", alignItems: "flex-end", textShadow: shadow }}>
        <Typed f={f} at={fr(T.live)} text="apps pause," style={mono(58, "white")} />
        <Kinetic f={f} at={fr(T.live) + 6} text={"life\n*doesn't.*"} style={{ ...bigStyle(200), textAlign: "right" }} mode="wipe" />
      </div>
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
