import React from "react";
import { AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";

// Shared look of the reading series: brand palette, the two faces, per-letter kinetic type, the key scan,
// the open book that turns its pages, grain and the yellow end card.

export const W = 1080;
export const H = 1920;
export const FPS = 30;
export const C = { blue: "#2F3AD0", yellow: "#FCCE21", screen: "#0B0B10", ink: "#16161C", paper: "#F3ECDD", paperDark: "#E2D8C3", line: "#B9AE98" };
export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";

const fontHandle = delayRender("fonts");
const faces = [
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-900-normal.woff2")})`, { weight: "900" }),
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-700-normal.woff2")})`, { weight: "700" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-700-normal.woff2")})`, { weight: "700" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-400-normal.woff2")})`, { weight: "400" }),
];
Promise.all(faces.map((f) => f.load().then((l) => document.fonts.add(l)))).then(() => continueRender(fontHandle));

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
export const backOut = Easing.bezier(0.34, 1.56, 0.64, 1);
export const lerp = (f: number, a: number, b: number, from: number, to: number, ease = out) =>
  interpolate(f, [a, b], [from, to], { ...clamp, easing: ease });
export const kick = (f: number, at: number, k = 0.08) => (f >= at ? k * Math.exp(-(f - at) / 3) : 0);
export const fadeOut = (f: number, a: number, b: number) => 1 - interpolate(f, [a, b], [0, 1], clamp);
export const fadeIn = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);
export const win = (f: number, a: number, b: number) => f >= a && f < b;
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- type
type Mode = "rise" | "slam" | "pop" | "drop" | "wipe";
const MASK: React.CSSProperties = { overflow: "hidden", padding: "0.25em 0.3em 0.32em", margin: "-0.25em -0.3em -0.32em" };
const parse = (text: string) => text.split("\n").map((line) => line.split("*").map((t, i) => ({ t, accent: i % 2 === 1 })));

/** "plain *accent* text\nsecond line", per letter. at = null: already in place. */
export const Kinetic: React.FC<{
  f: number; at: number | null; text: string; style: React.CSSProperties; mode?: Mode; stagger?: number; dur?: number; accent?: string;
}> = ({ f, at, text, style, mode = "rise", stagger = 1.1, dur = 8, accent = C.yellow }) => {
  if (at !== null && f < at) return null;
  let k = 0;
  return (
    <div style={style}>
      {parse(text).map((segs, li) => (
        <div key={li} style={{
          ...(mode === "rise" || mode === "drop" ? MASK : {}), whiteSpace: "nowrap",
          ...(mode === "wipe" ? (() => {
            const w = at === null ? 1 : out(interpolate(f - at - li * 4, [0, 9], [0, 1], clamp));
            return { clipPath: `inset(-0.3em ${(1 - w) * 100}% -0.35em -0.3em)`, transform: `translateX(${(1 - w) * -40}px)` };
          })() : {}),
        }}>
          {segs.map((seg, si) => seg.t.split("").map((ch, ci) => {
            const idx = k++;
            const t = at === null ? 99 : f - at - idx * stagger;
            const p = interpolate(t, [0, dur], [0, 1], clamp);
            const e = backOut(p);
            let tr = "";
            const vis = mode === "wipe" || t >= 0;
            if (mode === "rise") tr = `translateY(${(1 - e) * 115}%) rotate(${(1 - p) * 12}deg)`;
            if (mode === "slam") tr = `translateY(${(1 - e) * -18}%) scale(${1 + (1 - e) * 0.45})`;
            if (mode === "drop") tr = `translateY(${(1 - e) * -115}%) rotate(${(1 - p) * -10}deg)`;
            if (mode === "pop") tr = `scale(${1 + (1 - e) * 0.6}) translateY(${(1 - e) * 20}%)`;
            return (
              <span key={`${si}-${ci}`} style={{ display: "inline-block", whiteSpace: "pre", color: seg.accent ? accent : undefined,
                transform: tr, transformOrigin: "50% 80%", visibility: vis ? "visible" : "hidden" }}>{ch}</span>
            );
          }))}
        </div>
      ))}
    </div>
  );
};

/** Space Mono line typing itself on, with a block cursor while it types. */
export const Typed: React.FC<{ f: number; at: number | null; text: string; style: React.CSSProperties; speed?: number }> = ({ f, at, text, style, speed = 1.5 }) => {
  if (at !== null && f < at) return null;
  const n = at === null ? text.length : Math.min(text.length, Math.floor((f - at) * speed) + 1);
  return (
    <div style={{ ...style, whiteSpace: "pre" }}>
      {text.slice(0, n)}
      {n < text.length && <span style={{ display: "inline-block", width: "0.55em", height: "0.9em", background: style.color, verticalAlign: "-0.1em", marginLeft: 4 }} />}
    </div>
  );
};

export const big = (size = 132, color = "white"): React.CSSProperties => ({
  fontFamily: DISPLAY, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 1.0, color,
});
export const mono = (size = 52, color = C.yellow, weight = 700): React.CSSProperties => ({
  fontFamily: MONO, fontWeight: weight, fontSize: size, letterSpacing: 1, color, lineHeight: 1.3,
});
export const SHADOW = "0 4px 30px rgba(0,0,0,0.45)";

export const Center: React.FC<{ children: React.ReactNode; top: number; o?: number; style?: React.CSSProperties }> = ({ children, top, o = 1, style }) => (
  <div style={{ position: "absolute", left: 0, width: W, top, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", opacity: o, ...style }}>{children}</div>
);

// ---------------------------------------------------------------- the key scan (the real loomlock key art)
/** A phone (glass only, no UI) comes down onto the key; rings go out from the key on contact. at = contact frame. */
export const KeyScan: React.FC<{ f: number; at: number; x?: number; y?: number; s?: number; o?: number; phone?: boolean }> = ({ f, at, x = W / 2, y = 1100, s = 1, o = 1, phone = true }) => {
  const kw = 520 * s, kh = kw * (155.89 / 246.154);
  const keyIn = lerp(f, at - 22, at - 8, 0, 1, backOut);
  const down = phone ? lerp(f, at - 16, at, 0, 1, inOut) - lerp(f, at + 10, at + 26, 0, 0.35, inOut) : 0;
  const pw = 250 * s, ph = 500 * s;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
      <div style={{ position: "absolute", left: x - kw / 2, top: y - kh / 2, width: kw, height: kh, transform: `scale(${0.6 + 0.4 * keyIn}) rotate(${(1 - keyIn) * -8}deg)`, opacity: keyIn,
        borderRadius: 26 * s, overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.5)" }}>
        <Img src={staticFile("locky-key.svg")} style={{ width: "100%", height: "100%" }} />
      </div>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        {[0, 7, 14].map((d, i) => {
          const p = interpolate(f - at - d, [0, 26], [0, 1], clamp);
          if (p <= 0 || p >= 1) return null;
          return <circle key={i} cx={x} cy={y} r={kw * (0.35 + 0.75 * out(p))} fill="none" stroke={C.yellow} strokeWidth={8 * s * (1 - p)} opacity={1 - p} />;
        })}
      </svg>
      {phone && (
        <div style={{ position: "absolute", left: x - pw / 2 + kw * 0.18 + (1 - down) * 260 * s, top: y - kh * 0.12 - ph - (1 - down) * 420 * s, width: pw, height: ph,
          transform: `rotate(${(1 - down) * 18}deg)`, opacity: lerp(f, at - 18, at - 12, 0, 1),
          borderRadius: 44 * s, background: "#1d1d24", border: `${6 * s}px solid #34343f`, boxShadow: "0 40px 90px rgba(0,0,0,0.55)" }}>
          <div style={{ position: "absolute", inset: 10 * s, borderRadius: 34 * s, background: "linear-gradient(155deg, #2a2a33 0%, #101015 55%, #18181f 100%)" }} />
          <div style={{ position: "absolute", left: "50%", top: 18 * s, width: 70 * s, height: 18 * s, marginLeft: -35 * s, borderRadius: 9 * s, background: "#050507" }} />
        </div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------- the open book, top-down
const Lines: React.FC<{ seed: number; n?: number; w: number; top?: number; first?: boolean }> = ({ seed, n = 15, w, top = 70, first = false }) => (
  <div style={{ position: "absolute", left: 56, right: 56, top }}>
    {Array.from({ length: n }, (_, i) => {
      const para = rnd(seed * 31 + i) < 0.12 && i > 1;
      const last = i === n - 1 || rnd(seed * 17 + i + 1) < 0.1;
      const len = last ? 0.35 + 0.4 * rnd(seed + i * 7) : 0.92 + 0.08 * rnd(seed + i);
      return <div key={i} style={{ height: 11, borderRadius: 6, background: C.line, opacity: 0.85, width: (w - 112) * len - (para || (first && i === 0) ? 40 : 0),
        marginLeft: para || (first && i === 0) ? 40 : 0, marginBottom: 19 }} />;
    })}
  </div>
);

const Page: React.FC<{ side: "L" | "R"; num: number; w: number; h: number; children?: React.ReactNode; seed?: number }> = ({ side, num, w, h, children, seed }) => (
  <div style={{ position: "absolute", width: w, height: h, background: C.paper, overflow: "hidden" }}>
    <div style={{ position: "absolute", inset: 0, background: side === "L"
      ? "linear-gradient(90deg, rgba(0,0,0,0) 78%, rgba(60,40,10,0.22) 100%)"
      : "linear-gradient(270deg, rgba(0,0,0,0) 78%, rgba(60,40,10,0.22) 100%)" }} />
    {children ?? <Lines seed={seed ?? num} w={w} />}
    <div style={{ position: "absolute", bottom: 26, width: "100%", textAlign: side === "L" ? "left" : "right", padding: "0 56px", boxSizing: "border-box", ...mono(22, "#8f846e", 400) }}>{num}</div>
  </div>
);

/** An open book seen from above. `page` = the left page number. flip in [0,1): the right page turning over. */
export const OpenBook: React.FC<{ x: number; y: number; w?: number; page: number; flip?: number; tilt?: number; ribbon?: boolean; left?: React.ReactNode; right?: React.ReactNode }> = ({
  x, y, w = 940, page, flip = 0, tilt = 0, ribbon = false, left, right,
}) => {
  const pw = w / 2, ph = pw * 1.42;
  const a = flip * 180;
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - ph / 2, width: w, height: ph, perspective: 2600, transform: `rotate(${tilt}deg)` }}>
      {/* cover edge + page block thickness */}
      <div style={{ position: "absolute", left: -18, right: -18, top: -14, bottom: -22, background: C.blue, borderRadius: 14, boxShadow: "0 40px 90px rgba(0,0,0,0.55)" }} />
      <div style={{ position: "absolute", left: -8, right: -8, top: -4, bottom: -10, background: C.paperDark, borderRadius: 6 }} />
      <div style={{ position: "absolute", left: 0, top: 0 }}><Page side="L" num={page} w={pw} h={ph}>{left}</Page></div>
      <div style={{ position: "absolute", left: pw, top: 0 }}><Page side="R" num={page + (flip > 0 ? 3 : 1)} w={pw} h={ph} /></div>
      {flip > 0 ? (
        <div style={{ position: "absolute", left: pw, top: 0, width: pw, height: ph, transformOrigin: "0% 50%", transform: `rotateY(${-a}deg)`, transformStyle: "preserve-3d" }}>
          <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden" }}>
            <Page side="R" num={page + 1} w={pw} h={ph}>{right}</Page>
            <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${0.25 * Math.sin(flip * Math.PI)})` }} />
          </div>
          <div style={{ position: "absolute", inset: 0, backfaceVisibility: "hidden", transform: "rotateY(180deg)" }}>
            <Page side="L" num={page + 2} w={pw} h={ph} />
            <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${0.18 * Math.sin(flip * Math.PI)})` }} />
          </div>
        </div>
      ) : (
        right && <div style={{ position: "absolute", left: pw, top: 0 }}><Page side="R" num={page + 1} w={pw} h={ph}>{right}</Page></div>
      )}
      {/* spine shadow */}
      <div style={{ position: "absolute", left: pw - 30, width: 60, top: 0, height: ph, background: "linear-gradient(90deg, rgba(0,0,0,0) 0%, rgba(40,25,5,0.28) 50%, rgba(0,0,0,0) 100%)" }} />
      {ribbon && <div style={{ position: "absolute", left: pw - 14, top: ph - 6, width: 28, height: 120, background: C.yellow, clipPath: "polygon(0 0,100% 0,100% 100%,50% 82%,0 100%)" }} />}
    </div>
  );
};

// ---------------------------------------------------------------- grain + end card
export const Grain: React.FC<{ o?: number }> = ({ o = 0.05 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ zIndex: 200, pointerEvents: "none", opacity: o, mixBlendMode: "overlay" }}>
      <svg width={W} height={H}>
        <filter id={`g${f}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} /></filter>
        <rect width={W} height={H} filter={`url(#g${f})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Yellow end card. at: card in; t30: "30." slams (on "thirty"); scan: "Scan a key."; live: the slogan types. */
export const EndCard: React.FC<{ f: number; at: number; t30: number; scan: number; live: number; wipe?: boolean }> = ({ f, at, t30, scan, live, wipe = true }) => {
  if (f < at) return null;
  const w = wipe ? lerp(f, at, at + 9, 0, 1, inOut) : 1;
  return (
    <AbsoluteFill style={{ background: C.yellow, clipPath: `inset(${(1 - w) * 100}% 0 0 0)`, zIndex: 100 }}>
      <div style={{ position: "absolute", left: 80, top: 220 }}>
        <Typed f={f} at={at + 4} text="#DoYour30  ·  read" style={mono(46, C.ink)} />
      </div>
      <div style={{ position: "absolute", left: 80, top: 330 }}>
        <Kinetic f={f} at={at + 3} text="Do your" style={big(150, C.ink)} />
        <Kinetic f={f} at={t30} text="30." mode="slam" stagger={1.5} dur={6} style={{ ...big(560, C.ink), letterSpacing: -36, marginLeft: -16, lineHeight: 0.86 }} />
      </div>
      <div style={{ position: "absolute", left: 80, top: 1080 }}>
        <Kinetic f={f} at={scan} text="Scan a key." style={big(132, C.ink)} />
        <div style={{ height: 18 }} />
        <Typed f={f} at={live} text="Live now, post later." style={mono(48, C.ink)} />
      </div>
    </AbsoluteFill>
  );
};
