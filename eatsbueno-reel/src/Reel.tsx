import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';

// ---------- Brand ----------
const ORANGE = '#E36324';
const CREAM = '#F1EDE3';
const INK = '#17130F';
const BITTER = 'Bitter';
const LORA = 'Lora';
const DM = 'DM Sans';
for (const [family, file, weight, style] of [
  [BITTER, 'Bitter-900-normal', '900', 'normal'],
  [LORA, 'Lora-500-italic', '500', 'italic'],
  [DM, 'DMSans-500-normal', '500', 'normal'],
  [DM, 'DMSans-700-normal', '700', 'normal'],
]) {
  loadFont({family, url: staticFile(`fonts/${file}.woff2`), weight, style});
}

// ---------- Edit decision list ----------
// src0/len in source frames (25 fps). Frame files: NNNN.png = srcFrame - 12.
// s0→s1: slow push. Face is kept so the top of her head sits at y≈640, under the title.
type Seg = {src0: number; len: number; s0: number; s1: number};
const SEGS: Seg[] = [
  {src0: 13, len: 53, s0: 1.7, s1: 1.8}, // 0 Your company pays for your laptop,
  {src0: 76, len: 20, s0: 2.05, s1: 2.1}, // 1 your software,
  {src0: 102, len: 33, s0: 1.78, s1: 1.84}, // 2 and that chair.
  {src0: 136, len: 25, s0: 2.3, s1: 2.42}, // 3 What about your lunch?  (close-up)
  {src0: 171, len: 43, s0: 1.75, s1: 1.85}, // 4 EatsBueno gives every employee
  {src0: 214, len: 42, s0: 2.05, s1: 2.15}, // 5 an AI nutrition coach.
  {src0: 268, len: 56, s0: 1.7, s1: 1.86}, // 6 Snap your meal, and see what it does for your day.
  {src0: 333, len: 18, s0: 1.6, s1: 1.62}, // 7 No judgment.
  {src0: 359, len: 30, s0: 1.62, s1: 1.68}, // 8 It's a way of living.
  {src0: 393, len: 20, s0: 2.2, s1: 2.28}, // 9 Want it at work?
  {src0: 422, len: 27, s0: 2.3, s1: 2.4}, // 10 Send this to your HR.
];
const END_LEN = 45;
const segStart = (i: number) => SEGS.slice(0, i).reduce((a, s) => a + s.len, 0);
const VIDEO_LEN = segStart(SEGS.length);
export const REEL_FRAMES = VIDEO_LEN + END_LEN;

// Source seconds → output frame (clamped into the segment that holds it, or the next one).
const outAt = (sec: number) => {
  const f = Math.round(sec * 25);
  for (let i = 0; i < SEGS.length; i++) {
    const s = SEGS[i];
    if (f < s.src0) return segStart(i);
    if (f < s.src0 + s.len) return segStart(i) + f - s.src0;
  }
  return VIDEO_LEN;
};

const locate = (f: number) => {
  for (let i = 0; i < SEGS.length; i++) {
    const st = segStart(i);
    if (f < st + SEGS[i].len) return {i, local: f - st, seg: SEGS[i]};
  }
  return {i: SEGS.length - 1, local: SEGS[SEGS.length - 1].len - 1, seg: SEGS[SEGS.length - 1]};
};

const pad = (n: number) => String(n).padStart(4, '0');
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useCamera = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {i, local, seg} = locate(f);
  const push = interpolate(local, [0, seg.len], [seg.s0, seg.s1]);
  const punch = i === 0 ? 0 : 1 - spring({frame: local, fps, config: {damping: 18, stiffness: 220}});
  const s = push * (1 + 0.05 * punch);
  const faceY = 640 + 120 * (seg.s0 + seg.s1) / 2;
  return {s, tx: 540 * (1 - s), ty: faceY - 720 * s, srcFrame: seg.src0 + local, i, local};
};

const Plate: React.FC<{dir: 'fr' | 'cut'; style?: React.CSSProperties}> = ({dir, style}) => {
  const {s, tx, ty, srcFrame} = useCamera();
  return (
    <Img
      src={staticFile(`${dir}/${pad(srcFrame - 12)}.png`)}
      style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 2460, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${s})`, ...style}}
    />
  );
};

// ---------- Flower mark (8 petals) ----------
const FLOWER_SVG = (fill: string, center: string | null) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200">${Array.from({length: 8}, (_, k) => `<ellipse cx="0" cy="-52" rx="26" ry="46" fill="${fill}" transform="rotate(${k * 45})"/>`).join('')}${center ? `<circle r="26" fill="${center}"/>` : `<circle r="40" fill="${fill}"/>`}</svg>`;
const Flower: React.FC<{size: number; fill?: string; center?: string; style?: React.CSSProperties}> = ({size, fill = ORANGE, center = CREAM, style}) => (
  <svg viewBox="-100 -100 200 200" width={size} height={size} style={style}>
    {Array.from({length: 8}, (_, k) => (
      <ellipse key={k} cx={0} cy={-52} rx={26} ry={46} fill={fill} transform={`rotate(${k * 45})`} />
    ))}
    <circle r={26} fill={center} />
  </svg>
);
const FLOWER_MASK = `url("data:image/svg+xml;utf8,${encodeURIComponent(FLOWER_SVG('black', null))}")`;

// ---------- Kinetic title behind her (doubles as on-screen captions) ----------
type K = 'slab' | 'slabO' | 'ital' | 'italO';
type W = {t: string; at: number; k: K; size: number};
type Beat = {from: number; to: number; l1: W[]; l2: W[]; soft?: boolean};
const w = (t: string, at: number, k: K, size: number): W => ({t, at, k, size});

const BEATS: Beat[] = [
  {from: 0, to: segStart(3), l1: [w('YOUR', 0.56, 'slab', 118), w('COMPANY', 1.04, 'slab', 118)], l2: [w('PAYS', 1.38, 'slab', 270), w('for', 1.68, 'italO', 170)]},
  {from: segStart(3), to: segStart(4), l1: [w('WHAT', 5.46, 'slab', 118), w('ABOUT', 5.58, 'slab', 118), w('your', 5.76, 'italO', 118)], l2: [w('LUNCH?', 5.94, 'slab', 260)]},
  {from: segStart(4), to: segStart(5), l1: [w('EATSBUENO', 6.9, 'slab', 128)], l2: [w('gives', 7.32, 'ital', 120), w('every', 7.6, 'ital', 120), w('employee', 8.1, 'italO', 120)]},
  {from: segStart(5), to: segStart(6), l1: [w('AN', 8.54, 'slab', 104), w('AI', 8.86, 'slab', 104), w('NUTRITION', 9.26, 'slab', 104)], l2: [w('coach.', 9.66, 'italO', 250)]},
  {from: segStart(6), to: outAt(11.24), l1: [w('SNAP', 10.78, 'slab', 118), w('your', 10.8, 'italO', 118)], l2: [w('MEAL', 11.02, 'slab', 280)]},
  {from: outAt(11.24), to: segStart(7), l1: [w('and', 11.24, 'ital', 104), w('see', 11.72, 'ital', 104), w('what', 11.92, 'ital', 104), w('it', 12.04, 'ital', 104), w('does', 12.16, 'ital', 104), w('for', 12.3, 'ital', 104)], l2: [w('YOUR', 12.5, 'slab', 200), w('DAY.', 12.64, 'slabO', 200)]},
  {from: segStart(7), to: segStart(8), soft: true, l1: [w('NO', 13.38, 'slab', 200)], l2: [w('JUDGMENT.', 13.56, 'slab', 150)]},
  {from: segStart(8), to: segStart(9), soft: true, l1: [w("It's", 14.44, 'ital', 130), w('a', 14.58, 'ital', 130), w('way', 14.66, 'ital', 130)], l2: [w('of', 14.78, 'italO', 190), w('living.', 14.92, 'italO', 190)]},
  {from: segStart(9), to: segStart(10), l1: [w('WANT', 15.8, 'slab', 118), w('IT', 15.88, 'slab', 118)], l2: [w('at', 16.02, 'italO', 210), w('work?', 16.14, 'italO', 210)]},
  {from: segStart(10), to: VIDEO_LEN, l1: [w('SEND', 16.96, 'slab', 118), w('THIS', 17.02, 'slab', 118), w('to', 17.2, 'italO', 118), w('your', 17.4, 'italO', 118)], l2: [w('HR.', 17.5, 'slab', 300)]},
];

const styleFor = (k: K, size: number): React.CSSProperties => {
  const slab = k === 'slab' || k === 'slabO';
  return {
    fontFamily: slab ? BITTER : LORA,
    fontWeight: slab ? 900 : 500,
    fontStyle: slab ? 'normal' : 'italic',
    fontSize: size,
    letterSpacing: slab ? -size * 0.022 : 0,
    color: k === 'slabO' || k === 'italO' ? ORANGE : CREAM,
    margin: `0 ${size * 0.1}px`,
  };
};

// Rough width estimate so each line fits inside ~980 px.
const lineScale = (ws: W[], extra = 0) => {
  const est = ws.reduce((a, x) => {
    const slab = x.k === 'slab' || x.k === 'slabO';
    return a + x.t.length * x.size * (slab ? 0.74 : 0.47) + x.size * 0.2;
  }, extra);
  return Math.min(1, 980 / est);
};

const Word: React.FC<{word: W; from: number; soft?: boolean; scale?: number}> = ({word: raw, from, soft, scale = 1}) => {
  const word = {...raw, size: raw.size * scale};
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const at = Math.max(from, outAt(word.at));
  const p = spring({frame: f - at, fps, config: soft ? {damping: 26, stiffness: 120} : {damping: 14, stiffness: 180}});
  return (
    <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: word.size * 0.06, lineHeight: 1}}>
      <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 105}%) rotate(${(1 - p) * (soft ? 0 : 6)}deg)`, opacity: soft ? p : 1, ...styleFor(word.k, word.size)}}>{word.t}</span>
    </span>
  );
};

const BackTitle: React.FC = () => {
  const f = useCurrentFrame();
  const {s} = useCamera();
  const beat = BEATS.find((b) => f >= b.from && f < b.to);
  if (!beat) return null;
  const parallax = 1 + (s - 1.9) * 0.25;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 668, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center', transform: `scale(${parallax})`, transformOrigin: '50% 60%'}}>
      <div style={{whiteSpace: 'nowrap', display: 'flex', alignItems: 'flex-end'}}>
        {beat.from === segStart(4) ? <EatsFlower at={outAt(6.88)} /> : null}
        {beat.l1.map((x) => <Word key={x.t + x.at} word={x} from={beat.from} soft={beat.soft} scale={lineScale(beat.l1, beat.from === segStart(4) ? 140 : 0)} />)}
      </div>
      <div style={{whiteSpace: 'nowrap', display: 'flex', alignItems: 'flex-end'}}>
        {beat.l2.map((x) => <Word key={x.t + x.at} word={x} from={beat.from} soft={beat.soft} scale={lineScale(beat.l2)} />)}
      </div>
    </div>
  );
};

const EatsFlower: React.FC<{at: number}> = ({at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - at, fps, config: {damping: 12, stiffness: 160}});
  return <Flower size={112} style={{marginRight: 14, marginBottom: 14, transform: `scale(${p}) rotate(${(1 - p) * -120 + (f - at) * 0.8}deg)`}} />;
};

// ---------- Expense card ----------
const Stamp: React.FC<{at: number; label?: string}> = ({at, label = 'COVERED'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < at) return null;
  const p = spring({frame: f - at, fps, config: {damping: 10, stiffness: 260}});
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 10, background: ORANGE, color: CREAM, borderRadius: 999, padding: '8px 20px 8px 14px', fontFamily: DM, fontWeight: 700, fontSize: 26, letterSpacing: 2, transform: `scale(${interpolate(p, [0, 1], [1.8, 1])}) rotate(${interpolate(p, [0, 1], [-14, -4])}deg)`, opacity: Math.min(1, p * 2)}}>
      <svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" stroke={CREAM} strokeWidth="3.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
      {label}
    </div>
  );
};

const Row: React.FC<{at: number; stampAt?: number; label: string; lunch?: boolean; dim?: number; focus?: number}> = ({at, stampAt, label, lunch, dim = 0, focus = 0}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < at) return <div style={{height: 80}} />;
  const p = spring({frame: f - at, fps, config: {damping: 15, stiffness: 200}});
  const covered = stampAt !== undefined && f >= stampAt;
  const shake = lunch && !covered ? Math.sin((f - at) * 1.3) * interpolate(f - at, [4, 16], [7, 0], clamp) : 0;
  const pulse = 0.5 + 0.5 * Math.sin(f / 3);
  return (
    <div style={{height: 80, display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: `2px ${lunch && !covered ? 'dashed' : 'solid'} rgba(241,237,227,${0.14 + focus * 0.5})`, transform: `translateX(${(1 - p) * -60 + shake}px)`, opacity: p * (1 - dim * 0.7)}}>
      <span style={{fontFamily: DM, fontWeight: 500, fontSize: 42 + focus * 10, color: lunch && !covered ? `rgba(241,237,227,${0.55 + focus * 0.45})` : CREAM}}>{label}</span>
      {lunch && !covered ? (
        <span style={{fontFamily: BITTER, fontWeight: 900, fontSize: 64 + focus * 20, color: ORANGE, opacity: 0.55 + 0.45 * pulse}}>?</span>
      ) : stampAt !== undefined ? (
        <Stamp at={stampAt} />
      ) : null}
    </div>
  );
};

const ExpenseCard: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN1 = 32;
  const OUT1 = segStart(4) - 4; // flower wipe takes over
  const IN2 = segStart(5);
  const OUT2 = segStart(6) - 6;
  const first = f >= IN1 && f < OUT1 + 6;
  const second = f >= IN2 && f < OUT2 + 6;
  if (!first && !second) return null;
  const inAt = first ? IN1 : IN2;
  const outAtF = first ? OUT1 : OUT2;
  const p = spring({frame: f - inAt, fps, config: {damping: 16, stiffness: 170}});
  const q = interpolate(f, [outAtF, outAtF + 6], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const focus = first ? interpolate(f, [segStart(3), segStart(3) + 6], [0, 1], clamp) : 0;
  const rowsAt = first ? [39, outAt(3.2), outAt(4.56), outAt(4.9)] : [IN2, IN2, IN2, IN2];
  const stampsAt = first ? [45, outAt(3.2) + 6, outAt(4.56) + 6] : [IN2, IN2, IN2];
  return (
    <div style={{position: 'absolute', left: 70, top: 1150, width: 650, background: 'rgba(23,19,15,0.93)', borderRadius: 30, padding: '22px 34px 10px', boxShadow: '0 30px 80px rgba(0,0,0,0.35)', transformOrigin: '30% 100%', transform: `translateY(${(1 - p) * 140 + q * 260 + focus * 150}px) rotate(${interpolate(p, [0, 1], [4, -1.5])}deg) scale(${1 + focus * 0.06})`, opacity: Math.min(1, p * 1.5) * (1 - q)}}>
      <div style={{fontFamily: DM, fontWeight: 700, fontSize: 22, letterSpacing: 4, color: 'rgba(241,237,227,0.6)', paddingBottom: 10}}>COMPANY EXPENSES</div>
      <Row at={rowsAt[0]} stampAt={stampsAt[0]} label="Laptop" dim={focus} />
      <Row at={rowsAt[1]} stampAt={stampsAt[1]} label="Software" dim={focus} />
      <Row at={rowsAt[2]} stampAt={stampsAt[2]} label="Desk chair" dim={focus} />
      <Row at={rowsAt[3]} label="Lunch" lunch focus={focus} stampAt={first ? undefined : outAt(9.7)} />
    </div>
  );
};

// ---------- "Your day" line (no invented numbers) ----------
const DayLine: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN = outAt(11.3);
  const OUT = segStart(7) - 5;
  if (f < IN || f > OUT + 5) return null;
  const p = spring({frame: f - IN, fps, config: {damping: 16, stiffness: 170}});
  const q = interpolate(f, [OUT, OUT + 5], [0, 1], clamp);
  const draw = interpolate(f, [IN + 4, OUT - 4], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const W = 560;
  const labels = ['9 AM', '12 PM', '3 PM', '5 PM'];
  const d = `M 0 70 C 80 70, 120 40, 187 40 S 300 38, 373 40 S 480 42, ${W} 38`;
  return (
    <div style={{position: 'absolute', left: 70, top: 1190, width: 650, background: 'rgba(23,19,15,0.93)', borderRadius: 30, padding: '22px 44px 26px', transform: `translateY(${(1 - p) * 140 + q * 200}px) rotate(-1.5deg)`, opacity: Math.min(1, p * 1.5) * (1 - q)}}>
      <div style={{fontFamily: DM, fontWeight: 700, fontSize: 22, letterSpacing: 4, color: 'rgba(241,237,227,0.6)'}}>YOUR DAY</div>
      <svg width={W} height={110} viewBox={`0 0 ${W} 110`} style={{overflow: 'visible', marginTop: 16}}>
        <line x1={0} y1={100} x2={W} y2={100} stroke="rgba(241,237,227,0.18)" strokeWidth={2} />
        <path d={d} stroke={ORANGE} strokeWidth={8} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        <g transform={`translate(${draw * W}, 0)`}>
          <circle cy={draw < 0.05 ? 70 : 40} r={13} fill={CREAM} />
        </g>
        <g transform="translate(187, 40)" opacity={interpolate(draw, [0.3, 0.4], [0, 1], clamp)}>
          <Flower size={44} style={{transform: 'translate(-22px, -70px)'}} />
        </g>
      </svg>
      <div style={{display: 'flex', justifyContent: 'space-between', width: W, fontFamily: DM, fontWeight: 500, fontSize: 24, color: 'rgba(241,237,227,0.7)', marginTop: 4}}>
        {labels.map((l) => <span key={l}>{l}</span>)}
      </div>
    </div>
  );
};

// ---------- Send to HR ----------
const SendButton: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN = segStart(9) + 4;
  const PRESS = outAt(16.96);
  if (f < IN || f >= VIDEO_LEN) return null;
  const p = spring({frame: f - IN, fps, config: {damping: 14, stiffness: 180}});
  const press = f >= PRESS ? 1 - spring({frame: f - PRESS, fps, config: {damping: 9, stiffness: 300}}) : 0;
  const fly = interpolate(f, [PRESS + 2, PRESS + 14], [0, 1], {...clamp, easing: Easing.in(Easing.quad)});
  const sent = f >= PRESS + 8;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - p) * 160}px)`, opacity: Math.min(1, p * 1.5)}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, background: sent ? CREAM : ORANGE, color: sent ? INK : CREAM, borderRadius: 999, padding: '26px 46px', fontFamily: DM, fontWeight: 700, fontSize: 46, boxShadow: '0 24px 60px rgba(0,0,0,0.35)', transform: `scale(${1 - press * 0.12})`}}>
        {sent ? (
          <>
            <svg width="44" height="44" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" stroke={ORANGE} strokeWidth="3.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
            Sent to HR
          </>
        ) : (
          <>
            <svg width="44" height="44" viewBox="0 0 24 24" style={{transform: `translate(${fly * 700}px, ${fly * -900}px) rotate(${fly * -20}deg)`}}><path d="M3 11.5L21 3l-6.5 18-3.2-7.3L3 11.5z" fill={CREAM} /><path d="M11.3 13.7L21 3" stroke={ORANGE} strokeWidth="1.6" /></svg>
            Send to HR
          </>
        )}
      </div>
    </div>
  );
};

// ---------- Transitions ----------
const FlowerWipeOut: React.FC = () => {
  // orange flower grows from the "?" in the Lunch row until it covers the frame
  const f = useCurrentFrame();
  const st = segStart(4) - 7;
  if (f < st || f >= segStart(4)) return null;
  const t = interpolate(f, [st, segStart(4) - 1], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const size = interpolate(t, [0, 1], [60, 5200]);
  return <Flower size={size} center={ORANGE} style={{position: 'absolute', left: 630 - size / 2, top: 1462 - size / 2, transform: `rotate(${t * 90}deg)`}} />;
};

const useFlowerReveal = (): React.CSSProperties => {
  const f = useCurrentFrame();
  const st = segStart(4);
  if (f < st || f >= st + 10) return {};
  const t = interpolate(f, [st, st + 9], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const size = interpolate(t, [0, 1], [200, 5200]);
  return {
    WebkitMaskImage: FLOWER_MASK,
    maskImage: FLOWER_MASK,
    WebkitMaskSize: `${size}px ${size}px`,
    maskSize: `${size}px ${size}px`,
    WebkitMaskPosition: `${540 - size / 2}px ${760 - size / 2}px`,
    maskPosition: `${540 - size / 2}px ${760 - size / 2}px`,
    WebkitMaskRepeat: 'no-repeat',
    maskRepeat: 'no-repeat',
  };
};

const Shutter: React.FC = () => {
  // "Snap": viewfinder corners, then an iris closes and opens with a flash.
  const f = useCurrentFrame();
  const S = outAt(10.8);
  const show = f >= segStart(6) && f < outAt(11.5);
  if (!show) return null;
  const close = interpolate(f, [S - 3, S, S + 1, S + 5], [1, 0, 0, 1], clamp);
  const flash = interpolate(f, [S + 1, S + 2, S + 8], [0, 0.9, 0], clamp);
  const br = interpolate(f, [segStart(6), segStart(6) + 6], [0, 1], clamp) * interpolate(f, [S + 6, outAt(11.5)], [1, 0], clamp);
  const r = close * 1300;
  const C = (x: number, y: number, sx: number, sy: number) => (
    <path d={`M ${x} ${y + sy * 90} L ${x} ${y} L ${x + sx * 90} ${y}`} stroke={CREAM} strokeWidth={10} fill="none" strokeLinecap="round" />
  );
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: br}}>
        {C(150, 720, 1, 1)}
        {C(930, 720, -1, 1)}
        {C(150, 1560, 1, -1)}
        {C(930, 1560, -1, -1)}
      </svg>
      {close < 1 ? (
        <svg width={1080} height={1920} style={{position: 'absolute'}}>
          <defs>
            <mask id="iris">
              <rect width={1080} height={1920} fill="white" />
              <circle cx={540} cy={1000} r={r} fill="black" />
            </mask>
          </defs>
          <rect width={1080} height={1920} fill={INK} mask="url(#iris)" />
        </svg>
      ) : null}
      <AbsoluteFill style={{backgroundColor: 'white', opacity: flash}} />
    </AbsoluteFill>
  );
};

// ---------- End card ----------
const EndCard: React.FC = () => {
  const f = useCurrentFrame() - VIDEO_LEN;
  const {fps} = useVideoConfig();
  if (f < 0) return null;
  const a = spring({frame: f, fps, config: {damping: 12, stiffness: 140}});
  const b = spring({frame: f - 6, fps, config: {damping: 15, stiffness: 160}});
  const c = spring({frame: f - 12, fps, config: {damping: 15, stiffness: 160}});
  return (
    <AbsoluteFill style={{backgroundColor: INK, alignItems: 'center', justifyContent: 'center'}}>
      <Flower size={230} style={{transform: `scale(${a}) rotate(${(1 - a) * -180 + f}deg)`}} />
      <div style={{fontFamily: BITTER, fontWeight: 900, fontSize: 150, color: CREAM, letterSpacing: -3, marginTop: 30, transform: `translateY(${(1 - b) * 60}px)`, opacity: b}}>EatsBueno</div>
      <div style={{fontFamily: LORA, fontStyle: 'italic', fontWeight: 500, fontSize: 64, color: ORANGE, marginTop: 6, transform: `translateY(${(1 - b) * 60}px)`, opacity: b}}>your AI nutrition coach at work</div>
      <div style={{marginTop: 70, background: ORANGE, color: CREAM, borderRadius: 999, padding: '24px 48px', fontFamily: DM, fontWeight: 700, fontSize: 44, transform: `scale(${c})`}}>Send this to your HR</div>
      <div style={{position: 'absolute', bottom: 420, fontFamily: DM, fontWeight: 700, fontSize: 24, letterSpacing: 5, color: 'rgba(241,237,227,0.55)', opacity: c}}>SMALL STEPS · SMART CHOICES · BIG CHANGE</div>
    </AbsoluteFill>
  );
};

// ---------- Sound ----------
const Sfx: React.FC<{at: number; file: string; vol?: number}> = ({at, file, vol = 0.5}) => (
  <Sequence from={at} layout="none"><Audio src={staticFile(file)} volume={vol} /></Sequence>
);

const SoundFx: React.FC = () => {
  const ticks = BEATS.flatMap((b) => [...b.l1, ...b.l2].map((x) => Math.max(b.from, outAt(x.at))));
  return (
    <>
      {ticks.map((t, k) => <Sfx key={`t${k}`} at={t} file="tick.wav" vol={0.22} />)}
      {/* card */}
      <Sfx at={30} file="whoosh.wav" vol={0.3} />
      {[45, outAt(3.2) + 6, outAt(4.56) + 6].map((t) => <Sfx key={`s${t}`} at={t} file="stamp.wav" vol={0.45} />)}
      <Sfx at={45} file="ding.wav" vol={0.15} />
      {/* flower wipe + payoff */}
      <Sfx at={segStart(4) - 7} file="whoosh.wav" vol={0.45} />
      <Sfx at={segStart(5)} file="whoosh.wav" vol={0.25} />
      <Sfx at={outAt(9.7)} file="stamp.wav" vol={0.55} />
      <Sfx at={outAt(9.7)} file="ding.wav" vol={0.3} />
      {/* snap */}
      <Sfx at={outAt(10.8) - 2} file="shutter.wav" vol={0.6} />
      <Sfx at={outAt(11.3)} file="whoosh.wav" vol={0.25} />
      {/* send */}
      <Sfx at={segStart(9) + 4} file="whoosh.wav" vol={0.25} />
      <Sfx at={outAt(16.96)} file="stamp.wav" vol={0.35} />
      <Sfx at={outAt(16.96) + 2} file="whoosh.wav" vol={0.45} />
      <Sfx at={outAt(16.96) + 8} file="ding.wav" vol={0.2} />
      {/* end */}
      <Sfx at={VIDEO_LEN} file="whoosh.wav" vol={0.3} />
      <Sfx at={VIDEO_LEN + 12} file="ding.wav" vol={0.2} />
    </>
  );
};

// ---------- Main ----------
const Scene: React.FC = () => {
  const reveal = useFlowerReveal();
  return (
    <AbsoluteFill style={reveal}>
      <AbsoluteFill style={{backgroundColor: INK}} />
      <Plate dir="fr" style={{filter: 'brightness(0.72) saturate(1.05) contrast(1.05)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, rgba(0,0,0,0) 30%, rgba(23,19,15,0.55) 100%)'}} />
      <BackTitle />
      <Plate dir="cut" style={{filter: 'saturate(1.06) contrast(1.05)'}} />
      <ExpenseCard />
      <DayLine />
      <SendButton />
      <Shutter />
      <FlowerWipeOut />
    </AbsoluteFill>
  );
};

export const Reel: React.FC<{sfx?: boolean}> = ({sfx = true}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: ORANGE}}>
      {f < VIDEO_LEN ? <Scene /> : <EndCard />}
      {SEGS.map((seg, i) => (
        <Sequence key={i} from={segStart(i)} durationInFrames={seg.len} layout="none">
          <Audio src={staticFile('voice.wav')} trimBefore={seg.src0} />
        </Sequence>
      ))}
      {sfx ? <SoundFx /> : null}
    </AbsoluteFill>
  );
};
