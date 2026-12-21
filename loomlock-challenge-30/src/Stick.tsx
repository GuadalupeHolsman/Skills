import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import {
  BLUE, Book, Figure, GREY, Guitar, Heart, INK, Ink, Notes, PAPER, Phone, Pot, Timer, YELLOW,
  boil, fmt, pose, rig, wobLine, wobLoop, type Mood, type Pose,
} from "./draw";
import { CHUNKS, SHOW, SHOWI, WORDS, fw } from "./words";

const fontHandle = delayRender("fonts");
Promise.all(
  [
    new FontFace("Montserrat", `url(${staticFile("fonts/montserrat-latin-900-normal.woff2")})`, { weight: "900" }),
    new FontFace("Space Mono", `url(${staticFile("fonts/space-mono-latin-700-normal.woff2")})`, { weight: "700" }),
  ].map((f) => f.load().then((l) => document.fonts.add(l)))
).then(() => continueRender(fontHandle));

const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const backOut = Easing.bezier(0.34, 1.56, 0.64, 1);
const prog = (f: number, at: number, dur = 10) => interpolate(f, [at, at + dur], [0, 1], clamp);
const lerpPose = (a: Pose, b: Pose, t: number): Pose =>
  Object.fromEntries(Object.keys(a).map((k) => [k, a[k as keyof Pose] + (b[k as keyof Pose] - a[k as keyof Pose]) * t])) as Pose;

// ---------------------------------------------------------------- poses
const WAVE = (f: number) => pose({ rua: 125, rfa: 165 + Math.sin(f / 3) * 22 });
const HOLD_PHONE = pose({ lua: -35, lfa: 160, rua: 35, rfa: -160 });
const ONE_HAND_PHONE = pose({ rua: 30, rfa: -170 });
const CALL = pose({ rua: 100, rfa: -150 });
const READ = pose({ lua: -25, lfa: -160, rua: 25, rfa: 160 });
const STIR = (f: number) => pose({ rua: 62, rfa: 100 + Math.sin(f / 4) * 14 });
const STRUM = (f: number) => pose({ lua: -70, lfa: -120, rua: 40, rfa: -100 + Math.sin(f / 2.5) * 16 });
const SHRUG_ARMS: Partial<Pose> = { lua: -62, lfa: -150, rua: 62, rfa: 150, head: 9 };
const SHRUG = pose(SHRUG_ARMS);
const YAY = (f: number) => pose({ lua: -150 + Math.sin(f / 4) * 6, lfa: -168, rua: 150 - Math.sin(f / 4) * 6, rfa: 168 });
const SIT = (p: Partial<Pose>) => pose({ thigh: 45, lth: -32, rth: 32, lsh: -4, rsh: 4, ...HOLD_PHONE, ...p });

// ---------------------------------------------------------------- type (same system as the reel)
const display = (w: string, i = -1) => {
  if (SHOWI[i]) return SHOWI[i];
  const m = w.match(/^([A-Za-z-]+)(.*)$/);
  return m && SHOW[m[1]] ? SHOW[m[1]] + m[2] : w;
};

const Captions: React.FC<{ f: number }> = ({ f }) => {
  if (f >= fw(97)) return null;
  let ci = -1;
  for (let i = 0; i < CHUNKS.length; i++) if (f >= fw(CHUNKS[i][0]) - 2) ci = i;
  if (ci < 0) return null;
  const [a, b] = CHUNKS[ci];
  let cur = a;
  for (let i = a; i <= b; i++) if (f >= fw(i) - 1) cur = i;
  return (
    <div style={{ position: "absolute", top: 290, left: 70, width: W - 140, display: "flex", flexWrap: "wrap", justifyContent: "center", columnGap: 28, rowGap: 6 }}>
      {WORDS.slice(a, b + 1).map((w, k) => {
        const i = a + k;
        const at = fw(i) - 1;
        if (f < at) return null;
        const s = 1 + (1 - backOut(prog(f, at, 5))) * 0.25;
        const on = i === cur;
        return (
          <div key={i} style={{ position: "relative", transform: `scale(${s})`, transformOrigin: "50% 70%" }}>
            {on && <div style={{ position: "absolute", left: -7, right: -7, top: 14, bottom: 6, background: YELLOW, borderRadius: 10, transform: "rotate(-1.5deg)" }} />}
            <div style={{ position: "relative", fontFamily: "Montserrat", fontWeight: 900, fontSize: 84, letterSpacing: -2, color: INK, lineHeight: 1.12 }}>
              {display(w.w, i)}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Kinetic: React.FC<{ f: number; at: number; text: string; size: number; color?: string; slam?: boolean }> = ({ f, at, text, size, color = INK, slam }) => {
  if (f < at) return null;
  return (
    <div style={{ fontFamily: "Montserrat", fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, color, lineHeight: 1, whiteSpace: "nowrap", overflow: slam ? "visible" : "hidden", padding: "0.25em 0.3em 0.3em", margin: "-0.25em -0.3em -0.3em" }}>
      {text.split("").map((ch, i) => {
        const t = f - at - i * (slam ? 1.5 : 0.9);
        const e = backOut(interpolate(t, [0, 7], [0, 1], clamp));
        const tr = slam ? `translateY(${(1 - e) * -18}%) scale(${1 + (1 - e) * 0.45})` : `translateY(${(1 - e) * 115}%) rotate(${(1 - e) * 12}deg)`;
        return (
          <span key={i} style={{ display: "inline-block", whiteSpace: "pre", transform: tr, visibility: t >= 0 ? "visible" : "hidden", transformOrigin: "50% 80%" }}>
            {ch}
          </span>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- set pieces
const Ground: React.FC<{ f: number; y?: number }> = ({ f, y = 1400 }) => <Ink d={wobLine([[60, y], [540, y + 4], [1020, y]], boil(f) + 200, 4)} w={7} />;

const Couch: React.FC<{ f: number }> = ({ f }) => {
  const b = boil(f) + 300;
  return (
    <g>
      <Ink d={wobLine([[270, 960], [810, 960], [810, 1160], [270, 1160]], b, 3, true)} w={8} fill="#D9D3C4" />
      <Ink d={wobLine([[230, 1100], [850, 1100], [850, 1250], [230, 1250]], b + 1, 3, true)} w={8} fill="#CFC8B6" />
      <Ink d={wobLine([[200, 1040], [290, 1040], [290, 1250], [200, 1250]], b + 2, 3, true)} w={8} fill="#D9D3C4" />
      <Ink d={wobLine([[790, 1040], [880, 1040], [880, 1250], [790, 1250]], b + 3, 3, true)} w={8} fill="#D9D3C4" />
      <Ink d={wobLine([[250, 1250], [250, 1300]], b + 4, 2)} w={8} />
      <Ink d={wobLine([[830, 1250], [830, 1300]], b + 5, 2)} w={8} />
      <Ink d={wobLine([[60, 1300], [1020, 1302]], b + 6, 4)} w={7} />
    </g>
  );
};

const Window: React.FC<{ f: number; night: boolean }> = ({ f, night }) => {
  const b = boil(f) + 400;
  return (
    <g>
      <Ink d={wobLine([[110, 560], [370, 560], [370, 800], [110, 800]], b, 3, true)} w={8} fill={night ? "#2B2F6B" : "#DCEBF5"} />
      <Ink d={wobLine([[240, 560], [240, 800]], b + 1, 2)} w={6} />
      {night ? (
        <>
          <Ink d={wobLoop(180, 640, 30, 30, b + 2, 2)} w={6} fill="#F4F0DC" color="#F4F0DC" />
          <circle cx={194} cy={630} r={26} fill="#2B2F6B" />
          {[[300, 610], [320, 700], [280, 760]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={4} fill="#F4F0DC" />)}
        </>
      ) : (
        <Ink d={wobLoop(305, 640, 34, 34, b + 3, 2)} w={6} fill={YELLOW} color="#E0A800" />
      )}
    </g>
  );
};

type PanelState = "empty" | "could" | "no" | "yes";
const PANELS: [number, number][] = [[300, 760], [780, 760], [300, 1200], [780, 1200]];

const PanelArt: React.FC<{ k: number; f: number; mood: Mood }> = ({ k, f, mood }) => {
  if (k === 0) {
    const q = STIR(f);
    return <Figure x={-40} y={60} s={0.56} q={q} f={f} seed={k} mood={mood}><Pot x={190} y={30} f={f} /></Figure>;
  }
  if (k === 1) {
    const j = rig(CALL);
    return (
      <Figure x={-10} y={60} s={0.56} q={CALL} f={f} seed={k} mood={mood} front={<Phone x={j.rHand[0]} y={j.rHand[1]} f={f} rot={20} s={0.9} lit={false} />}>
        <Heart x={170} y={-300 - ((f / 2) % 40)} s={1.6} f={f} />
      </Figure>
    );
  }
  if (k === 2) {
    return <Figure x={0} y={60} s={0.56} q={READ} f={f} seed={k} mood={mood} look={[0, 0.7]} front={<Book x={0} y={-150} f={f} />} />;
  }
  const q = STRUM(f);
  return <Figure x={10} y={60} s={0.56} q={q} f={f} seed={k} mood={mood} front={<><Guitar f={f} /><Notes x={140} y={-300} f={f} /></>} />;
};

const Grid: React.FC<{ f: number; states: PanelState[]; drawAt?: number; marks: number[] }> = ({ f, states, drawAt, marks }) => (
  <g>
    {PANELS.map(([cx, cy], k) => {
      const b = boil(f) + 500 + k * 5;
      const p = drawAt === undefined ? 1 : prog(f, drawAt + k * 3, 9);
      const st = states[k];
      const m = marks[k];
      const pm = prog(f, m, 7);
      return (
        <g key={k}>
          <Ink d={wobLine([[cx - 215, cy - 195], [cx + 215, cy - 195], [cx + 215, cy + 195], [cx - 215, cy + 195]], b, 4, true)} w={8} p={p} fill={st === "yes" && pm >= 1 ? YELLOW : "#FFFFFF"} />
          <svg x={cx - 215} y={cy - 195} width={430} height={390} viewBox="-215 -195 430 390" overflow="hidden">
            {st === "empty" && p >= 1 && (
              <text x={0} y={40} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={140} fill={GREY}>?</text>
            )}
            {st !== "empty" && (
              <g opacity={st === "no" ? 0.4 : 1}>
                <PanelArt k={k} f={f} mood={st === "no" ? "flat" : st === "yes" && pm > 0 ? "big" : "smile"} />
              </g>
            )}
          </svg>
          {st === "no" && (
            <>
              <Ink d={wobLine([[cx - 170, cy - 150], [cx + 170, cy + 150]], b + 1, 5)} w={14} p={pm} />
              <Ink d={wobLine([[cx + 170, cy - 150], [cx - 170, cy + 150]], b + 2, 5)} w={14} p={prog(f, m + 4, 7)} />
            </>
          )}
          {st === "yes" && pm > 0 && (
            <g transform={`translate(${cx + 150},${cy - 140}) scale(${0.6 + backOut(pm) * 0.4})`}>
              <Ink d={wobLoop(0, 0, 46, 46, b + 3, 2)} w={7} fill={INK} />
              <Ink d={wobLine([[-20, 2], [-5, 18], [22, -16]], b + 4, 2)} w={9} color={YELLOW} p={pm} />
            </g>
          )}
        </g>
      );
    })}
  </g>
);

// ---------------------------------------------------------------- challenge pieces
const STRUM_ARMS = (f: number): Partial<Pose> => ({ lua: -70, lfa: -120, rua: 40, rfa: -100 + Math.sin(f / 2.5) * 16 });
const HIPS = pose({ lua: -62, lfa: 62, rua: 62, rfa: -62 });

/** A rubber stamp that slams in. */
const Stamp: React.FC<{ f: number; at: number; text: string; x: number; y: number; rot?: number; size?: number; color?: string }> = ({ f, at, text, x, y, rot = -7, size = 120, color = BLUE }) => {
  if (f < at) return null;
  const e = backOut(prog(f, at, 6));
  const sc = 1 + (1 - e) * 1.4;
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`, opacity: Math.min(1, e * 2) }}>
      <div style={{ border: `${size * 0.09}px solid ${color}`, borderRadius: size * 0.16, padding: `${size * 0.06}px ${size * 0.22}px`, fontFamily: "Montserrat", fontWeight: 900, fontSize: size, letterSpacing: -size * 0.02, color, lineHeight: 1.05, whiteSpace: "nowrap" }}>
        {text}
      </div>
    </div>
  );
};

// the clock: [word index, minute it jumps to]
const JUMPS: [number, number][] = [[24, 0], [26, 1], [29, 3], [33, 5], [41, 9], [51, 14], [58, 20], [68, 29], [70, 30]];
const clockAt = (f: number) => {
  let k = -1;
  for (let i = 0; i < JUMPS.length; i++) if (f >= fw(JUMPS[i][0])) k = i;
  if (k < 0) return { min: 0, k };
  const [wi, m] = JUMPS[k];
  const prev = k > 0 ? JUMPS[k - 1][1] : 0;
  const j = fw(wi);
  if (m === 30) return { min: 30, k };
  const roll = Easing.out(Easing.cubic)(prog(f, j, 8));
  let min = prev + (m - prev) * roll;
  if (roll >= 1) {
    const sec = m === 29 ? interpolate(f, [j + 8, fw(70) - 2], [0, 59], clamp) : Math.min(50, (f - j - 8) * 0.25);
    min = m + sec / 60;
  }
  return { min, k };
};

const BigTimer: React.FC<{ f: number; y?: number }> = ({ f, y = 640 }) => {
  if (f < fw(24)) return null;
  const { min } = clockAt(f);
  const draw = prog(f, fw(24), 8);
  const pulse = (i: number) => (f >= fw(i) ? 0.12 * Math.exp(-(f - fw(i)) / 4) : 0);
  const sc = 1.3 + pulse(54) + pulse(57) + pulse(70) * 2.5 + pulse(87);
  const away = (interpolate(f, [fw(63), fw(63) + 18], [1, 0.12], clamp) + interpolate(f, [fw(68) - 4, fw(68)], [0, 0.88], clamp)) * (1 - prog(f, fw(89), 6));
  const done = f >= fw(70);
  const reset = f >= fw(82);
  const val = reset ? 0 : min;
  return (
    <g opacity={Math.min(1, away)}>
      <Timer x={540} y={y - (1 - Math.min(1, away)) * 60} text={fmt(val)} f={f} p={draw} hot={done && !reset} s={sc} />
      <g opacity={draw >= 1 ? 1 : 0}>
        <Ink d={wobLine([[240, y + 130], [840, y + 130], [840, y + 162], [240, y + 162]], boil(f) + 1800, 2, true)} w={6} fill="#FFFFFF" />
        <rect x={246} y={y + 136} width={Math.max(0, 588 * (val / 30))} height={20} fill={done && !reset ? "#E86A5B" : YELLOW} />
      </g>
    </g>
  );
};

const Stool: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => {
  const b = boil(f) + 1900;
  return (
    <g>
      <Ink d={wobLine([[x - 90, y], [x + 90, y], [x + 90, y + 28], [x - 90, y + 28]], b, 2, true)} w={7} fill="#C9A27A" />
      <Ink d={wobLine([[x - 70, y + 28], [x - 82, 1400]], b + 1, 2)} w={7} />
      <Ink d={wobLine([[x + 70, y + 28], [x + 82, 1400]], b + 2, 2)} w={7} />
    </g>
  );
};

const SideTable: React.FC<{ f: number }> = ({ f }) => {
  const b = boil(f) + 1950;
  return (
    <g>
      <Ink d={wobLine([[690, 1230], [860, 1230]], b, 2)} w={8} />
      <Ink d={wobLine([[720, 1230], [715, 1400]], b + 1, 2)} w={7} />
      <Ink d={wobLine([[830, 1230], [835, 1400]], b + 2, 2)} w={7} />
      <Phone x={775} y={1212} f={f} rot={90} s={0.7} lit={false} />
    </g>
  );
};

const Notes2: React.FC<{ f: number; n: number; x: number; y: number; spread?: number; grey?: boolean }> = ({ f, n, x, y, spread = 1, grey = false }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const r = (f / 40 + i / n) % 1;
      const dx = Math.sin(i * 2.3) * 220 * spread;
      return (
        <g key={i} transform={`translate(${x + dx * r},${y - r * 230}) scale(${1 + r * 0.6}) rotate(${Math.sin(f / 6 + i) * 14})`} opacity={1 - r * r}>
          <circle cx={0} cy={0} r={12} fill={grey ? GREY : INK} />
          <Ink d={wobLine([[11, 0], [11, -42], [28, -34]], boil(f) + 2000 + i, 1)} w={6} color={grey ? GREY : INK} />
        </g>
      );
    })}
  </g>
);

const Confetti: React.FC<{ f: number; at: number }> = ({ f, at }) => {
  if (f < at) return null;
  const t = (f - at) / 30;
  const cols = [YELLOW, BLUE, "#E86A5B", "#6CC3A0"];
  return (
    <g>
      {Array.from({ length: 46 }, (_, i) => {
        const a = (i / 46) * Math.PI * 2 + Math.sin(i * 7.1) * 0.3;
        const v = 900 + Math.sin(i * 3.7) * 420;
        const x = 540 + Math.cos(a) * v * t;
        const y = 640 + Math.sin(a) * v * t * 0.8 + 1400 * t * t;
        return <rect key={i} x={x - 9} y={y - 5} width={18} height={10} fill={cols[i % 4]} transform={`rotate(${f * 9 + i * 40} ${x} ${y})`} opacity={1 - Math.max(0, t - 1.2)} />;
      })}
    </g>
  );
};

const Jar: React.FC<{ f: number; x: number; y: number; c: string; label: string | null; i: number }> = ({ f, x, y, c, label, i }) => {
  const b = boil(f) + 2100 + i * 3;
  return (
    <g>
      <Ink d={wobLine([[x - 38, y - 120], [x + 38, y - 120], [x + 40, y], [x - 40, y]], b, 2, true)} w={6} fill="#FFFFFF" />
      <rect x={x - 32} y={y - 70} width={64} height={64} fill={c} opacity={0.85} />
      <Ink d={wobLine([[x - 42, y - 138], [x + 42, y - 138], [x + 42, y - 120], [x - 42, y - 120]], b + 1, 1.5, true)} w={6} fill={INK} />
      {label && (
        <g>
          <circle cx={x} cy={y - 95} r={20} fill={YELLOW} stroke={INK} strokeWidth={4} />
          <text x={x} y={y - 86} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={26} fill={INK}>{label}</text>
        </g>
      )}
    </g>
  );
};

// ---------------------------------------------------------------- scenes
const Scene: React.FC<{ f: number }> = ({ f }) => {
  const S = (i: number) => f >= fw(i);
  const shake = (at: number, amp = 10) => (f >= at ? Math.sin((f - at) * 2.3) * amp * Math.exp(-(f - at) / 5) : 0);

  // 1. Okay. Here's a CHALLENGE.
  if (!S(4)) {
    return (
      <svg width={W} height={H} style={{ transform: `translate(${shake(fw(3))}px, 0)` }}>
        <Ground f={f} />
        <Figure x={540} y={1250} s={1.15} q={S(1) ? pose({ rua: 128, rfa: 120 }) : WAVE(f)} f={f} mood="big" look={S(1) ? [0, 0] : [0, 0]} />
      </svg>
    );
  }
  // 2. 30 minutes. 1 thing. No switching.
  if (!S(10)) {
    const rows: [number, string][] = [[4, "30 minutes"], [6, "1 thing"], [8, "no switching"]];
    return (
      <svg width={W} height={H}>
        <Ink d={wobLine([[130, 580], [960, 590], [955, 1130], [135, 1120]], boil(f) + 2200, 5, true)} w={8} fill="#FFFFFF" p={prog(f, fw(4) - 6, 8)} />
        {rows.map(([wi, _], k) => {
          const y = 690 + k * 160;
          return (
            <g key={k}>
              <Ink d={wobLine([[210, y - 40], [280, y - 40], [280, y + 30], [210, y + 30]], boil(f) + 2210 + k, 2, true)} w={6} p={prog(f, fw(wi) - 2, 5)} />
              <Ink d={wobLine([[220, y - 6], [242, y + 18], [292, y - 58]], boil(f) + 2220 + k, 2)} w={11} color={BLUE} p={prog(f, fw(wi) + 6, 6)} />
            </g>
          );
        })}
        <Ground f={f} y={1600} />
        <Figure x={860} y={1420} s={0.75} q={pose({ lua: -140, lfa: -150 })} f={f} mood="smile" look={[-0.6, -0.5]} />
      </svg>
    );
  }
  // 3. Sounds easy? Sam thought so too.
  if (!S(16)) {
    const nod = S(12) ? Math.sin((f - fw(12)) / 3) * 6 : 0;
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1250} s={1.15} q={{ ...HIPS, head: nod }} f={f} mood="big" />
        {S(12) &&
          [[330, 780], [760, 760], [300, 1050], [790, 1020]].map(([x, y], i) => {
            const p = backOut(prog(f, fw(12) + i * 3, 6));
            return (
              <g key={i} transform={`translate(${x},${y}) scale(${p * (1 + 0.12 * Math.sin(f / 4 + i))}) rotate(${f * 2})`}>
                <Ink d={wobLine([[0, -30], [8, -8], [30, 0], [8, 8], [0, 30], [-8, 8], [-30, 0], [-8, -8]], boil(f) + 2300 + i, 2, true)} w={5} fill={YELLOW} />
              </g>
            );
          })}
      </svg>
    );
  }
  // 4. Sam picks one thing: guitar.
  if (!S(21)) {
    const chosen = S(20);
    const fade = 1 - prog(f, fw(20), 6);
    const fly = Easing.inOut(Easing.cubic)(prog(f, fw(20), 9));
    const opts = [
      <Book key="b" x={0} y={0} f={f} />,
      <Pot key="p" x={0} y={0} f={f} />,
      <g key="g" transform="translate(40,110)"><Guitar f={f} /></g>,
    ];
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1250} s={1.15} q={chosen && fly >= 1 ? pose(STRUM_ARMS(f)) : pose({ lua: -30, lfa: -150, head: 6 })} f={f} mood={chosen ? "big" : "o"} look={[0, -0.8]}
          front={chosen && fly >= 1 ? <Guitar f={f} /> : null} />
        {S(17) &&
          [300, 540, 780].map((x, i) => {
            const pop = backOut(prog(f, fw(17) + i * 3, 6));
            const isG = i === 2;
            if (chosen && !isG && fade <= 0) return null;
            if (chosen && isG && fly >= 1) return null;
            const gx = isG && chosen ? x + (540 - x) * fly : x;
            const gy = isG && chosen ? 820 + (1080 - 820) * fly : 820 + Math.sin(f / 8 + i) * 10;
            const sc = (isG && chosen ? 1 + fly * 0.15 : pop * (chosen ? fade : 1)) * 0.8;
            return (
              <g key={i} transform={`translate(${gx},${gy}) scale(${sc})`} opacity={chosen && !isG ? fade : 1}>
                {opts[i]}
              </g>
            );
          })}
      </svg>
    );
  }
  // 5. Scans a key. Timer on.
  if (!S(26)) {
    const q = ONE_HAND_PHONE;
    const j = rig(q);
    const px = 540 + j.rHand[0] * 1.15, py = 1250 + j.rHand[1] * 1.15;
    const k = Easing.bezier(0.45, 0, 0.15, 1)(interpolate(f, [fw(21), fw(23)], [0, 1], clamp));
    const kx = interpolate(k, [0, 1], [1180, px + 120]);
    const ky = interpolate(k, [0, 1], [900, py + 30]);
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1250} s={1.15} q={q} f={f} mood={S(23) ? "big" : "smile"} look={[0.5, 0.6]} front={<Phone x={j.rHand[0]} y={j.rHand[1]} f={f} />} />
        {S(23) &&
          [0, 1, 2].map((i) => {
            const r = prog(f, fw(23) + i * 5, 18);
            if (r <= 0 || r >= 1) return null;
            return <circle key={i} cx={px} cy={py} r={60 + r * 300} fill="none" stroke={YELLOW} strokeWidth={14 * (1 - r) + 3} opacity={1 - r} />;
          })}
        {f >= fw(21) && (
          <foreignObject x={kx - 85} y={ky - 54} width={170} height={108} transform={`rotate(${-25 + k * 13} ${kx} ${ky})`}>
            <Img src={staticFile("brand/locky-key.svg")} style={{ width: 170 }} />
          </foreignObject>
        )}
        <BigTimer f={f} />
      </svg>
    );
  }
  // 6. Minute 9: the spices. Alphabetically.
  if (S(41) && !S(51)) {
    const order0 = [3, 0, 5, 1, 4, 2], order1 = [1, 4, 0, 5, 2, 3], order2 = [0, 1, 2, 3, 4, 5];
    const cols = ["#E86A5B", YELLOW, "#6CC3A0", "#C0763A", BLUE, "#9B7BD8"];
    const posOf = (ord: number[], jar: number) => 260 + ord.indexOf(jar) * 112;
    const m1 = Easing.inOut(Easing.cubic)(prog(f, fw(47), 8));
    const m2 = Easing.inOut(Easing.cubic)(prog(f, fw(50), 8));
    const reach = Math.sin(f / 3) * 12;
    return (
      <svg width={W} height={H} style={{ transform: `translate(${shake(fw(41), 6)}px,0)` }}>
        <BigTimer f={f} />
        <Ink d={wobLine([[180, 1010], [960, 1012]], boil(f) + 2400, 3)} w={10} />
        <Ink d={wobLine([[200, 1012], [200, 1060]], boil(f) + 2401, 2)} w={8} />
        <Ink d={wobLine([[940, 1012], [940, 1060]], boil(f) + 2402, 2)} w={8} />
        {[0, 1, 2, 3, 4, 5].map((jar) => {
          const x0 = posOf(order0, jar), x1 = posOf(order1, jar), x2 = posOf(order2, jar);
          const x = x0 + (x1 - x0) * m1 + (x2 - x1) * m2;
          const hop = Math.sin(m1 * Math.PI) * 40 + Math.sin(m2 * Math.PI) * 40;
          return <Jar key={jar} f={f} x={x} y={1006 - hop} c={cols[jar]} label={S(50) ? "ABCDEF"[jar] : null} i={jar} />;
        })}
        <Ground f={f} />
        <Figure x={300} y={1250} s={1.0} q={pose({ rua: 150 + reach, rfa: 130, lua: -20, lfa: -10 })} f={f} mood={S(50) ? "big" : "o"} look={[0.6, -0.6]} />
      </svg>
    );
  }
  // 7. The minute section on the stool (1, 3, 5, 14, 20, 29, 30)
  if (!S(71)) {
    const thumb = S(35) && !S(41);
    const look = S(54) && !S(58) && ((f >= fw(54) && f < fw(54) + 14) || (f >= fw(57) && f < fw(57) + 12));
    const zen = S(60) && !S(70);
    const done = S(70);
    let arms: Partial<Pose> = STRUM_ARMS(f);
    if (thumb) arms = { lua: -70, lfa: -120, rua: 70, rfa: -160 };
    if (done) arms = { lua: -150 + Math.sin(f / 4) * 6, lfa: -168, rua: 150 - Math.sin(f / 4) * 6, rfa: 168 };
    const q = SIT({ ...arms, head: zen ? Math.sin(f / 9) * 8 : 0 });
    const j = rig(q);
    const tAng = Math.sin(f / 2) * 30;
    const mood: Mood = done ? "big" : thumb ? "o" : zen ? "big" : look ? "o" : "smile";
    const lk: [number, number] = thumb ? [0.7, -0.5] : look ? [0, -1] : zen ? [0, -0.4] : [0.2, 0.5];
    const hx = j.rHand[0], hy = j.rHand[1];
    return (
      <svg width={W} height={H} style={{ transform: `translate(${shake(fw(70), 14)}px,0)` }}>
        {zen && <circle cx={460} cy={1000} r={interpolate(f, [fw(60), fw(60) + 20], [0, 420], clamp)} fill={YELLOW} opacity={0.28} />}
        {done && (
          <g transform="translate(540,640)">
            {Array.from({ length: 14 }, (_, i) => {
              const a = (i / 14) * Math.PI * 2 + f / 50;
              const r0 = 230 + prog(f, fw(70), 10) * 60;
              return <Ink key={i} d={wobLine([[Math.cos(a) * r0, Math.sin(a) * r0 * 0.7], [Math.cos(a) * (r0 + 90), Math.sin(a) * (r0 + 90) * 0.7]], boil(f) + 2500 + i, 2)} w={9} color="#E0A800" p={prog(f, fw(70), 6)} />;
            })}
          </g>
        )}
        <BigTimer f={f} />
        <Ground f={f} />
        <Stool f={f} x={470} y={1240} />
        <SideTable f={f} />
        <Figure x={470} y={1230} s={1.1} q={q} f={f} mood={mood} look={lk}
          front={
            <>
              {!done && <Guitar f={f} />}
              {thumb && (
                <g transform={`translate(${hx},${hy}) scale(1.5)`}>
                  <circle cx={0} cy={0} r={18} fill={PAPER} stroke={INK} strokeWidth={7} />
                  <g transform={`rotate(${-60 + tAng})`}>
                    <Ink d={wobLine([[0, -14], [0, -46]], boil(f) + 2600, 1)} w={8} />
                  </g>
                  {[0, 1].map((i) => (
                    <Ink key={i} d={wobLine([[-50 - i * 18, -30 + i * 10], [-60 - i * 18, 10 + i * 10]], boil(f) + 2610 + i, 2)} w={5} opacity={0.6} />
                  ))}
                  {S(39) && (
                    <g transform={`scale(${backOut(prog(f, fw(39), 6))})`}>
                      <rect x={-48} y={-90} width={96} height={170} rx={16} fill="none" stroke={INK} strokeWidth={5} strokeDasharray="14 12" opacity={0.7} />
                    </g>
                  )}
                </g>
              )}
            </>
          }
        />
        {!thumb && !done && S(26) && <Notes2 f={f} n={zen ? 9 : 3} x={640} y={1060} spread={zen ? 1.2 : 0.5} />}
        {look && (
          <g>
            <Ink d={wobLine([[600, 880], [612, 840]], boil(f) + 2700, 2)} w={7} />
            <Ink d={wobLine([[640, 895], [668, 862]], boil(f) + 2701, 2)} w={7} />
          </g>
        )}
        <Confetti f={f} at={fw(70)} />
      </svg>
    );
  }
  // 8. Sam did it. One whole song. Most of the right chords.
  if (!S(82)) {
    const sour = S(77);
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1250} s={1.15} q={S(74) ? pose(STRUM_ARMS(f)) : YAY(f)} f={f} mood={sour ? "sheepish" : "big"} look={sour ? [-0.4, 0.4] : [0, 0]} front={S(74) ? <Guitar f={f} /> : null} />
        {S(74) && !sour && <Notes2 f={f} n={5} x={680} y={1060} spread={0.9} />}
        {sour && (
          <g transform={`translate(760,${820 - prog(f, fw(77), 30) * 60}) rotate(${25 + Math.sin(f / 3) * 15})`}>
            <circle cx={0} cy={0} r={16} fill={GREY} />
            <Ink d={wobLine([[14, 0], [20, -34], [6, -52], [30, -60]], boil(f) + 2800, 5)} w={7} color={GREY} />
          </g>
        )}
        <BigTimer f={f} />
      </svg>
    );
  }
  // 9. Your turn. Pick one thing. 30 minutes. Tag someone who won't make it to 10.
  const tag = S(89);
  return (
    <svg width={W} height={H}>
      <BigTimer f={f} />
      <Ground f={f} />
      <Figure x={S(84) ? 260 : 540} y={1270} s={0.95} q={pose({ rua: 120, rfa: 110 })} f={f} mood="big" look={[0, 0.2]} />
      {S(84) && !tag &&
        [[520, 1060], [700, 980], [880, 1060]].map(([x, y], i) => (
          <g key={i} transform={`translate(${x},${y}) scale(${backOut(prog(f, fw(84) + i * 3, 6)) * 0.6})`}>
            {[<Book key="b" x={0} y={0} f={f} />, <Pot key="p" x={0} y={0} f={f} />, <g key="g" transform="translate(40,110)"><Guitar f={f} /></g>][i]}
          </g>
        ))}
      {tag && (
        <g transform={`translate(${780 + shake(fw(93), 8)},0)`}>
          <Figure x={0} y={1250} s={1.0} q={pose({ lua: -40, lfa: -150, rua: 40, rfa: 150 })} f={f} seed={7} hair="cap" mood="o" look={[-0.5, 0]} />
          {[0, 1].map((i) => {
            const r = ((f - fw(89)) / 20 + i / 2) % 1;
            return <path key={i} d={`M${70 + i * 20},${930 + r * 60} q-8,14 0,20 q8,-6 0,-20Z`} fill={BLUE} opacity={1 - r} />;
          })}
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- end card
const EndCard: React.FC<{ f: number }> = ({ f }) => {
  const at = fw(97);
  if (f < at) return null;
  return (
    <AbsoluteFill style={{ background: YELLOW }}>
      <div style={{ position: "absolute", left: 86, top: 250 }}>
        <Typed f={f} at={at} text="the 30-minute challenge" />
      </div>
      <div style={{ position: "absolute", left: 80, top: 360 }}>
        <Kinetic f={f} at={at} text="Do your" size={150} />
        <div style={{ marginLeft: -16, marginTop: 8 }}>
          <Kinetic f={f} at={fw(99)} text="30." size={540} slam />
        </div>
      </div>
      <div style={{ position: "absolute", left: 80, top: 1130 }}>
        <Kinetic f={f} at={fw(99) + 12} text="Scan a key." size={124} />
        <div style={{ height: 22 }} />
        <Typed f={f} at={fw(99) + 24} text="Live now, post later." />
      </div>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        <Figure x={890} y={1720} s={0.6} q={WAVE(f)} f={f} mood="big" />
      </svg>
    </AbsoluteFill>
  );
};

const Typed: React.FC<{ f: number; at: number; text: string }> = ({ f, at, text }) => {
  if (f < at) return null;
  const n = Math.min(text.length, Math.floor((f - at) * 1.5) + 1);
  return (
    <div style={{ fontFamily: "Space Mono", fontWeight: 700, fontSize: 48, color: INK, whiteSpace: "pre" }}>
      {text.slice(0, n)}
      {n < text.length && <span style={{ display: "inline-block", width: "0.55em", height: "0.9em", background: INK, verticalAlign: "-0.1em", marginLeft: 4 }} />}
    </div>
  );
};

const Tag: React.FC<{ f: number }> = ({ f }) =>
  f >= fw(4) && f < fw(97) ? (
    <div style={{ position: "absolute", top: 205, width: W, textAlign: "center", fontFamily: "Space Mono", fontWeight: 700, fontSize: 40, color: INK, opacity: 0.75 }}>
      the 30-minute challenge
    </div>
  ) : null;

const Paper: React.FC<{ f: number }> = ({ f }) => (
  <AbsoluteFill style={{ opacity: 0.08, mixBlendMode: "multiply" }}>
    <svg width={W} height={H}>
      <filter id={`p${boil(f) % 3}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves={3} seed={boil(f) % 3} />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width={W} height={H} filter={`url(#p${boil(f) % 3})`} />
    </svg>
  </AbsoluteFill>
);

const Overlays: React.FC<{ f: number }> = ({ f }) => {
  const S = (i: number) => f >= fw(i);
  return (
    <>
      {!S(4) && <Stamp f={f} at={fw(3)} text="CHALLENGE" x={540} y={760} size={130} />}
      {S(4) && !S(10) &&
        ([[4, "30 minutes"], [6, "1 thing"], [8, "no switching"]] as [number, string][]).map(([wi, t], k) => (
          <div key={k} style={{ position: "absolute", left: 320, top: 690 + k * 160 - 62 }}>
            <Kinetic f={f} at={fw(wi)} text={t} size={84} />
          </div>
        ))}
      {S(70) && !S(71) && <Stamp f={f} at={fw(70) + 4} text="DONE." x={800} y={880} size={110} rot={-10} color="#E86A5B" />}
      {S(82) && !S(84) && <Stamp f={f} at={fw(82)} text="YOUR TURN" x={540} y={880} size={110} rot={6} />}
      {S(89) && !S(97) && (
        <div style={{ position: "absolute", left: 540, top: 640, transform: `translateX(-50%) scale(${backOut(prog(f, fw(89) + 3, 6))})` }}>
          <div style={{ background: "white", border: `7px solid ${INK}`, borderRadius: 999, padding: "10px 34px", fontFamily: "Space Mono", fontWeight: 700, fontSize: 64, color: BLUE, whiteSpace: "nowrap" }}>@someone</div>
        </div>
      )}
      {S(96) && !S(97) && <Stamp f={f} at={fw(96)} text="10 MIN?" x={800} y={840} size={70} rot={-10} color="#E86A5B" />}
    </>
  );
};

export const Stick: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Audio src={staticFile("mix.wav")} />
      <Scene f={f} />
      <Overlays f={f} />
      <Tag f={f} />
      <Captions f={f} />
      <EndCard f={f} />
      <Paper f={f} />
    </AbsoluteFill>
  );
};
