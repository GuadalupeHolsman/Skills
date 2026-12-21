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
import { C, DISPLAY, MONO, SHOTS, T, fr, kickBeats } from "./timeline";

// ---------------------------------------------------------------- fonts (local files)
const fontHandle = delayRender("fonts");
const faces = [
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-900-normal.woff2")})`, { weight: "900" }),
  new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-700-normal.woff2")})`, { weight: "700" }),
  new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-700-normal.woff2")})`, { weight: "700" }),
];
Promise.all(faces.map((f) => f.load().then((l) => document.fonts.add(l)))).then(() => continueRender(fontHandle));

const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const snap = Easing.bezier(0.2, 0.9, 0.2, 1);

// ---------------------------------------------------------------- rhythm helpers
const KICK_FRAMES = kickBeats.map(fr);
/** 1 + a short push on every kick: the picture breathes with the drum. */
const bounce = (f: number, amount = 0.035) => {
  let last = -999;
  for (const k of KICK_FRAMES) if (k <= f) last = k;
  const d = f - last;
  return d < 0 || d > 8 ? 1 : 1 + amount * Math.exp(-d / 2.2);
};
/** A word that pops on its beat: there on the frame, 4 frames of settle, no fade. */
const popScale = (f: number, at: number, from = 1.22) =>
  f < at ? 0 : interpolate(f, [at, at + 4], [from, 1], { ...clamp, easing: snap });

const Word: React.FC<{
  f: number;
  at: number;
  size: number;
  color?: string;
  weight?: number;
  children: React.ReactNode;
  origin?: string;
  style?: React.CSSProperties;
}> = ({ f, at, size, color = "white", weight = 900, children, origin = "left bottom", style }) => {
  const s = popScale(f, fr(at));
  if (s === 0) return null;
  return (
    <div
      style={{
        fontFamily: DISPLAY,
        fontWeight: weight,
        fontSize: size,
        lineHeight: 0.98,
        letterSpacing: -size * 0.035,
        color,
        whiteSpace: "nowrap",
        transformOrigin: origin,
        transform: `scale(${s})`,
        textShadow: "0 6px 40px rgba(0,0,0,0.35)",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

const Accent: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(\d+k?)/).map((p, i) => (/\d/.test(p) ? <span key={i} style={{ color: C.yellow }}>{p}</span> : <span key={i}>{p}</span>))}
  </>
);

const Video: React.FC<{ clip: string; startFrom: number; rate?: number; style?: React.CSSProperties }> = ({ clip, startFrom, rate = 1, style }) => (
  <OffthreadVideo
    src={staticFile(`clips/${clip}.mp4`)}
    startFrom={Math.max(0, startFrom)}
    playbackRate={rate}
    muted
    style={{ position: "absolute", width: W, height: H, objectFit: "cover", ...style }}
  />
);

const Shade: React.FC<{ k?: number }> = ({ k = 0.55 }) => (
  <AbsoluteFill
    style={{
      background: `linear-gradient(180deg, rgba(0,0,0,${k * 0.55}) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 45%, rgba(0,0,0,${k}) 78%, rgba(0,0,0,${k * 0.8}) 100%)`,
    }}
  />
);

// ---------------------------------------------------------------- montage shots: hard cuts on the grid
const ShotView: React.FC<{ i: number }> = ({ i }) => {
  const lf = useCurrentFrame();
  const shot = SHOTS[i];
  const f = lf + shot.f0;
  const len = shot.to - shot.from;
  const burst = len <= 0.5;
  const label = shot.label;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${1.03 * bounce(f, burst ? 0.05 : 0.035)})` }}>
        <Video clip={shot.clip} startFrom={shot.startFrom} rate={shot.rate} />
      </AbsoluteFill>
      <Shade k={burst ? 0.3 : 0.6} />
      {label && burst && (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <Word f={f} at={shot.from} size={250} origin="center center" color={i % 2 ? C.yellow : "white"}>
            {label[0]}
          </Word>
        </AbsoluteFill>
      )}
      {label && !burst && (
        <div style={{ position: "absolute", left: 80, bottom: 470 }}>
          {label.length === 2 ? (
            <>
              <Word f={f} at={shot.from} size={90}>
                {label[0]}
              </Word>
              <Word f={f} at={shot.from + 1} size={165}>
                <Accent text={label[1]} />
              </Word>
            </>
          ) : (
            <Word f={f} at={shot.from} size={120}>
              <Accent text={label[0]} />
            </Word>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};

// pasta: beats 0-6. Hook words on beats 0-3, inside the word COOK on beat 4, opens on beat 5.
const Opening: React.FC = () => {
  const f = useCurrentFrame();
  const shot = SHOTS[0];
  const inCook = f >= fr(T.cook) && f < fr(T.cookOpen) + 4;
  const open = interpolate(f, [fr(T.cookOpen), fr(T.cookOpen) + 4], [0, 1], { ...clamp, easing: snap });
  const rectY = interpolate(open, [0, 1], [960, 0]);
  const rectH = interpolate(open, [0, 1], [0, H]);
  const cookScale = bounce(f, 0.05);
  return (
    <AbsoluteFill style={{ background: inCook ? C.yellow : "black", overflow: "hidden" }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <defs>
          <clipPath id="cookClip" clipPathUnits="userSpaceOnUse">
            <text
              x={540}
              y={1050}
              textAnchor="middle"
              fontFamily="Montserrat"
              fontWeight={900}
              fontSize={265}
              letterSpacing={-10}
              transform={`translate(540 960) scale(${cookScale}) translate(-540 -960)`}
            >
              COOK
            </text>
            <rect x={0} y={rectY} width={W} height={rectH} />
          </clipPath>
        </defs>
      </svg>
      <AbsoluteFill style={{ clipPath: inCook ? "url(#cookClip)" : undefined }}>
        <AbsoluteFill style={{ transform: `scale(${1.03 * bounce(f)})` }}>
          <Video clip={shot.clip} startFrom={shot.startFrom} rate={shot.rate} />
        </AbsoluteFill>
        {!inCook && <Shade k={f < fr(T.cook) ? 0.75 : 0.6} />}
      </AbsoluteFill>
      {f < fr(T.cook) && (
        <div style={{ position: "absolute", left: 80, top: 470 }}>
          <Word f={f} at={0} size={150}>
            What can
          </Word>
          <Word f={f} at={1} size={150}>
            you do
          </Word>
          <Word f={f} at={2} size={150}>
            in
          </Word>
          <div style={{ display: "flex", alignItems: "flex-end", gap: 20 }}>
            <Word f={f} at={3} size={420} color={C.yellow} style={{ lineHeight: 0.84 }}>
              30
            </Word>
            <Word f={f} at={3} size={150} style={{ paddingBottom: 40 }}>
              min?
            </Word>
          </div>
        </div>
      )}
      {f >= fr(T.cookOpen) && (
        <div style={{ position: "absolute", left: 80, bottom: 470 }}>
          <Word f={f} at={T.cookOpen} size={90}>
            cook something
          </Word>
          <Word f={f} at={T.cookOpen + 0.5} size={165}>
            real
          </Word>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- clock: one tick per beat
const fmt = (min: number) => {
  const s = Math.max(0, Math.min(1800, Math.round(min * 60)));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
};
const PER_FRAMES = fr(1);
const beatAt = (f: number) => {
  // current beat index (to quarter beats inside the burst)
  const v = f / (PER_FRAMES === 0 ? 1 : 30 * 0.4764);
  if (v >= T.burst && v < T.clockHero) return Math.floor(v * 4) / 4;
  return Math.floor(v);
};

const Clock: React.FC = () => {
  const f = useCurrentFrame();
  const v = beatAt(f);
  let value = 0;
  let top = 190;
  let scale = 1;
  let opacity = 1;
  if (f < fr(T.clockHero)) {
    value = 30 * Math.pow(Math.min(v, T.clockHero) / T.clockHero, 1.4);
    // tick bump on every step
    const stepFrame = fr(v);
    scale = 1 + 0.1 * Math.exp(-(f - stepFrame) / 2.5);
  } else if (f < fr(T.twist)) {
    // the hero moment: 30:00 lands big in the middle on the downbeat
    value = 30;
    const p = interpolate(f, [fr(T.clockHero), fr(T.clockHero) + 4], [0, 1], { ...clamp, easing: snap });
    top = interpolate(p, [0, 1], [190, 820]);
    scale = interpolate(p, [0, 1], [1, 2.4]) * bounce(f, 0.04);
  } else if (f < fr(T.exactly)) {
    // the scroll: 00:00 -> 30:00 in one beat
    const p = interpolate(f, [fr(T.spin), fr(T.spin + 1)], [0, 1], clamp);
    value = 30 * p;
    scale = f >= fr(T.spin) && f < fr(T.spin + 1) ? 1.25 : 1;
    if (f >= fr(T.wait)) opacity = Math.floor((f - fr(T.wait)) / 7) % 2 ? 0.3 : 1;
  } else if (f >= fr(T.loop)) {
    value = 0;
    scale = popScale(f, fr(T.loop), 1.3);
  } else return null;
  const onYellow = f >= fr(T.end);
  return (
    <div style={{ position: "absolute", top, left: 0, width: W, display: "flex", justifyContent: "center", transform: `scale(${scale})`, opacity }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          padding: "14px 34px 14px 28px",
          borderRadius: 999,
          background: onYellow ? C.ink : "rgba(11,11,16,0.85)",
        }}
      >
        <div style={{ width: 22, height: 22, borderRadius: 11, background: C.yellow }} />
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 64, color: "white", letterSpacing: 2 }}>{fmt(value)}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- twist: one scroll
const Twist: React.FC = () => {
  const f = useCurrentFrame() + fr(T.twist);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <AbsoluteFill style={{ transform: "scale(1.06)", filter: "saturate(0.55) brightness(0.8)" }}>
        <Video clip="scroll" startFrom={60} />
      </AbsoluteFill>
      <Shade k={0.75} />
      <div style={{ position: "absolute", left: 80, bottom: 400 }}>
        {f < fr(T.wait) ? (
          <>
            <Word f={f} at={T.twist} size={100} weight={700}>
              or…
            </Word>
            <Word f={f} at={T.twist + 1} size={165}>
              one scroll.
            </Word>
          </>
        ) : (
          <>
            <Word f={f} at={T.wait} size={100} weight={700}>
              wait.
            </Word>
            <Word f={f} at={T.wait + 0.5} size={125}>
              where did
            </Word>
            <Word f={f} at={T.wait + 1} size={125}>
              my <span style={{ color: C.yellow }}>30</span> go?
            </Word>
          </>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Exactly.
const Exactly: React.FC = () => {
  const f = useCurrentFrame() + fr(T.exactly);
  return (
    <AbsoluteFill style={{ background: C.screen, justifyContent: "center", alignItems: "center" }}>
      <Word f={f} at={T.exactly} size={205} origin="center center" style={{ textShadow: "none" }}>
        Exactly<span style={{ color: C.yellow }}>.</span>
      </Word>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- product: scan a key (on the drop)
const Product: React.FC = () => {
  const f = useCurrentFrame() + fr(T.product);
  const contact = fr(T.contact);
  const keyP = interpolate(f, [fr(T.contact - 1), contact], [0, 1], { ...clamp, easing: Easing.bezier(0.5, 0, 0.2, 1) });
  const pW = 440;
  const pH = Math.round((pW * 1407) / 640);
  const dim = f >= contact ? interpolate(f, [contact, contact + 3], [0, 1], clamp) : 0;
  const kx = interpolate(keyP, [0, 1], [1250, 600]);
  const ky = interpolate(keyP, [0, 1], [300, 420]);
  const krot = interpolate(keyP, [0, 1], [28, -8]);
  const b = bounce(f, 0.03);
  return (
    <AbsoluteFill style={{ background: C.blue, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${b})` }}>
        {[0, 1].map((i) => {
          const s = contact + i * fr(0.5);
          const rp = interpolate(f, [s, s + 14], [0, 1], clamp);
          if (rp <= 0 || rp >= 1) return null;
          const r = 60 + rp * 900;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: 690 - r,
                top: 530 - r,
                width: r * 2,
                height: r * 2,
                borderRadius: "50%",
                border: `${12 * (1 - rp) + 2}px solid ${C.yellow}`,
                opacity: 1 - rp,
              }}
            />
          );
        })}
        <div style={{ position: "absolute", left: (W - pW) / 2 - 18, top: 470, width: pW + 36, height: pH + 36, borderRadius: 78, background: C.screen }}>
          <div style={{ position: "absolute", left: 18, top: 18, width: pW, height: pH, borderRadius: 62, overflow: "hidden", background: C.screen }}>
            <Img src={staticFile("brand/app6.webp")} style={{ width: pW, height: pH, opacity: 1 - dim }} />
            <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: dim }}>
              <div style={{ display: "flex", gap: 34, transform: `scale(${popScale(f, contact, 1.4) || 1})` }}>
                <div style={{ width: 54, height: 190, borderRadius: 18, background: C.yellow }} />
                <div style={{ width: 54, height: 190, borderRadius: 18, background: C.yellow }} />
              </div>
            </AbsoluteFill>
          </div>
        </div>
        <Img
          src={staticFile("brand/locky-key.svg")}
          style={{ position: "absolute", left: kx, top: ky, width: 380, borderRadius: 26, transform: `rotate(${krot}deg)`, boxShadow: "0 30px 80px rgba(0,0,0,0.45)" }}
        />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 80, top: 250 }}>
        <Word f={f} at={T.product} size={125}>
          Scan a key.
        </Word>
      </div>
      <div style={{ position: "absolute", left: 80, bottom: 230 }}>
        <Word f={f} at={T.contact + 1} size={125}>
          Apps <span style={{ color: C.yellow }}>pause.</span>
        </Word>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end card
const EndCard: React.FC = () => {
  const f = useCurrentFrame() + fr(T.end);
  const up = interpolate(f, [fr(T.logo), fr(T.logo) + 4], [0, 1], { ...clamp, easing: snap });
  const b = bounce(f, 0.03);
  const fin = f >= fr(T.final) ? 1 + 0.05 * Math.exp(-(f - fr(T.final)) / 3) : 1;
  return (
    <AbsoluteFill style={{ background: C.yellow, overflow: "hidden", transform: `scale(${fin})` }}>
      <div
        style={{
          position: "absolute",
          left: 80,
          top: interpolate(up, [0, 1], [560, 420]),
          transformOrigin: "left top",
          transform: `scale(${interpolate(up, [0, 1], [1, 0.62]) * b})`,
        }}
      >
        <div style={{ display: "flex", gap: 34 }}>
          <Word f={f} at={T.end} size={160} color={C.ink} style={{ textShadow: "none" }}>
            Do
          </Word>
          <Word f={f} at={T.end + 0.5} size={160} color={C.ink} style={{ textShadow: "none" }}>
            your
          </Word>
        </div>
        <Word f={f} at={T.end + 1} size={640} color={C.ink} style={{ lineHeight: 0.8, letterSpacing: -40, marginLeft: -20, textShadow: "none" }} origin="left top">
          30.
        </Word>
      </div>
      {f >= fr(T.logo) && (
        <div style={{ position: "absolute", left: 80, top: 1120, transformOrigin: "left center", transform: `scale(${popScale(f, fr(T.logo), 1.15)})` }}>
          <div style={{ width: 640, height: 235, overflow: "hidden", position: "relative" }}>
            <Img src={staticFile("brand/logo.svg")} style={{ position: "absolute", width: 733, left: -46, top: -167 }} />
          </div>
        </div>
      )}
      <div style={{ position: "absolute", left: 88, top: 1395 }}>
        <Word f={f} at={T.logo + 1} size={44} color={C.ink} style={{ fontFamily: MONO, fontWeight: 700, letterSpacing: 1, textShadow: "none" }}>
          Live now, post later.
        </Word>
      </div>
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ zIndex: 200, pointerEvents: "none", opacity: 0.06, mixBlendMode: "overlay" }}>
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
    <Sequence from={0} durationInFrames={SHOTS[0].f1}>
      <Opening />
    </Sequence>
    {SHOTS.slice(1).map((s, i) => (
      <Sequence key={i} from={s.f0} durationInFrames={s.f1 - s.f0}>
        <ShotView i={i + 1} />
      </Sequence>
    ))}
    <Sequence from={fr(T.twist)} durationInFrames={fr(T.exactly) - fr(T.twist)}>
      <Twist />
    </Sequence>
    <Sequence from={fr(T.exactly)} durationInFrames={fr(T.product) - fr(T.exactly)}>
      <Exactly />
    </Sequence>
    <Sequence from={fr(T.product)} durationInFrames={fr(T.end) - fr(T.product)}>
      <Product />
    </Sequence>
    <Sequence from={fr(T.end)}>
      <EndCard />
    </Sequence>
    <AbsoluteFill style={{ zIndex: 120 }}>
      <Clock />
    </AbsoluteFill>
    <Grain />
  </AbsoluteFill>
);
