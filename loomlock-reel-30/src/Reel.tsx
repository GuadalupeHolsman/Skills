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
  spring,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { C, DISPLAY, FPS, MONO, SHOTS, Shot, T, b } from "./timeline";

// ---------------------------------------------------------------- fonts (local files)
const fontHandle = delayRender("fonts");
const faces = [
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-900-normal.woff2")})`, { weight: "900" }),
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-800-normal.woff2")})`, { weight: "800" }),
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-700-normal.woff2")})`, { weight: "700" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-700-normal.woff2")})`, { weight: "700" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-400-normal.woff2")})`, { weight: "400" }),
];
Promise.all(faces.map((f) => f.load().then((l) => document.fonts.add(l)))).then(() => continueRender(fontHandle));

// ---------------------------------------------------------------- helpers
const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const inOut = Easing.bezier(0.7, 0, 0.3, 1);
const out = Easing.bezier(0.16, 1, 0.3, 1);
const sp = (f: number, start: number, cfg = { damping: 14, mass: 0.6, stiffness: 180 }) =>
  spring({ frame: f - start, fps: FPS, config: cfg });
const logZoom = (p: number, a: number, z: number) => a * Math.pow(z / a, p);

// Highlight digits in yellow
const Accent: React.FC<{ text: string; color?: string }> = ({ text, color = C.yellow }) => (
  <>
    {text.split(/(\d+k?)/).map((part, i) =>
      /\d/.test(part) ? (
        <span key={i} style={{ color }}>
          {part}
        </span>
      ) : (
        <span key={i}>{part}</span>
      ),
    )}
  </>
);

// A line that rises out of its own mask
const RiseLine: React.FC<{ f: number; at: number; size: number; children: React.ReactNode; weight?: number; style?: React.CSSProperties }> = ({
  f,
  at,
  size,
  children,
  weight = 900,
  style,
}) => {
  const p = sp(f, at, { damping: 16, mass: 0.5, stiffness: 220 });
  return (
    <div style={{ overflow: "hidden", lineHeight: 1.02, paddingBottom: size * 0.06, ...style }}>
      <div
        style={{
          transform: `translateY(${(1 - p) * 135}%) skewY(${(1 - p) * 6}deg)`,
          fontFamily: DISPLAY,
          fontWeight: weight,
          fontSize: size,
          letterSpacing: -size * 0.035,
          color: "white",
          whiteSpace: "nowrap",
        }}
      >
        {children}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- clock
const fmt = (min: number) => {
  const s = Math.max(0, Math.min(30 * 60, Math.round(min * 60)));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
};

const Clock: React.FC = () => {
  const f = useCurrentFrame();
  let value = 0;
  let scale = 1;
  let visible = true;
  let blink = 1;
  if (f < b(T.twist)) {
    const p = f / b(T.twist);
    value = 30 * Math.pow(p, 1.7);
  } else if (f < b(T.exactly)) {
    const p = interpolate(f, [b(T.twist), b(T.twist + 1.5)], [0, 1], { ...clamp, easing: inOut });
    value = 30 * p;
    scale = 1 + 0.25 * interpolate(f, [b(T.twist), b(T.twist + 0.5)], [0, 1], clamp);
    if (f > b(T.twist + 1.5)) blink = Math.floor((f - b(T.twist + 1.5)) / 8) % 2 === 0 ? 1 : 0.25;
  } else if (f >= b(T.loop)) {
    value = 0;
    scale = sp(f, b(T.loop));
  } else visible = false;
  if (!visible) return null;
  // little jolt every beat during the montage
  const beatKick = f < b(T.twist) ? 1 + 0.06 * Math.exp(-((f % 15) / 3)) : 1;
  const onYellow = f >= b(T.end);
  return (
    <div
      style={{
        position: "absolute",
        top: 190,
        left: 0,
        width: W,
        display: "flex",
        justifyContent: "center",
        transform: `scale(${scale * beatKick})`,
        opacity: blink,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          padding: "14px 34px 14px 28px",
          borderRadius: 999,
          background: onYellow ? C.ink : "rgba(11,11,16,0.82)",
          boxShadow: "0 10px 40px rgba(0,0,0,0.35)",
        }}
      >
        <div style={{ width: 22, height: 22, borderRadius: 11, background: C.yellow }} />
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 64, color: "white", letterSpacing: 2 }}>{fmt(value)}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- shots + transitions
type Kind = "whipUp" | "iris" | "whipLeft" | "cut" | "zoom" | "slats" | "spin" | "bars";
const ENTER: Record<number, Kind> = { 6: "whipUp", 8: "iris", 10: "whipLeft", 12: "cut", 14: "zoom", 16: "slats", 18: "spin", 20: "bars" };
const PRE: Record<Kind, number> = { whipUp: 4, iris: 2, whipLeft: 4, cut: 0, zoom: 0, slats: 3, spin: 0, bars: 2 };

const Video: React.FC<{ clip: string; startFrom: number; style?: React.CSSProperties }> = ({ clip, startFrom, style }) => (
  <OffthreadVideo
    src={staticFile(`clips/${clip}.mp4`)}
    startFrom={Math.max(0, startFrom)}
    muted
    style={{ position: "absolute", width: W, height: H, objectFit: "cover", ...style }}
  />
);

const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.55 }) => (
  <AbsoluteFill
    style={{
      background: `linear-gradient(180deg, rgba(0,0,0,${strength * 0.6}) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 48%, rgba(0,0,0,${strength}) 82%, rgba(0,0,0,${strength * 0.7}) 100%)`,
    }}
  />
);

const ShotView: React.FC<{ shot: Shot; idx: number; seqStart: number }> = ({ shot, idx, seqStart }) => {
  const lf = useCurrentFrame();
  const f = lf + seqStart; // global frame
  const cut = b(shot.from);
  const enter: Kind = ENTER[shot.from] ?? "cut";
  const exitKind: Kind | undefined = ENTER[shot.to];
  const pre = PRE[enter];
  const startFrom = Math.round(shot.trim * FPS) - pre;

  let tf = "";
  let clipPath: string | undefined;
  let filter = "";
  let overlay: React.ReactNode = null;

  // enter
  if (enter === "whipUp" || enter === "whipLeft") {
    const p = interpolate(f, [cut - 4, cut + 4], [0, 1], { ...clamp, easing: inOut });
    tf += enter === "whipUp" ? `translateY(${(1 - p) * H}px)` : `translateX(${(1 - p) * W}px)`;
    const blur = Math.sin(Math.PI * p) * 10;
    if (blur > 0.3) filter += `blur(${blur}px) `;
  } else if (enter === "iris") {
    const r = interpolate(f, [cut - 2, cut + 7], [0, 1250], { ...clamp, easing: out });
    clipPath = `circle(${r}px at 540px 900px)`;
    if (r < 1240)
      overlay = (
        <div
          style={{
            position: "absolute",
            left: 540 - r,
            top: 900 - r,
            width: r * 2,
            height: r * 2,
            borderRadius: "50%",
            border: `16px solid ${C.yellow}`,
            boxSizing: "border-box",
          }}
        />
      );
  } else if (enter === "zoom") {
    const p = interpolate(f, [cut, cut + 12], [0, 1], { ...clamp, easing: out });
    tf += `scale(${logZoom(p, 1.45, 1)})`;
  } else if (enter === "spin") {
    const p = sp(f, cut, { damping: 13, mass: 0.6, stiffness: 160 });
    tf += `rotate(${(1 - p) * -14}deg) scale(${1 + (1 - p) * 0.45})`;
  } else if (enter === "bars") {
    const p = interpolate(f, [cut - 2, cut + 6], [0, 1], { ...clamp, easing: out });
    const inset = (1 - p) * 50;
    clipPath = `inset(${inset}% 0 ${inset}% 0)`;
    if (p < 1) {
      const y1 = (inset / 100) * H;
      overlay = (
        <>
          <div style={{ position: "absolute", left: 0, top: y1 - 8, width: W, height: 16, background: C.yellow }} />
          <div style={{ position: "absolute", left: 0, top: H - y1 - 8, width: W, height: 16, background: C.yellow }} />
        </>
      );
    }
  }
  // exit (outgoing half of a whip)
  if (exitKind === "whipUp" || exitKind === "whipLeft") {
    const end = b(shot.to);
    const p = interpolate(f, [end - 4, end + 4], [0, 1], { ...clamp, easing: inOut });
    if (p > 0) {
      tf += exitKind === "whipUp" ? ` translateY(${-p * H}px)` : ` translateX(${-p * W}px)`;
      const blur = Math.sin(Math.PI * p) * 10;
      if (blur > 0.3) filter += `blur(${blur}px) `;
    }
  }
  // handheld drift: a slow push so nothing sits still
  const life = (f - cut) / FPS;
  const push = 1.04 + 0.03 * Math.max(0, life);

  const burst = shot.from >= T.burst;

  const videoLayer =
    enter === "slats" ? (
      <>
        {[0, 1, 2, 3].map((i) => {
          const p = interpolate(f, [cut - 3 + i * 1.5, cut + 4 + i * 1.5], [0, 1], { ...clamp, easing: out });
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                inset: 0,
                clipPath: `inset(0 ${W - (i + 1) * (W / 4)}px 0 ${i * (W / 4)}px)`,
                transform: `translateY(${(1 - p) * (i % 2 ? H : -H)}px)`,
              }}
            >
              <div style={{ position: "absolute", inset: 0, transform: `scale(${push})` }}>
                <Video clip={shot.clip} startFrom={startFrom} />
              </div>
            </div>
          );
        })}
      </>
    ) : (
      <div style={{ position: "absolute", inset: 0, transform: `scale(${push})` }}>
        <Video clip={shot.clip} startFrom={startFrom} />
      </div>
    );

  return (
    <AbsoluteFill style={{ zIndex: idx }}>
      <AbsoluteFill style={{ transform: tf || undefined, clipPath, filter: filter || undefined, overflow: "hidden" }}>
        {videoLayer}
        <Vignette strength={burst ? 0.35 : 0.6} />
        {shot.label && !burst && <Label lines={shot.label} f={f} at={cut + 2} style={idx} />}
        {shot.label && burst && <BurstWord word={shot.label[0]} f={f} at={cut} n={idx} />}
      </AbsoluteFill>
      {overlay}
    </AbsoluteFill>
  );
};

// Labels: four styles so the montage keeps changing
const Label: React.FC<{ lines: string[]; f: number; at: number; style: number }> = ({ lines, f, at, style }) => {
  const kind = ["rise", "rise", "block", "stamp", "block", "rise", "stamp", "spinword", "type"][style] ?? "rise";
  const base: React.CSSProperties = { position: "absolute", left: 80, bottom: 470, width: W - 200 };
  if (kind === "block") {
    // a yellow bar sweeps across and leaves the words behind
    return (
      <div style={base}>
        {lines.map((ln, i) => {
          const s = at + i * 3;
          const p1 = interpolate(f, [s, s + 5], [0, 1], { ...clamp, easing: inOut });
          const p2 = interpolate(f, [s + 5, s + 10], [0, 1], { ...clamp, easing: inOut });
          const size = i === lines.length - 1 ? 150 : 84;
          return (
            <div key={i} style={{ position: "relative", display: "table", marginBottom: 6 }}>
              <div
                style={{
                  fontFamily: DISPLAY,
                  fontWeight: 900,
                  fontSize: size,
                  letterSpacing: -size * 0.035,
                  lineHeight: 1.05,
                  color: "white",
                  opacity: p1 >= 1 ? 1 : 0,
                  whiteSpace: "nowrap",
                  padding: "0 10px",
                }}
              >
                <Accent text={ln} />
              </div>
              <div
                style={{
                  position: "absolute",
                  top: 0,
                  bottom: 0,
                  left: `${p2 * 100}%`,
                  right: `${(1 - p1) * 100}%`,
                  background: C.yellow,
                }}
              />
            </div>
          );
        })}
      </div>
    );
  }
  if (kind === "stamp") {
    return (
      <div style={base}>
        <RiseLine f={f} at={at} size={84}>
          {lines[0]}
        </RiseLine>
        {(() => {
          const p = sp(f, at + 3, { damping: 11, mass: 0.5, stiffness: 260 });
          const size = 230;
          return (
            <div
              style={{
                fontFamily: DISPLAY,
                fontWeight: 900,
                fontSize: size,
                letterSpacing: -size * 0.04,
                lineHeight: 0.95,
                color: "white",
                transformOrigin: "left bottom",
                transform: `scale(${f < at + 3 ? 0 : 2.2 - 1.2 * p})`,
                opacity: f < at + 3 ? 0 : 1,
                whiteSpace: "nowrap",
              }}
            >
              <Accent text={lines[1]} />
            </div>
          );
        })()}
      </div>
    );
  }
  if (kind === "spinword") {
    return (
      <div style={base}>
        {lines.map((ln, i) => {
          const p = sp(f, at + i * 3, { damping: 12, mass: 0.5, stiffness: 200 });
          const size = i === 1 ? 170 : 84;
          return (
            <div
              key={i}
              style={{
                fontFamily: DISPLAY,
                fontWeight: 900,
                fontSize: size,
                letterSpacing: -size * 0.035,
                lineHeight: 1.02,
                color: i === 1 ? C.yellow : "white",
                transformOrigin: "left center",
                transform: `rotate(${(1 - p) * (i ? 18 : -18)}deg) translateX(${(1 - p) * -200}px)`,
                opacity: Math.min(1, p * 3),
                whiteSpace: "nowrap",
              }}
            >
              {ln}
            </div>
          );
        })}
      </div>
    );
  }
  if (kind === "type") {
    const all = lines.join("\n");
    const n = Math.floor(interpolate(f, [at, at + 14], [0, all.length], clamp));
    const shown = all.slice(0, n).split("\n");
    const cursorOn = Math.floor(f / 4) % 2 === 0;
    return (
      <div style={base}>
        {shown.map((ln, i) => (
          <div
            key={i}
            style={{
              fontFamily: DISPLAY,
              fontWeight: 900,
              fontSize: i === 1 ? 150 : 84,
              letterSpacing: -4,
              lineHeight: 1.05,
              color: "white",
              whiteSpace: "nowrap",
            }}
          >
            {ln}
            {i === shown.length - 1 && (
              <span style={{ display: "inline-block", width: 14, height: "0.8em", marginLeft: 8, background: C.yellow, opacity: cursorOn ? 1 : 0 }} />
            )}
          </div>
        ))}
      </div>
    );
  }
  return (
    <div style={base}>
      {lines.map((ln, i) => (
        <RiseLine key={i} f={f} at={at + i * 2} size={i === lines.length - 1 ? 150 : 84}>
          <Accent text={ln} />
        </RiseLine>
      ))}
    </div>
  );
};

const BurstWord: React.FC<{ word: string; f: number; at: number; n: number }> = ({ word, f, at, n }) => {
  const p = interpolate(f, [at, at + 4], [0, 1], { ...clamp, easing: out });
  const size = 250;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 900,
          fontSize: size,
          letterSpacing: -size * 0.04,
          color: n % 2 ? C.yellow : "white",
          transform: `scale(${1.25 - 0.25 * p}) rotate(${(n % 2 ? -1 : 1) * 3}deg)`,
          textShadow: "0 10px 50px rgba(0,0,0,0.45)",
        }}
      >
        {word}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- hook + COOK mask (shot 0 overlays)
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  if (f >= b(T.hookEnd)) return null;
  const words: [string, number, number, boolean?][] = [
    ["What", -0.3, 120],
    ["can you", 0.25, 120],
    ["do in", 0.75, 120],
  ];
  const p30 = sp(f, b(1.5), { damping: 10, mass: 0.6, stiffness: 240 });
  const pMin = sp(f, b(2), { damping: 14, mass: 0.5, stiffness: 220 });
  return (
    <AbsoluteFill style={{ zIndex: 50 }}>
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.28)" }} />
      <div style={{ position: "absolute", left: 80, top: 520 }}>
        {words.map(([w, at, size], i) => (
          <RiseLine key={i} f={f} at={b(at)} size={size}>
            {w}
          </RiseLine>
        ))}
        <div style={{ display: "flex", alignItems: "flex-end", gap: 24, marginTop: -10 }}>
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 900,
              fontSize: 400,
              lineHeight: 0.85,
              letterSpacing: -20,
              color: C.yellow,
              transformOrigin: "left bottom",
              transform: `scale(${f < b(1.5) ? 0 : 1.9 - 0.9 * p30})`,
              textShadow: "0 16px 60px rgba(0,0,0,0.35)",
            }}
          >
            30
          </div>
          <div style={{ overflow: "hidden", paddingBottom: 30 }}>
            <div
              style={{
                fontFamily: DISPLAY,
                fontWeight: 900,
                fontSize: 120,
                color: "white",
                transform: `translateY(${(1 - pMin) * 120}%)`,
                letterSpacing: -4,
              }}
            >
              min?
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// pasta is visible from 0 to beat 6; between beats 3 and 5 it lives inside the word COOK
const CookShot: React.FC = () => {
  const f = useCurrentFrame();
  const shot = SHOTS[0];
  const startFrom = Math.round(shot.trim * FPS);
  const inCook = f >= b(T.cookIn) && f < b(T.cookOpen + 0.75);
  const open = interpolate(f, [b(T.cookOpen), b(T.cookOpen + 0.75)], [0, 1], { ...clamp, easing: inOut });
  const zoomText = interpolate(f, [b(T.cookIn), b(T.cookOpen)], [1, 1.08], clamp);
  // the rect grows from the text band to the full frame
  const rectY = interpolate(open, [0, 1], [960, 0]);
  const rectH = interpolate(open, [0, 1], [0, H]);
  const exitP = interpolate(f, [b(6) - 4, b(6) + 4], [0, 1], { ...clamp, easing: inOut });
  const exitBlur = Math.sin(Math.PI * exitP) * 10;
  const life = f / FPS;
  return (
    <AbsoluteFill
      style={{
        transform: exitP > 0 ? `translateY(${-exitP * H}px)` : undefined,
        filter: exitBlur > 0.3 ? `blur(${exitBlur}px)` : undefined,
        background: inCook ? C.yellow : undefined,
      }}
    >
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <defs>
          <clipPath id="cookClip" clipPathUnits="userSpaceOnUse">
            <text
              x={540}
              y={1080}
              textAnchor="middle"
              fontFamily="Montserrat"
              fontWeight={900}
              fontSize={265}
              letterSpacing={-10}
              transform={`translate(540 960) scale(${zoomText}) translate(-540 -960)`}
            >
              COOK
            </text>
            <rect x={0} y={rectY} width={W} height={rectH} />
          </clipPath>
        </defs>
      </svg>
      <AbsoluteFill style={{ clipPath: inCook ? "url(#cookClip)" : undefined }}>
        <div style={{ position: "absolute", inset: 0, transform: `scale(${1.04 + 0.02 * life})` }}>
          <Video clip={shot.clip} startFrom={startFrom} />
        </div>
        {!inCook && <Vignette strength={0.5} />}
      </AbsoluteFill>
      {inCook && f < b(T.cookOpen) && (
        <div
          style={{
            position: "absolute",
            top: 1180,
            width: W,
            textAlign: "center",
            fontFamily: MONO,
            fontWeight: 700,
            fontSize: 44,
            color: C.ink,
            letterSpacing: 2,
            opacity: f > b(T.cookIn) + 3 ? 1 : 0,
          }}
        >
          something real
        </div>
      )}
      {f >= b(T.cookOpen + 0.75) && (
        <div style={{ position: "absolute", left: 80, bottom: 470 }}>
          <RiseLine f={f} at={b(T.cookOpen + 0.75)} size={84}>
            cook something
          </RiseLine>
          <RiseLine f={f} at={b(T.cookOpen + 0.75) + 2} size={150}>
            real
          </RiseLine>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- twist: scroll
const Twist: React.FC = () => {
  const f = useCurrentFrame() + b(T.twist);
  const life = (f - b(T.twist)) / FPS;
  const startWait = b(T.wait);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1.05 + 0.04 * life})`, filter: "saturate(0.55) brightness(0.8)" }}>
        <Video clip="scroll" startFrom={Math.round(2 * FPS)} />
      </div>
      <Vignette strength={0.7} />
      <div style={{ position: "absolute", left: 80, bottom: 400 }}>
        {f < startWait ? (
          <>
            <RiseLine f={f} at={b(T.twist + 0.5)} size={90} weight={700}>
              or…
            </RiseLine>
            <RiseLine f={f} at={b(T.twist + 1)} size={150}>
              one scroll.
            </RiseLine>
          </>
        ) : (
          <>
            <RiseLine f={f} at={startWait} size={90} weight={700}>
              wait.
            </RiseLine>
            <RiseLine f={f} at={startWait + 6} size={120} weight={900}>
              where did
            </RiseLine>
            <RiseLine f={f} at={startWait + 9} size={120} weight={900}>
              <span>
                my <span style={{ color: C.yellow }}>30</span> go?
              </span>
            </RiseLine>
          </>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Exactly.
const Exactly: React.FC = () => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: out });
  return (
    <AbsoluteFill style={{ background: C.screen, justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 900,
          fontSize: 200,
          letterSpacing: -9,
          color: "white",
          transform: `scale(${1.06 - 0.06 * p})`,
        }}
      >
        Exactly<span style={{ color: C.yellow }}>.</span>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- product: scan a key
const Product: React.FC = () => {
  const lf = useCurrentFrame();
  const f = lf + b(T.product);
  const contact = b(T.contact);
  const phoneIn = sp(f, b(T.product), { damping: 15, mass: 0.7, stiffness: 140 });
  const keyP = interpolate(f, [b(T.product + 0.5), contact], [0, 1], { ...clamp, easing: Easing.bezier(0.3, 0, 0.1, 1) });
  const settle = sp(f, contact, { damping: 9, mass: 0.4, stiffness: 300 });
  const pW = 500;
  const pH = Math.round((pW * 1407) / 640);
  const px = (W - pW) / 2;
  const py = 560;
  const dim = interpolate(f, [contact + 4, contact + 14], [0, 1], { ...clamp, easing: out });
  const pushIn = logZoom(interpolate(f, [b(T.product), b(T.end)], [0, 1], clamp), 1, 1.06);
  // key path: from off-screen right to the phone's top edge
  const kx = interpolate(keyP, [0, 1], [1250, 610]);
  const ky = interpolate(keyP, [0, 1], [330, 470]);
  const krot = interpolate(keyP, [0, 1], [28, -8]) + (f > contact ? (1 - settle) * -6 : 0);
  return (
    <AbsoluteFill style={{ background: C.blue, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${pushIn})` }}>
        {/* ripples from the contact point */}
        {[0, 6, 12].map((d, i) => {
          const rp = interpolate(f, [contact + d, contact + d + 26], [0, 1], clamp);
          if (rp <= 0 || rp >= 1) return null;
          const r = 60 + rp * 900;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: 700 - r,
                top: 580 - r,
                width: r * 2,
                height: r * 2,
                borderRadius: "50%",
                border: `${12 * (1 - rp) + 2}px solid ${C.yellow}`,
                opacity: 1 - rp,
              }}
            />
          );
        })}
        {/* phone with the real app screen */}
        <div
          style={{
            position: "absolute",
            left: px - 18,
            top: py - 18 + (1 - phoneIn) * 900,
            width: pW + 36,
            height: pH + 36,
            borderRadius: 78,
            background: C.screen,
            boxShadow: "0 40px 120px rgba(10,12,60,0.55)",
          }}
        >
          <div style={{ position: "absolute", left: 18, top: 18, width: pW, height: pH, borderRadius: 62, overflow: "hidden", background: C.screen }}>
            <Img
              src={staticFile("brand/app6.webp")}
              style={{
                width: pW,
                height: pH,
                transform: `translateY(${-dim * 120}px) scale(${1 - dim * 0.08})`,
                opacity: 1 - dim,
              }}
            />
            {/* apps paused: the screen goes quiet */}
            <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: dim }}>
              <div style={{ display: "flex", gap: 34, transform: `scale(${0.6 + 0.4 * dim})` }}>
                <div style={{ width: 54, height: 190, borderRadius: 18, background: C.yellow }} />
                <div style={{ width: 54, height: 190, borderRadius: 18, background: C.yellow }} />
              </div>
            </AbsoluteFill>
          </div>
        </div>
        {/* the experience key */}
        <Img
          src={staticFile("brand/locky-key.svg")}
          style={{
            position: "absolute",
            left: kx,
            top: ky,
            width: 380,
            borderRadius: 26,
            transform: `rotate(${krot}deg)`,
            boxShadow: "0 30px 80px rgba(0,0,0,0.45)",
          }}
        />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 80, top: 250 }}>
        <RiseLine f={f} at={b(T.product + 0.25)} size={120}>
          Scan a key.
        </RiseLine>
      </div>
      <div style={{ position: "absolute", left: 80, bottom: 330 }}>
        <RiseLine f={f} at={contact + 6} size={120}>
          <span>
            Apps <span style={{ color: C.yellow }}>pause.</span>
          </span>
        </RiseLine>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end card
const EndCard: React.FC = () => {
  const lf = useCurrentFrame();
  const f = lf + b(T.end);
  const slam = sp(f, b(T.end), { damping: 12, mass: 0.7, stiffness: 200 });
  const toLogo = interpolate(f, [b(T.logo), b(T.logo + 1)], [0, 1], { ...clamp, easing: inOut });
  const logoP = sp(f, b(T.logo + 0.5), { damping: 15, mass: 0.6, stiffness: 170 });
  const tagP = sp(f, b(T.logo + 1.25), { damping: 16, mass: 0.5, stiffness: 200 });
  return (
    <AbsoluteFill style={{ background: C.yellow, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          left: 80,
          top: interpolate(toLogo, [0, 1], [560, 420]),
          transformOrigin: "left top",
          transform: `scale(${interpolate(toLogo, [0, 1], [1, 0.62])})`,
        }}
      >
        <RiseLine f={f} at={b(T.end)} size={150} style={{}}>
          <span style={{ color: C.ink }}>Do your</span>
        </RiseLine>
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 900,
            fontSize: 640,
            lineHeight: 0.8,
            letterSpacing: -40,
            color: C.ink,
            marginLeft: -20,
            transformOrigin: "left top",
            transform: `scale(${f < b(T.end) + 2 ? 0 : 1.7 - 0.7 * slam})`,
          }}
        >
          30.
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 80,
          top: 1120,
          opacity: logoP > 0.01 ? 1 : 0,
          transform: `translateY(${(1 - logoP) * 60}px)`,
        }}
      >
        <div style={{ width: 640, height: 235, overflow: "hidden", position: "relative" }}>
          <Img src={staticFile("brand/logo.svg")} style={{ position: "absolute", width: 733, left: -46, top: -167 }} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 88, top: 1395, overflow: "hidden" }}>
        <div
          style={{
            fontFamily: MONO,
            fontWeight: 700,
            fontSize: 44,
            color: C.ink,
            letterSpacing: 1,
            transform: `translateY(${(1 - tagP) * 110}%)`,
          }}
        >
          Live now, post later.
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- grain on top of everything
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ zIndex: 200, pointerEvents: "none", opacity: 0.07, mixBlendMode: "overlay" }}>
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
export const Reel: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <Audio src={staticFile("mix.wav")} />
      <Sequence from={0} durationInFrames={b(6) + 4}>
        <CookShot />
      </Sequence>
      {SHOTS.slice(1).map((shot, i) => {
        const enter: Kind = ENTER[shot.from] ?? "cut";
        const next = ENTER[shot.to];
        const pre = PRE[enter];
        const post = next ? PRE[next] : 0;
        const start = b(shot.from) - pre;
        const dur = b(shot.to) + post - start;
        return (
          <Sequence key={shot.clip} from={start} durationInFrames={dur}>
            <ShotView shot={shot} idx={i + 1} seqStart={start} />
          </Sequence>
        );
      })}
      <Sequence from={0} durationInFrames={b(T.hookEnd)}>
        <Hook />
      </Sequence>
      <Sequence from={b(T.twist)} durationInFrames={b(T.exactly) - b(T.twist)}>
        <Twist />
      </Sequence>
      <Sequence from={b(T.exactly)} durationInFrames={b(T.product) - b(T.exactly)}>
        <Exactly />
      </Sequence>
      <Sequence from={b(T.product)} durationInFrames={b(T.end) - b(T.product)}>
        <Product />
      </Sequence>
      <Sequence from={b(T.end)}>
        <EndCard />
      </Sequence>
      <AbsoluteFill style={{ zIndex: 120 }}>
        <Clock />
      </AbsoluteFill>
      <Grain />
    </AbsoluteFill>
  );
};
