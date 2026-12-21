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
import { CHUNKS, SHOW, WORDS, fw } from "./words";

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
const display = (w: string) => {
  const m = w.match(/^([A-Za-z]+)(.*)$/);
  return m && SHOW[m[1]] ? SHOW[m[1]] + m[2] : w;
};

const Captions: React.FC<{ f: number }> = ({ f }) => {
  if (f >= fw(86)) return null;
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
              {display(w.w)}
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

// ---------------------------------------------------------------- scenes
const Scene: React.FC<{ f: number }> = ({ f }) => {
  const S = (i: number) => f >= fw(i);

  // 1. This is Sam. Sam has 30 minutes before dinner.
  if (!S(9)) {
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1120} s={1.22} q={S(3) ? pose({}) : WAVE(f)} f={f} mood="big" />
        {S(5) && <Timer x={540} y={560} text="30:00" f={f} p={prog(f, fw(5), 8)} />}
      </svg>
    );
  }
  // 2. The plan: cook something real / call grandma / read a few pages / learn 3 chords
  if (!S(25)) {
    const fill = [11, 14, 16, 20];
    return (
      <svg width={W} height={H}>
        <Grid f={f} drawAt={fw(9)} states={fill.map((i) => (f >= fw(i) ? "could" : "empty"))} marks={[0, 0, 0, 0]} />
      </svg>
    );
  }
  // 3. But first, one quick video.
  if (!S(30)) {
    const t = backOut(prog(f, fw(27), 6));
    const q = lerpPose(pose({}), ONE_HAND_PHONE, t);
    const j = rig(q);
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <Figure x={540} y={1120} s={1.22} q={q} f={f} mood={S(28) ? "o" : "smile"} look={t > 0.5 ? [0.4, 0.8] : [0, 0]} glow={S(28)} front={t > 0 ? <Phone x={j.rHand[0]} y={j.rHand[1]} f={f} lit={S(28)} /> : null} />
      </svg>
    );
  }
  // 4-5. The scroll as a pose montage: every "Then..." cuts to Sam sunk deeper into the couch.
  //      one more = sitting / rusty knife = lying across it / a cat = upside down / 30 min later = on the floor
  //      / "Sam knows a lot about knives" = sitting up on the floor, a knife in a thought bubble.
  if (!S(52)) {
    const later = S(43);
    const stage = S(46) ? 4 : S(43) ? 3 : S(40) ? 2 : S(33) ? 1 : 0;
    const cutAt = [fw(30), fw(33), fw(40), fw(43), fw(46)][stage];
    const punch = 1 + 0.05 * Math.exp(-(f - cutAt) / 3);
    const run = interpolate(f, [fw(30), fw(43) - 4], [0, 30], { ...clamp, easing: Easing.in(Easing.quad) });
    const bub = backOut(prog(f, fw(49), 7));
    const ph = (x: number, y: number, rot = 0, lit = true) => <Phone x={x} y={y} f={f} rot={rot} lit={lit} />;
    let fig: React.ReactNode;
    if (stage === 0) {
      const q = SIT({ nod: 8, head: 4 });
      const j = rig(q);
      fig = <Figure x={540} y={1110} q={q} f={f} mood="flat" look={[0, 0.9]} glow front={ph(0, j.lHand[1] - 10)} />;
    } else if (stage === 1) {
      // lying across the couch, head on the left armrest, legs over the right one
      const q = pose({ torso: 90, head: 0, nod: 0, lua: 200, lfa: 200, rua: 215, rfa: 185, lth: 118, lsh: 62, rth: 108, rsh: 72, thigh: 115 });
      const j = rig(q);
      fig = <Figure x={600} y={1060} q={q} f={f} mood="flat" look={[0.3, -0.8]} glow front={ph((j.lHand[0] + j.rHand[0]) / 2, (j.lHand[1] + j.rHand[1]) / 2, 90)} />;
    } else if (stage === 2) {
      // upside down: head on the seat, legs up over the backrest
      const q = pose({ torso: 180, head: 0, nod: 0, lua: -40, lfa: -30, rua: 50, rfa: 100, lth: 200, lsh: 215, rth: 160, rsh: 145, thigh: 115 });
      const j = rig(q);
      fig = <Figure x={540} y={950} q={q} f={f} mood="smile" look={[0.6, 0]} glow front={ph(j.rHand[0], j.rHand[1], 200)} />;
    } else if (stage === 3) {
      // melted onto the floor, phone held over the face
      const q = pose({ torso: 90, head: 0, nod: 0, lua: 175, lfa: 180, rua: 185, rfa: 180, lth: 85, lsh: 95, rth: 95, rsh: 85, thigh: 115 });
      const j = rig(q);
      fig = <Figure x={640} y={1360} q={q} f={f} mood="flat" look={[0, -0.9]} glow front={ph((j.lHand[0] + j.rHand[0]) / 2, (j.lHand[1] + j.rHand[1]) / 2, 90)} />;
    } else {
      // sitting up on the floor, looking at us
      const q = pose({ lua: -30, lfa: -10, rua: 30, rfa: 10, lth: -70, lsh: -110, rth: 70, rsh: 110, thigh: 115 });
      fig = <Figure x={540} y={1330} q={q} f={f} mood="flat" look={[0.6, -0.3]} />;
    }
    return (
      <svg width={W} height={H}>
        <g transform={`translate(540,1100) scale(${punch}) translate(-540,-1100)`}>
          <Window f={f} night={later} />
          <Couch f={f} />
          {fig}
        </g>
        {!later &&
          [30, 33, 40].map((i, n) => {
            if (f < fw(i)) return null;
            const r = prog(f, fw(i), 18);
            return (
              <g key={i} transform={`translate(${540 + (n - 1) * 170 + r * (n - 1) * 50},${760 - r * 120}) rotate(${(n - 1) * 12}) scale(${0.7 + backOut(prog(f, fw(i), 6)) * 0.3})`}>
                <Ink d={wobLine([[-55, -80], [55, -80], [55, 80], [-55, 80]], boil(f) + 700 + n, 2, true)} w={6} fill={[YELLOW, "#E86A5B", "#6CC3A0"][n]} />
                {n === 0 && <path d="M-14,-22 L20,0 L-14,22 Z" fill={INK} />}
                {n === 1 && <Knife f={f} s={0.55} />}
                {n === 2 && <Cat f={f} />}
              </g>
            );
          })}
        <Timer x={790} y={600} text={fmt(later ? 30 : run)} f={f} hot={later} s={0.8} />
        {bub > 0 && (
          <g transform={`translate(800,860) scale(${bub})`}>
            <circle cx={-170} cy={160} r={12} fill={PAPER} stroke={INK} strokeWidth={6} />
            <circle cx={-130} cy={110} r={20} fill={PAPER} stroke={INK} strokeWidth={6} />
            <Ink d={wobLoop(0, 0, 130, 95, boil(f) + 1300, 6)} w={7} fill="#FFFFFF" />
            <Knife f={f} s={0.8} />
          </g>
        )}
      </svg>
    );
  }
  // 6. And nothing else happened.
  if (!S(56)) {
    return (
      <svg width={W} height={H}>
        <Grid f={f} states={["no", "no", "no", "no"]} marks={[fw(52), fw(53), fw(54), fw(55)]} />
      </svg>
    );
  }
  // 7. Sound familiar? Yeah. Us too.
  if (!S(61)) {
    const sh = S(58);
    const q = sh ? SIT(SHRUG_ARMS) : SIT({ nod: 10 });
    const j = rig(q);
    const pop = (i: number) => backOut(prog(f, fw(i), 6));
    return (
      <svg width={W} height={H}>
        <Window f={f} night />
        <Couch f={f} />
        <Figure x={540} y={1110} q={q} f={f} mood={sh ? "sheepish" : "flat"} look={[0, 0]} front={!sh ? <Phone x={0} y={j.lHand[1] - 10} f={f} /> : <Phone x={j.rHand[0]} y={j.rHand[1]} f={f} s={0.8} />} />
        {S(59) && (
          <>
            <g transform={`translate(150,1300) scale(${pop(59)}) translate(-150,-1300)`}>
              <Figure x={150} y={1060} s={0.85} q={SHRUG} f={f} seed={5} hair="pony" mood="sheepish" front={<Phone x={rig(SHRUG).rHand[0]} y={rig(SHRUG).rHand[1]} f={f + 3} s={0.8} />} />
            </g>
            <g transform={`translate(930,1300) scale(${pop(60)}) translate(-930,-1300)`}>
              <Figure x={930} y={1060} s={0.85} q={SHRUG} f={f} seed={9} hair="cap" mood="sheepish" front={<Phone x={rig(SHRUG).lHand[0]} y={rig(SHRUG).lHand[1]} f={f + 5} s={0.8} />} />
            </g>
          </>
        )}
      </svg>
    );
  }
  // 8. So the next day, Sam tries something different. (a key is scanned; nobody says a word about it)
  if (!S(69)) {
    const rise = Easing.out(Easing.cubic)(prog(f, fw(61), 24));
    const q = ONE_HAND_PHONE;
    const j = rig(q);
    const px = 600 + j.rHand[0], py = 1170 + j.rHand[1];
    const k = Easing.bezier(0.45, 0, 0.15, 1)(interpolate(f, [fw(64), fw(66)], [0, 1], clamp));
    const kx = interpolate(k, [0, 1], [1180, px + 120]);
    const ky = interpolate(k, [0, 1], [760, py + 30]);
    return (
      <svg width={W} height={H}>
        <g transform={`translate(230,${1400 - rise * 720})`}>
          <Ink d={wobLoop(0, 0, 80, 80, boil(f) + 900, 3)} w={8} fill={YELLOW} color="#E0A800" />
          {Array.from({ length: 8 }, (_, i) => {
            const a = (i / 8) * Math.PI * 2 + f / 40;
            return <Ink key={i} d={wobLine([[Math.cos(a) * 110, Math.sin(a) * 110], [Math.cos(a) * 150, Math.sin(a) * 150]], boil(f) + 901 + i, 2)} w={7} color="#E0A800" />;
          })}
        </g>
        <rect x={0} y={1404} width={W} height={H - 1404} fill={PAPER} />
        <Ground f={f} />
        <Figure x={600} y={1170} q={q} f={f} mood={S(67) ? "big" : "smile"} look={[0.5, 0.6]} front={<Phone x={j.rHand[0]} y={j.rHand[1]} f={f} />} />
        {S(66) &&
          [0, 1, 2].map((i) => {
            const r = prog(f, fw(66) + 3 + i * 5, 18);
            if (r <= 0 || r >= 1) return null;
            return <circle key={i} cx={px} cy={py} r={60 + r * 300} fill="none" stroke={YELLOW} strokeWidth={14 * (1 - r) + 3} opacity={1 - r} />;
          })}
        {f >= fw(64) && (
          <foreignObject x={kx - 85} y={ky - 54} width={170} height={108} transform={`rotate(${-25 + k * 13} ${kx} ${ky})`}>
            <Img src={staticFile("brand/locky-key.svg")} style={{ width: 170 }} />
          </foreignObject>
        )}
      </svg>
    );
  }
  // 9. Pasta. Grandma, on speaker. Ten pages. Three chords.
  if (!S(77)) {
    return (
      <svg width={W} height={H}>
        <Grid f={f} states={["yes", "yes", "yes", "yes"]} marks={[fw(69), fw(70), fw(73), fw(75)]} />
      </svg>
    );
  }
  // 10. Badly. But loudly.
  if (!S(80)) {
    const loud = S(79);
    const shake = loud ? Math.sin(f * 2.1) * 6 * Math.exp(-(f - fw(79)) / 12) : 0;
    return (
      <svg width={W} height={H}>
        <Ground f={f} />
        <g transform={`translate(${shake},0)`}>
          <Figure x={560} y={1120} s={1.22} q={STRUM(f * (loud ? 1.8 : 1))} f={f} mood={loud ? "big" : "sheepish"} look={loud ? [0, -0.3] : [-0.5, 0.5]} front={<><Guitar f={f} /></>} />
        </g>
        {!loud &&
          [0, 1, 2].map((i) => {
            const r = ((f - fw(77)) / 26 + i / 3) % 1;
            return (
              <g key={i} transform={`translate(${720 + i * 50},${640 - r * 160}) rotate(${(i - 1) * 35 + Math.sin(f / 3 + i) * 20})`} opacity={1 - r}>
                <circle cx={0} cy={0} r={13} fill={GREY} />
                <Ink d={wobLine([[11, 0], [16, -30], [5, -46], [24, -52]], boil(f) + 1400 + i, 4)} w={6} color={GREY} />
              </g>
            );
          })}
        {loud &&
          Array.from({ length: 7 }, (_, i) => {
            const r = ((f - fw(79)) / 22 + i / 7) % 1;
            const a = -150 + i * 22;
            const d = 260 + r * 360;
            const x = 560 + Math.sin((a * Math.PI) / 180) * d, y = 820 - Math.cos((a * Math.PI) / 180) * d * 0.7;
            return (
              <g key={i} transform={`translate(${x},${y}) scale(${1.4 + r})`} opacity={1 - r * r}>
                <circle cx={0} cy={0} r={12} fill={INK} />
                <Ink d={wobLine([[11, 0], [11, -42], [28, -34]], boil(f) + 1500 + i, 1)} w={6} />
              </g>
            );
          })}
        {loud &&
          [0, 1, 2].map((i) => (
            <Ink key={i} d={wobLine([[260 - i * 40, 620 + i * 70], [180 - i * 40, 580 + i * 70]], boil(f) + 1600 + i, 3)} w={9} p={prog(f, fw(79) + i * 2, 5)} />
          ))}
      </svg>
    );
  }
  // 11. Same 30 minutes. Very different Sam.
  return (
    <svg width={W} height={H}>
      <g transform="translate(880,640)">
        <Ink d={wobLoop(0, 0, 70, 70, boil(f) + 1100, 3)} w={8} fill={YELLOW} color="#E0A800" />
      </g>
      <Ground f={f} />
      <Figure x={540} y={1120} s={1.22} q={YAY(f)} f={f} mood="big" />
      <Timer x={330} y={600} text="30:00" f={f} p={prog(f, fw(80), 8)} />
      {S(83) &&
        [[300, 820], [790, 760], [330, 1080], [770, 1040]].map(([x, y], i) => {
          const p = backOut(prog(f, fw(83) + i * 3, 6));
          const tw = 1 + 0.15 * Math.sin(f / 4 + i);
          return (
            <g key={i} transform={`translate(${x},${y}) scale(${p * tw}) rotate(${f * 2})`}>
              <Ink d={wobLine([[0, -36], [9, -9], [36, 0], [9, 9], [0, 36], [-9, 9], [-36, 0], [-9, -9]], boil(f) + 1700 + i, 2, true)} w={6} fill={YELLOW} />
            </g>
          );
        })}
    </svg>
  );
};

/** A doodled knife (local coords, ~120 wide at s = 1). */
const Knife: React.FC<{ f: number; s?: number }> = ({ f, s = 1 }) => (
  <g transform={`scale(${s}) rotate(-35)`}>
    <Ink d={wobLine([[-20, -14], [110, -14], [70, 16], [-20, 16]], boil(f) + 1200, 2, true)} w={7} fill="#D9D6CF" />
    <Ink d={wobLine([[-100, -12], [-20, -12], [-20, 12], [-100, 12]], boil(f) + 1201, 2, true)} w={7} fill="#8A5A2B" />
    {[10, 40, 72].map((x, i) => <circle key={i} cx={x} cy={0} r={6} fill="#C0763A" opacity={0.8} />)}
  </g>
);

/** A doodled cat face. */
const Cat: React.FC<{ f: number }> = ({ f }) => {
  const b = boil(f) + 1250;
  return (
    <g>
      <Ink d={wobLine([[-36, -12], [-30, -46], [-10, -26], [10, -26], [30, -46], [36, -12], [34, 22], [0, 36], [-34, 22]], b, 2, true)} w={6} fill={PAPER} />
      <circle cx={-13} cy={-2} r={5} fill={INK} />
      <circle cx={13} cy={-2} r={5} fill={INK} />
      <Ink d={wobLine([[-6, 12], [0, 17], [6, 12]], b + 1, 1)} w={4} />
      <Ink d={wobLine([[-50, 8], [-24, 10]], b + 2, 1)} w={3} />
      <Ink d={wobLine([[50, 8], [24, 10]], b + 3, 1)} w={3} />
    </g>
  );
};

// ---------------------------------------------------------------- end card
const EndCard: React.FC<{ f: number }> = ({ f }) => {
  const at = fw(86);
  if (f < at) return null;
  return (
    <AbsoluteFill style={{ background: YELLOW }}>
      <div style={{ position: "absolute", left: 80, top: 360 }}>
        <Kinetic f={f} at={at} text="Do your" size={150} />
        <div style={{ marginLeft: -16, marginTop: 8 }}>
          <Kinetic f={f} at={fw(88)} text="30." size={540} slam />
        </div>
      </div>
      <div style={{ position: "absolute", left: 80, top: 1130 }}>
        <Kinetic f={f} at={fw(88) + 12} text="Scan a key." size={124} />
        <div style={{ height: 22 }} />
        <Typed f={f} at={fw(88) + 24} text="Live now, post later." />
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
  f < fw(25) ? (
    <div style={{ position: "absolute", top: 205, width: W, textAlign: "center", fontFamily: "Space Mono", fontWeight: 700, fontSize: 40, color: INK, opacity: 0.75 }}>
      what can you do in 30 min?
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

export const Stick: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Audio src={staticFile("mix.wav")} />
      <Scene f={f} />
      <Tag f={f} />
      <Captions f={f} />
      <EndCard f={f} />
      <Paper f={f} />
    </AbsoluteFill>
  );
};
