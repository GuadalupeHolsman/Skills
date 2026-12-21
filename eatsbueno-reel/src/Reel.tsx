import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing, delayRender, continueRender} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {measureText} from '@remotion/layout-utils';

// ---------- Brand ----------
// Official tokens from eatsbueno.com (colors, Fraunces display, Manrope body).
const ORANGE = '#E8651A';
const CREAM = '#F2EDE3';
const INK = '#1C1815';
const BITTER = 'Fraunces';
const LORA = 'Fraunces';
const DM = 'Manrope';
const FONTS_READY = Promise.all(
  [
    [BITTER, 'Fraunces-900-normal', '900', 'normal'],
    [LORA, 'Fraunces-500-italic', '500', 'italic'],
    [DM, 'Manrope-500-normal', '500', 'normal'],
    [DM, 'Manrope-700-normal', '700', 'normal'],
  ].map(([family, file, weight, style]) => loadFont({family, url: staticFile(`fonts/${file}.woff2`), weight, style})),
);

// ---------- Edit decision list ----------
// One shot per sentence. src0/len in source frames (25 fps), padded ~0.1 s before and
// ~0.15 s after the measured speech so no word is clipped. Frame files: NNNN.png = srcFrame - 12.
// Framing alternates medium / close with a slow push; no punch-zoom on cuts.
type Seg = {src0: number; len: number; s0: number; s1: number};
const SEGS: Seg[] = [
  {src0: 20, len: 108, s0: 1.72, s1: 1.92}, // 0  0.80–5.12  Your company pays for your laptop, your software, and that chair.
  {src0: 132, len: 31, s0: 2.32, s1: 2.42}, // 1  5.28–6.52  What about your lunch?               (close)
  {src0: 166, len: 93, s0: 1.74, s1: 1.96}, // 2  6.64–10.36 EatsBueno gives every employee an AI nutrition coach.
  {src0: 261, len: 66, s0: 2.04, s1: 2.16}, // 3 10.44–13.08 Snap your meal, and see what it does for your day.
  {src0: 330, len: 55, s0: 1.6, s1: 1.7}, //   4 13.20–15.40 No judgment. It's a way of living.     (wider, calmer)
  {src0: 390, len: 62, s0: 2.24, s1: 2.38}, // 5 15.60–18.08 Want it at work? Send this to your HR. (close)
];
const END_LEN = 55;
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
  const {i, local, seg} = locate(f);
  const push = interpolate(local, [0, seg.len], [seg.s0, seg.s1], {easing: Easing.inOut(Easing.sin)});
  const s = push;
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

// ---------- Official EatsBueno mark + wordmark (vectors from eatsbueno.com) ----------
const MARK_RATIO = 288 / 280; // height / width
const WORD_RATIO = 96 / 466;
type Tone = 'cream' | 'orange';
const Mark: React.FC<{size: number; tone?: Tone; style?: React.CSSProperties}> = ({size, tone = 'orange', style}) => (
  <Img src={staticFile(`brand/mark-${tone}.svg`)} style={{width: size, height: size * MARK_RATIO, display: 'block', ...style}} />
);
const Wordmark: React.FC<{width: number; tone?: Tone; style?: React.CSSProperties}> = ({width, tone = 'cream', style}) => (
  <Img src={staticFile(`brand/wordmark-${tone}.svg`)} style={{width, height: width * WORD_RATIO, display: 'block', ...style}} />
);
// Mark inside an orange disc, like the Instagram avatar.
const Badge: React.FC<{size: number; style?: React.CSSProperties}> = ({size, style}) => (
  <div style={{width: size, height: size, borderRadius: '50%', background: ORANGE, display: 'flex', alignItems: 'center', justifyContent: 'center', ...style}}>
    <Mark size={size * 0.72} tone="cream" />
  </div>
);

// ---------- Kinetic title behind her (doubles as on-screen captions) ----------
type K = 'slab' | 'slabO' | 'ital' | 'italO';
type W = {t: string; at: number; k: K; size: number};
type Beat = {from: number; to: number; l1: W[]; l2: W[]; soft?: boolean};
const w = (t: string, at: number, k: K, size: number): W => ({t, at, k, size});

const BEATS: Beat[] = [
  {from: 0, to: segStart(1), l1: [w('YOUR', 0.92, 'slab', 118), w('COMPANY', 1.1, 'slab', 118)], l2: [w('PAYS', 1.4, 'slab', 250), w('for', 1.68, 'italO', 170)]},
  {from: segStart(1), to: segStart(2), l1: [w('WHAT', 5.42, 'slab', 110), w('ABOUT', 5.58, 'slab', 110), w('your', 5.76, 'italO', 110)], l2: [w('LUNCH?', 5.94, 'slab', 230)]},
  {from: segStart(2), to: outAt(8.5), l1: [], l2: [w('gives', 7.32, 'ital', 120), w('every', 7.6, 'ital', 120), w('employee', 8.1, 'italO', 120)]},
  {from: outAt(8.5), to: segStart(3), l1: [w('AN', 8.54, 'slab', 104), w('AI', 8.86, 'slab', 104), w('NUTRITION', 9.26, 'slab', 104)], l2: [w('coach.', 9.66, 'italO', 230)]},
  {from: segStart(3), to: outAt(11.45), l1: [w('SNAP', 10.56, 'slab', 118), w('your', 10.8, 'italO', 118)], l2: [w('MEAL,', 11.02, 'slab', 250)]},
  {from: outAt(11.45), to: segStart(4), l1: [w('and', 11.6, 'ital', 100), w('see', 11.72, 'ital', 100), w('what', 11.92, 'ital', 100), w('it', 12.04, 'ital', 100), w('does', 12.16, 'ital', 100), w('for', 12.3, 'ital', 100)], l2: [w('YOUR', 12.5, 'slab', 200), w('DAY.', 12.64, 'slabO', 200)]},
  {from: segStart(4), to: outAt(14.25), soft: true, l1: [w('NO', 13.36, 'slab', 190)], l2: [w('JUDGMENT.', 13.56, 'slab', 170)]},
  {from: outAt(14.25), to: segStart(5), soft: true, l1: [w("It's", 14.42, 'ital', 130), w('a', 14.58, 'ital', 130), w('way', 14.66, 'ital', 130)], l2: [w('of', 14.78, 'italO', 190), w('living.', 14.92, 'italO', 190)]},
  {from: segStart(5), to: outAt(16.68), l1: [w('WANT', 15.75, 'slab', 118), w('IT', 15.9, 'slab', 118)], l2: [w('at', 16.02, 'italO', 210), w('work?', 16.14, 'italO', 210)]},
  {from: outAt(16.68), to: VIDEO_LEN, l1: [w('SEND', 16.88, 'slab', 118), w('THIS', 17.02, 'slab', 118), w('to', 17.2, 'italO', 118), w('your', 17.4, 'italO', 118)], l2: [w('HR.', 17.5, 'slab', 280)]},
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

// Exact line width (fonts are loaded before anything renders), scaled to fit 960 px.
const MAX_W = 960;
const lineScale = (ws: W[], extra = 0) => {
  const width = ws.reduce((a, x) => {
    const st = styleFor(x.k, x.size);
    return a + measureText({text: x.t, fontFamily: st.fontFamily as string, fontSize: x.size, fontWeight: String(st.fontWeight), letterSpacing: `${st.letterSpacing}px`}).width + x.size * 0.2;
  }, extra);
  return Math.min(1, MAX_W / width);
};

const Word: React.FC<{word: W; from: number; to: number; soft?: boolean; scale?: number}> = ({word: raw, from, to, soft, scale = 1}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const word = {...raw, size: raw.size * scale};
  const at = Math.max(from, outAt(word.at));
  const p = spring({frame: f - at, fps, config: soft ? {damping: 26, stiffness: 110} : {damping: 15, stiffness: 190}});
  const exit = to < VIDEO_LEN ? interpolate(f, [to - 5, to], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)}) : 0;
  return (
    <span
      style={{
        display: 'inline-block',
        lineHeight: 1.08,
        transform: `translateY(${(1 - p) * 0.45 * word.size - exit * 0.25 * word.size}px)`,
        opacity: Math.min(1, p * 1.6) * (1 - exit),
        ...styleFor(word.k, word.size),
      }}
    >
      {word.t}
    </span>
  );
};

// Sits above her head (bottom edge y≈600), never behind it, so no letter is hidden.
const BackTitle: React.FC = () => {
  const f = useCurrentFrame();
  const beat = BEATS.find((b) => f >= b.from && f < b.to);
  if (!beat) return null;
  const isBrand = beat.from === segStart(2);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 600, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center', textShadow: '0 6px 30px rgba(23,19,15,0.35)'}}>
      <div style={{whiteSpace: 'nowrap', display: 'flex', alignItems: 'center'}}>
        {isBrand ? <BrandLockup at={outAt(6.8)} to={beat.to} /> : null}
        {beat.l1.map((x) => <Word key={x.t + x.at} word={x} from={beat.from} to={beat.to} soft={beat.soft} scale={lineScale(beat.l1, isBrand ? 130 : 0)} />)}
      </div>
      <div style={{whiteSpace: 'nowrap', display: 'flex', alignItems: 'flex-end'}}>
        {beat.l2.map((x) => <Word key={x.t + x.at} word={x} from={beat.from} to={beat.to} soft={beat.soft} scale={lineScale(beat.l2)} />)}
      </div>
    </div>
  );
};

const BrandLockup: React.FC<{at: number; to: number}> = ({at, to}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - at, fps, config: {damping: 14, stiffness: 150}});
  const q = spring({frame: f - at - 4, fps, config: {damping: 16, stiffness: 170}});
  const exit = interpolate(f, [to - 5, to], [0, 1], clamp);
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 22, paddingBottom: 18, opacity: 1 - exit}}>
      <Mark size={112} tone="orange" style={{transform: `scale(${p}) rotate(${(1 - p) * -120}deg)`}} />
      <Wordmark width={540} tone="cream" style={{opacity: q, transform: `translateY(${(1 - q) * 40}px)`}} />
    </div>
  );
};

// ---------- Expense card ----------
const Stamp: React.FC<{at: number; label?: string}> = ({at, label = 'COVERED'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < at) return null;
  const p = spring({frame: f - at, fps, config: {damping: 10, stiffness: 260}});
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 10, background: ORANGE, color: CREAM, borderRadius: 999, padding: '8px 20px 8px 14px', fontFamily: DM, fontWeight: 700, fontSize: 30, letterSpacing: 2, transform: `scale(${interpolate(p, [0, 1], [1.8, 1])}) rotate(${interpolate(p, [0, 1], [-14, -4])}deg)`, opacity: Math.min(1, p * 2)}}>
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

const ROWS_AT = [outAt(2.1), outAt(3.2), outAt(4.5), outAt(4.98)];
const STAMPS_AT = [outAt(2.1) + 6, outAt(3.2) + 6, outAt(4.5) + 6];
const LUNCH_COVERED = outAt(9.72);

const ExpenseCard: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN1 = outAt(1.9);
  const OUT1 = segStart(2) - 4; // flower wipe takes over
  const IN2 = outAt(8.5);
  const OUT2 = segStart(3) - 6;
  const first = f >= IN1 && f < OUT1 + 6;
  const second = f >= IN2 && f < OUT2 + 6;
  if (!first && !second) return null;
  const inAt = first ? IN1 : IN2;
  const outAtF = first ? OUT1 : OUT2;
  const p = spring({frame: f - inAt, fps, config: {damping: 16, stiffness: 170}});
  const q = interpolate(f, [outAtF, outAtF + 6], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const focus = first ? interpolate(f, [segStart(1), segStart(1) + 6], [0, 1], clamp) : 0;
  const rowsAt = first ? ROWS_AT : [IN2, IN2, IN2, IN2];
  const stampsAt = first ? STAMPS_AT : [IN2, IN2, IN2];
  return (
    <div style={{position: 'absolute', left: 70, top: 1150, width: 650, background: 'rgba(23,19,15,0.93)', borderRadius: 30, padding: '22px 34px 10px', boxShadow: '0 30px 80px rgba(0,0,0,0.35)', transformOrigin: '30% 100%', transform: `translateY(${(1 - p) * 140 + q * 260 + focus * 150}px) rotate(${interpolate(p, [0, 1], [4, -1.5])}deg) scale(${1 + focus * 0.06})`, opacity: Math.min(1, p * 1.5) * (1 - q)}}>
      <div style={{fontFamily: DM, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: 'rgba(241,237,227,0.6)', paddingBottom: 10}}>COMPANY EXPENSES</div>
      <Row at={rowsAt[0]} stampAt={stampsAt[0]} label="Laptop" dim={focus} />
      <Row at={rowsAt[1]} stampAt={stampsAt[1]} label="Software" dim={focus} />
      <Row at={rowsAt[2]} stampAt={stampsAt[2]} label="Desk chair" dim={focus} />
      <Row at={rowsAt[3]} label="Lunch" lunch focus={focus} stampAt={first ? undefined : LUNCH_COVERED} />
    </div>
  );
};

// ---------- "Your day" line (no invented numbers) ----------
const DayLine: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN = outAt(11.55);
  const OUT = segStart(4) - 5;
  if (f < IN || f > OUT + 5) return null;
  const p = spring({frame: f - IN, fps, config: {damping: 16, stiffness: 170}});
  const q = interpolate(f, [OUT, OUT + 5], [0, 1], clamp);
  const draw = interpolate(f, [IN + 4, OUT - 4], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const W = 560;
  const labels = ['9 AM', '12 PM', '3 PM', '5 PM'];
  const d = `M 0 70 C 80 70, 120 40, 187 40 S 300 38, 373 40 S 480 42, ${W} 38`;
  return (
    <div style={{position: 'absolute', left: 70, top: 1190, width: 650, background: 'rgba(23,19,15,0.93)', borderRadius: 30, padding: '22px 44px 26px', transform: `translateY(${(1 - p) * 140 + q * 200}px) rotate(-1.5deg)`, opacity: Math.min(1, p * 1.5) * (1 - q)}}>
      <div style={{fontFamily: DM, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: 'rgba(241,237,227,0.6)'}}>YOUR DAY</div>
      <svg width={W} height={110} viewBox={`0 0 ${W} 110`} style={{overflow: 'visible', marginTop: 16}}>
        <line x1={0} y1={100} x2={W} y2={100} stroke="rgba(241,237,227,0.18)" strokeWidth={2} />
        <path d={d} stroke={ORANGE} strokeWidth={8} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        <g transform={`translate(${draw * W}, 0)`}>
          <circle cy={draw < 0.05 ? 70 : 40} r={13} fill={CREAM} />
        </g>
        <g transform="translate(187, 40)" opacity={interpolate(draw, [0.3, 0.4], [0, 1], clamp)}>
          <image href={staticFile('brand/mark-orange.svg')} x={-23} y={-74} width={46} height={47} />
        </g>
      </svg>
      <div style={{display: 'flex', justifyContent: 'space-between', width: W, fontFamily: DM, fontWeight: 500, fontSize: 30, color: 'rgba(241,237,227,0.75)', marginTop: 4}}>
        {labels.map((l) => <span key={l}>{l}</span>)}
      </div>
    </div>
  );
};

// ---------- Send to HR ----------
const SEND_PRESS = outAt(16.9);

const SendButton: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN = segStart(5) + 6;
  const PRESS = SEND_PRESS;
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
  const st = segStart(2) - 7;
  if (f < st || f >= segStart(2)) return null;
  const t = interpolate(f, [st, segStart(2) - 1], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const size = interpolate(t, [0, 1], [60, 5200]);
  return <Badge size={size} style={{position: 'absolute', left: 690 - size / 2, top: 1630 - size / 2, transform: `rotate(${t * 120}deg)`}} />;
};

// Reveal: the next shot opens as a growing circle over the orange avatar background.
const useFlowerReveal = (): React.CSSProperties => {
  const f = useCurrentFrame();
  const st = segStart(2);
  if (f < st || f >= st + 11) return {};
  const t = interpolate(f, [st + 1, st + 10], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const r = interpolate(t, [0, 1], [0, 1150]);
  const m = `radial-gradient(circle at 540px 900px, black ${r}px, transparent ${r + 2}px)`;
  return {WebkitMaskImage: m, maskImage: m};
};

const RevealBackdrop: React.FC = () => {
  const f = useCurrentFrame();
  const st = segStart(2);
  if (f < st || f >= st + 11) return null;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <Mark size={760} tone="cream" style={{transform: `rotate(${120 + (f - st) * 4}deg) scale(${1 + (f - st) * 0.03})`}} />
    </AbsoluteFill>
  );
};

const SNAP = outAt(10.78);

const Shutter: React.FC = () => {
  // "Snap": viewfinder corners, then an iris closes and opens with a flash.
  const f = useCurrentFrame();
  const S = SNAP;
  const show = f >= segStart(3) && f < outAt(11.45);
  if (!show) return null;
  const close = interpolate(f, [S - 3, S, S + 1, S + 5], [1, 0, 0, 1], clamp);
  const flash = interpolate(f, [S + 1, S + 2, S + 8], [0, 0.9, 0], clamp);
  const br = interpolate(f, [segStart(3), segStart(3) + 6], [0, 1], clamp) * interpolate(f, [S + 6, outAt(11.45)], [1, 0], clamp);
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
  const a = spring({frame: f, fps, config: {damping: 14, stiffness: 130}});
  const b = spring({frame: f - 6, fps, config: {damping: 16, stiffness: 160}});
  const c = spring({frame: f - 12, fps, config: {damping: 15, stiffness: 160}});
  return (
    <AbsoluteFill style={{backgroundColor: ORANGE, alignItems: 'center', justifyContent: 'center'}}>
      <Mark size={250} tone="cream" style={{transform: `scale(${a}) rotate(${(1 - a) * -150}deg)`}} />
      <Wordmark width={640} tone="cream" style={{marginTop: 46, opacity: b, transform: `translateY(${(1 - b) * 50}px)`}} />
      <div style={{fontFamily: LORA, fontStyle: 'italic', fontWeight: 500, fontSize: 58, color: CREAM, marginTop: 22, opacity: b, transform: `translateY(${(1 - b) * 50}px)`}}>your AI nutrition coach at work</div>
      <div style={{marginTop: 70, background: INK, color: CREAM, borderRadius: 999, padding: '26px 52px', fontFamily: DM, fontWeight: 700, fontSize: 44, transform: `scale(${c})`}}>Send this to your HR</div>
      <div style={{position: 'absolute', bottom: 420, fontFamily: DM, fontWeight: 700, fontSize: 30, letterSpacing: 4, color: 'rgba(28,24,21,0.6)', opacity: c}}>SMALL STEPS · SMART CHOICES · BIG CHANGE</div>
    </AbsoluteFill>
  );
};

// ---------- Sound ----------
const Sfx: React.FC<{at: number; file: string; vol?: number; len?: number}> = ({at, file, vol = 0.5, len = 25}) => (
  <Sequence from={at} durationInFrames={len} layout="none"><Audio src={staticFile(`sfx/${file}.mp3`)} volume={vol} /></Sequence>
);

// Declarative SFX table: frame, sound, volume, and the action it belongs to.
const SoundFx: React.FC = () => (
  <>
    <Sfx at={outAt(1.9)} file="paper-slide" vol={0.35} /> {/* expense card slides in */}
    {STAMPS_AT.map((t, k) => <Sfx key={t} at={t - 2} file="paper-staple" vol={[0.5, 0.42, 0.36][k]} len={18} />)} {/* COVERED stamps */}
    <Sfx at={outAt(5.94)} file="typewriter-hit-soft" vol={0.55} len={14} /> {/* LUNCH? */}
    <Sfx at={segStart(2) - 9} file="whoosh-swirl" vol={0.4} len={30} /> {/* flower wipe */}
    <Sfx at={outAt(8.5)} file="paper-slide" vol={0.3} /> {/* card returns */}
    <Sfx at={LUNCH_COVERED - 2} file="paper-staple" vol={0.6} len={18} /> {/* lunch covered */}
    <Sfx at={LUNCH_COVERED} file="sparkle-touch" vol={0.3} len={40} />
    <Sfx at={SNAP - 2} file="camera-shutter-hard" vol={0.6} len={17} /> {/* snap */}
    <Sfx at={outAt(11.55)} file="paper-slide" vol={0.28} /> {/* day line */}
    <Sfx at={SEND_PRESS - 1} file="switch-tap" vol={0.5} len={12} /> {/* button press */}
    <Sfx at={SEND_PRESS + 2} file="wind-woosh-throw" vol={0.4} len={22} /> {/* plane flies */}
    <Sfx at={VIDEO_LEN} file="transition-soft" vol={0.35} len={30} /> {/* end card */}
  </>
);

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
  const [handle] = React.useState(() => delayRender('fonts'));
  const [ready, setReady] = React.useState(false);
  React.useEffect(() => {
    FONTS_READY.then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  if (!ready) return null;
  return (
    <AbsoluteFill style={{backgroundColor: ORANGE}}>
      <RevealBackdrop />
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
