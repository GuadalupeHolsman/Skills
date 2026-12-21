import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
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
/** A line that rises out of its own mask at frame `at` (absolute). at = null: already there. */
const Line: React.FC<{ f: number; at: number | null; children: React.ReactNode; style?: React.CSSProperties }> = ({ f, at, children, style }) => {
  if (at !== null && f < at) return null;
  const p = at === null ? 1 : interpolate(f, [at, at + RISE], [0, 1], { ...clamp, easing: out });
  return (
    <div style={{ overflow: "hidden", paddingBottom: "0.08em", marginBottom: "-0.08em" }}>
      <div style={{ transform: `translateY(${(1 - p) * 110}%)`, ...style }}>{children}</div>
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
  lineHeight: 0.95,
  color,
  maxWidth: 920,
});
const shadow = "0 4px 30px rgba(0,0,0,0.45)";

/** Bottom-left label block: the one place words live over footage. */
const Label: React.FC<{
  f: number;
  small: string;
  big: React.ReactNode;
  smallAt: number | null;
  bigAt: number | null;
  size?: number;
}> = ({ f, small, big, smallAt, bigAt, size }) => (
  <div style={{ position: "absolute", left: 80, bottom: 500, textShadow: shadow }}>
    <Line f={f} at={smallAt} style={smallStyle()}>
      {small}
    </Line>
    <Line f={f} at={bigAt} style={bigStyle(size)}>
      {big}
    </Line>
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
        <div style={bigStyle(125)}>What can</div>
        <div style={bigStyle(125)}>you do in</div>
        <div style={bigStyle(125, C.yellow)}>30 minutes?</div>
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
      bigAt={burst ? null : s.f0}
      size={burst ? 170 : 132}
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
        <Label f={f} small="or" big={<>30 min<br />of this.</>} smallAt={fr(T.twist)} bigAt={fr(T.twist)} />
      ) : (
        <Label
          f={f}
          small="felt like"
          big={
            <>
              <span style={{ color: C.yellow }}>30 seconds</span>, right?
            </>
          }
          smallAt={fr(T.twist2)}
          bigAt={fr(T.twist2)}
        />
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
      <div style={{ position: "absolute", left: 80, top: 860, transformOrigin: "left center", transform: `scale(${punch})` }}>
        <div style={bigStyle(210)}>
          Exactly<span style={{ color: C.yellow }}>.</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- product: the real app screen, then real life
const Product: React.FC = () => {
  const f = useCurrentFrame() + fr(T.product);
  const contact = fr(T.contact);
  const keyP = interpolate(f, [fr(T.product + 1), contact], [0, 1], { ...clamp, easing: Easing.bezier(0.45, 0, 0.15, 1) });
  const pW = 600;
  const pH = Math.round((pW * 1407) / 640);
  const top = 420;
  const kx = interpolate(keyP, [0, 1], [1200, 560]);
  const ky = interpolate(keyP, [0, 1], [300, 410]);
  const krot = interpolate(keyP, [0, 1], [24, -8]);
  return (
    <AbsoluteFill style={{ background: C.blue, overflow: "hidden" }}>
      {[0, 1].map((i) => {
        const s = contact + i * 7;
        const rp = interpolate(f, [s, s + 16], [0, 1], clamp);
        if (rp <= 0 || rp >= 1) return null;
        const r = 80 + rp * 800;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 760 - r,
              top: 520 - r,
              width: r * 2,
              height: r * 2,
              borderRadius: "50%",
              border: `${10 * (1 - rp) + 2}px solid ${C.yellow}`,
              opacity: 1 - rp,
            }}
          />
        );
      })}
      <div style={{ position: "absolute", left: (W - pW) / 2 - 18, top, width: pW + 36, height: pH + 36, borderRadius: 86, background: C.screen }}>
        <div style={{ position: "absolute", left: 18, top: 18, width: pW, height: pH, borderRadius: 70, overflow: "hidden" }}>
          <Img src={staticFile("brand/app6.webp")} style={{ width: pW, height: pH }} />
        </div>
      </div>
      <Img
        src={staticFile("brand/locky-key.svg")}
        style={{ position: "absolute", left: kx, top: ky, width: 400, borderRadius: 28, transform: `rotate(${krot}deg)`, boxShadow: "0 30px 80px rgba(0,0,0,0.45)" }}
      />
      <div style={{ position: "absolute", left: 80, top: 200 }}>
        <Line f={f} at={fr(T.product)} style={bigStyle(120)}>
          Scan a key.
        </Line>
      </div>
    </AbsoluteFill>
  );
};

const Live: React.FC = () => {
  const f = useCurrentFrame() + fr(T.live);
  return (
    <AbsoluteFill>
      <Clip name="hug1" startFrom={20} />
      <Shade k={0.6} />
      <Label f={f} small="apps pause," big="life doesn't." smallAt={fr(T.live)} bigAt={fr(T.live)} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end card
const EndCard: React.FC = () => {
  const f = useCurrentFrame() + fr(T.end);
  return (
    <AbsoluteFill style={{ background: C.yellow }}>
      <div style={{ position: "absolute", left: 80, top: 360 }}>
        <Line f={f} at={fr(T.end)} style={bigStyle(150, C.ink)}>
          Do your
        </Line>
        <Line f={f} at={fr(T.end)} style={{ ...bigStyle(560, C.ink), letterSpacing: -36, marginLeft: -16, lineHeight: 0.82 }}>
          30.
        </Line>
      </div>
      <div style={{ position: "absolute", left: 80, top: 1080 }}>
        <Line f={f} at={fr(T.logo)}>
          <div style={{ width: 560, height: 206, overflow: "hidden", position: "relative" }}>
            <Img src={staticFile("brand/logo.svg")} style={{ position: "absolute", width: 641, left: -40, top: -146 }} />
          </div>
        </Line>
        <div style={{ height: 22 }} />
        <Line f={f} at={fr(T.logo) + 3} style={{ ...smallStyle(C.ink), fontSize: 44 }}>
          Live now, post later.
        </Line>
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
    <Sequence from={fr(T.exactly)} durationInFrames={fr(T.product) - fr(T.exactly)}>
      <Exactly />
    </Sequence>
    <Sequence from={fr(T.product)} durationInFrames={fr(T.live) - fr(T.product)}>
      <Product />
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
