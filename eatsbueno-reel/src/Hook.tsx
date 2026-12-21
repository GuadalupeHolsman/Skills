import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';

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

const ORANGE = '#E36324';
const CREAM = '#F1EDE3';
const INK = '#17130F';

// Source frames (25 fps). Frame files: fr/NNNN.png where NNNN = srcFrame - 12.
// Pauses between phrases are cut out; each segment is its own camera setup.
type Seg = {src0: number; len: number; s0: number; s1: number; faceY: number};
const SEGS: Seg[] = [
  {src0: 13, len: 53, s0: 1.7, s1: 1.8, faceY: 840}, // "Your company pays for your laptop,"
  {src0: 76, len: 20, s0: 2.05, s1: 2.1, faceY: 820}, // "your software,"
  {src0: 102, len: 33, s0: 1.78, s1: 1.84, faceY: 840}, // "and that chair."
];
export const HOOK_FRAMES = SEGS.reduce((a, s) => a + s.len, 0);
const segStart = (i: number) => SEGS.slice(0, i).reduce((a, s) => a + s.len, 0);

const locate = (f: number) => {
  let start = 0;
  for (let i = 0; i < SEGS.length; i++) {
    if (f < start + SEGS[i].len || i === SEGS.length - 1) return {i, local: f - start, seg: SEGS[i]};
    start += SEGS[i].len;
  }
  throw new Error('unreachable');
};

const pad = (n: number) => String(n).padStart(4, '0');

// Camera: scale around the face (source face ≈ x 540, y 180 in 1080-wide space),
// with a short "punch" settle at the start of every cut.
const useCamera = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {i, local, seg} = locate(f);
  const push = interpolate(local, [0, seg.len], [seg.s0, seg.s1]);
  const punch = i === 0 ? 0 : 1 - spring({frame: local, fps, config: {damping: 18, stiffness: 220}});
  const s = push * (1 + 0.06 * punch);
  const tx = 540 * (1 - s);
  const ty = seg.faceY - 720 * s; // face ≈ y 720 in the 1080×2460 extended plate
  return {s, tx, ty, srcFrame: seg.src0 + local, i};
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

const Word: React.FC<{at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, children, style}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - at, fps, config: {damping: 14, stiffness: 180}});
  return (
    <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: 8}}>
      <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 105}%) rotate(${(1 - p) * 6}deg)`, ...style}}>{children}</span>
    </span>
  );
};

// Giant title that sits BEHIND her (between background plate and cut-out).
const BackTitle: React.FC = () => {
  const {s} = useCamera();
  const parallax = 1 + (s - 1.75) * 0.35;
  return (
    <AbsoluteFill style={{alignItems: 'center', transform: `scale(${parallax})`, transformOrigin: '50% 30%'}}>
      <div style={{position: 'absolute', top: 285, width: '100%', textAlign: 'center', fontFamily: BITTER, fontWeight: 900, color: CREAM, fontSize: 118, letterSpacing: -2, lineHeight: 1}}>
        <Word at={1}>YOUR</Word> <Word at={13}>COMPANY</Word>
      </div>
      <div style={{position: 'absolute', top: 405, width: '100%', textAlign: 'center', color: CREAM, lineHeight: 1}}>
        <Word at={21} style={{fontFamily: BITTER, fontWeight: 900, fontSize: 270, letterSpacing: -6}}>PAYS</Word>
        <Word at={29} style={{fontFamily: LORA, fontStyle: 'italic', fontWeight: 500, fontSize: 170, marginLeft: 18, color: ORANGE}}>for</Word>
      </div>
    </AbsoluteFill>
  );
};

const Check: React.FC<{at: number}> = ({at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - at, fps, config: {damping: 10, stiffness: 260}});
  if (f < at) return null;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 10, background: ORANGE, color: CREAM, borderRadius: 999, padding: '8px 20px 8px 14px', fontFamily: DM, fontWeight: 700, fontSize: 26, letterSpacing: 2, transform: `scale(${interpolate(p, [0, 1], [1.8, 1])}) rotate(${interpolate(p, [0, 1], [-14, -4])}deg)`, opacity: Math.min(1, p * 2)}}>
      <svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" stroke={CREAM} strokeWidth="3.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
      COVERED
    </div>
  );
};

const Row: React.FC<{at: number; stampAt?: number; label: string; empty?: boolean}> = ({at, stampAt, label, empty}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - at, fps, config: {damping: 15, stiffness: 200}});
  if (f < at) return <div style={{height: 80}} />;
  const shake = empty ? Math.sin((f - at) * 1.3) * interpolate(f - at, [4, 16], [7, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  const q = empty ? 0.5 + 0.5 * Math.sin((f - at) / 3) : 0;
  return (
    <div style={{height: 80, display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: `2px ${empty ? 'dashed' : 'solid'} rgba(241,237,227,0.14)`, transform: `translateX(${(1 - p) * -60 + shake}px)`, opacity: p}}>
      <span style={{fontFamily: DM, fontWeight: 500, fontSize: 42, color: empty ? 'rgba(241,237,227,0.55)' : CREAM}}>{label}</span>
      {empty ? (
        <span style={{fontFamily: BITTER, fontWeight: 900, fontSize: 64, color: ORANGE, opacity: 0.55 + 0.45 * q}}>?</span>
      ) : (
        <Check at={stampAt!} />
      )}
    </div>
  );
};

const ExpenseCard: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const IN = 32;
  const p = spring({frame: f - IN, fps, config: {damping: 16, stiffness: 170}});
  if (f < IN) return null;
  return (
    <div style={{position: 'absolute', left: 70, top: 1150, width: 650, background: 'rgba(23,19,15,0.93)', borderRadius: 30, padding: '22px 34px 10px', boxShadow: '0 30px 80px rgba(0,0,0,0.35)', transform: `translateY(${(1 - p) * 140}px) rotate(${interpolate(p, [0, 1], [4, -1.5])}deg)`, opacity: Math.min(1, p * 1.5)}}>
      <div style={{fontFamily: DM, fontWeight: 700, fontSize: 22, letterSpacing: 4, color: 'rgba(241,237,227,0.6)', paddingBottom: 10}}>COMPANY EXPENSES</div>
      <Row at={39} stampAt={45} label="Laptop" />
      <Row at={57} stampAt={63} label="Software" />
      <Row at={85} stampAt={91} label="Desk chair" />
      <Row at={96} label="Lunch" empty />
    </div>
  );
};

const Sfx: React.FC<{at: number; file: string; vol?: number}> = ({at, file, vol = 0.5}) => (
  <Sequence from={at} layout="none"><Audio src={staticFile(file)} volume={vol} /></Sequence>
);

export const Hook: React.FC<{sfx?: boolean}> = ({sfx = true}) => {
  return (
    <AbsoluteFill style={{backgroundColor: INK}}>
      <Plate dir="fr" style={{filter: 'brightness(0.72) saturate(1.05) contrast(1.05)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, rgba(0,0,0,0) 30%, rgba(23,19,15,0.55) 100%)'}} />
      <BackTitle />
      <Plate dir="cut" style={{filter: 'saturate(1.06) contrast(1.05)'}} />
      <ExpenseCard />

      {SEGS.map((seg, i) => (
        <Sequence key={i} from={segStart(i)} durationInFrames={seg.len} layout="none">
          <Audio src={staticFile('voice.wav')} trimBefore={seg.src0} />
        </Sequence>
      ))}
      {sfx ? (
        <>
          <Sfx at={1} file="pop.wav" vol={0.25} />
          <Sfx at={21} file="stamp.wav" vol={0.35} />
          <Sfx at={30} file="whoosh.wav" vol={0.35} />
          {[39, 57, 85].map((t) => <Sfx key={t} at={t} file="pop.wav" vol={0.3} />)}
          {[45, 63, 91].map((t) => <Sfx key={t} at={t} file="stamp.wav" vol={0.45} />)}
          <Sfx at={45} file="ding.wav" vol={0.18} />
          <Sfx at={96} file="pop.wav" vol={0.2} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};
