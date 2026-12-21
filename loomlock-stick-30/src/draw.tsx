// Hand-drawn toolkit: wobbly marker lines that "boil" (redrawn every 4 frames), draw-on reveals,
// and a stick-figure rig (front view) whose joints props can hold on to.
import React from "react";

export const INK = "#1B1B21";
export const PAPER = "#F7F4EC";
export const YELLOW = "#FCCE21";
export const BLUE = "#2F3AD0";
export const GREY = "#B9B5AA";

type P = [number, number];

const rnd = (seed: number, i: number) => {
  const x = Math.sin(seed * 127.1 + i * 311.7) * 43758.5453;
  return x - Math.floor(x);
};
export const boil = (f: number) => Math.floor(f / 4);

/** Polyline with every segment slightly bowed and every vertex nudged: marker on paper. */
export const wobLine = (pts: P[], seed: number, amp = 2.5, closed = false) => {
  const q = pts.map((p, i) => [p[0] + (rnd(seed, i * 2) - 0.5) * amp, p[1] + (rnd(seed, i * 2 + 1) - 0.5) * amp] as P);
  if (closed) q.push(q[0]);
  let d = `M${q[0][0].toFixed(1)},${q[0][1].toFixed(1)}`;
  for (let i = 1; i < q.length; i++) {
    const [ax, ay] = q[i - 1];
    const [bx, by] = q[i];
    const len = Math.hypot(bx - ax, by - ay) || 1;
    const bow = (rnd(seed, 100 + i) - 0.5) * amp * 1.6;
    const mx = (ax + bx) / 2 + (-(by - ay) / len) * bow;
    const my = (ay + by) / 2 + ((bx - ax) / len) * bow;
    d += ` Q${mx.toFixed(1)},${my.toFixed(1)} ${bx.toFixed(1)},${by.toFixed(1)}`;
  }
  return d;
};

/** Closed smooth wobbly loop (circles, blobs). */
export const wobLoop = (cx: number, cy: number, rx: number, ry: number, seed: number, amp = 2.5, n = 18) => {
  const pts: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const j = 1 + (rnd(seed, i) - 0.5) * (amp / Math.max(rx, 8));
    pts.push([cx + Math.cos(a) * rx * j, cy + Math.sin(a) * ry * j]);
  }
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const c1: P = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2: P = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d + "Z";
};

/** A marker stroke; p < 1 draws it on. */
export const Ink: React.FC<{
  d: string;
  w?: number;
  color?: string;
  fill?: string;
  p?: number;
  opacity?: number;
}> = ({ d, w = 8, color = INK, fill = "none", p = 1, opacity = 1 }) =>
  p <= 0 ? null : (
    <path
      d={d}
      fill={p >= 1 ? fill : "none"}
      stroke={color}
      strokeWidth={w}
      strokeLinecap="round"
      strokeLinejoin="round"
      opacity={opacity}
      {...(p < 1 ? { pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - p } : {})}
    />
  );

// ---------------------------------------------------------------- the rig
export type Pose = {
  torso: number; // lean, degrees
  head: number; // tilt
  nod: number; // px the head drops toward the chest (slump)
  lua: number; lfa: number; rua: number; rfa: number; // arms: 0 = straight down, 90 = right, 180 = up
  lth: number; lsh: number; rth: number; rsh: number; // legs
  thigh: number; // thigh length (short = sitting, seen from the front)
};
export const STAND: Pose = { torso: 0, head: 0, nod: 0, lua: -18, lfa: -8, rua: 18, rfa: 8, lth: -9, lsh: -5, rth: 9, rsh: 5, thigh: 115 };
export const pose = (p: Partial<Pose>): Pose => ({ ...STAND, ...p });

const dir = (a: number): P => [Math.sin((a * Math.PI) / 180), Math.cos((a * Math.PI) / 180)];
const add = (p: P, a: number, l: number): P => {
  const [dx, dy] = dir(a);
  return [p[0] + dx * l, p[1] + dy * l];
};

export const rig = (q: Pose) => {
  const hip: P = [0, 0];
  const up = q.torso + 180;
  const neck = add(hip, up, 200);
  const shoulder = add(hip, up, 172);
  const head = add(neck, up + q.head, 70 - q.nod);
  const lElbow = add(shoulder, q.lua, 100);
  const lHand = add(lElbow, q.lfa, 95);
  const rElbow = add(shoulder, q.rua, 100);
  const rHand = add(rElbow, q.rfa, 95);
  const lKnee = add(hip, q.lth, q.thigh);
  const lFoot = add(lKnee, q.lsh, 115);
  const rKnee = add(hip, q.rth, q.thigh);
  const rFoot = add(rKnee, q.rsh, 115);
  return { hip, neck, shoulder, head, lElbow, lHand, rElbow, rHand, lKnee, lFoot, rKnee, rFoot };
};

export type Mood = "smile" | "flat" | "o" | "sad" | "big" | "sheepish";
export type Hair = "sam" | "pony" | "cap" | "none";

/** Stick figure, hip at (x, y). Children are drawn in the figure's own coordinates (use rig() for hands). */
export const Figure: React.FC<{
  x: number;
  y: number;
  s?: number;
  q: Pose;
  mood?: Mood;
  look?: P;
  hair?: Hair;
  f: number;
  seed?: number;
  color?: string;
  glow?: boolean; // face lit by a phone
  children?: React.ReactNode;
  front?: React.ReactNode; // drawn above the body (things held)
}> = ({ x, y, s = 1, q, mood = "smile", look = [0, 0], hair = "sam", f, seed = 1, color = INK, glow = false, children, front }) => {
  const j = rig(q);
  const b = boil(f) * 31 + seed * 7;
  const w = 8.5 / s;
  const [hx, hy] = j.head;
  const ex = look[0] * 9, ey = look[1] * 7;
  const L = (pts: P[], k: number) => <Ink d={wobLine(pts, b + k, 2.2)} w={w} color={color} />;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      {children}
      {glow && <circle cx={hx} cy={hy + 20} r={95} fill={BLUE} opacity={0.16} />}
      {L([j.hip, j.neck], 1)}
      {L([j.shoulder, j.lElbow, j.lHand], 2)}
      {L([j.shoulder, j.rElbow, j.rHand], 3)}
      {L([j.hip, j.lKnee, j.lFoot], 4)}
      {L([j.hip, j.rKnee, j.rFoot], 5)}
      <Ink d={wobLoop(hx, hy, 58, 60, b + 6, 3)} w={w} color={color} fill={PAPER} />
      {hair === "sam" && <Ink d={wobLine([[hx - 14, hy - 58], [hx - 6, hy - 80], [hx + 2, hy - 60], [hx + 12, hy - 84], [hx + 16, hy - 58]], b + 7, 2)} w={w * 0.8} color={color} />}
      {hair === "pony" && <Ink d={wobLine([[hx + 40, hy - 40], [hx + 82, hy - 20], [hx + 70, hy + 30]], b + 8, 3)} w={w} color={color} />}
      {hair === "cap" && (
        <>
          <Ink d={wobLine([[hx - 58, hy - 18], [hx - 50, hy - 52], [hx, hy - 66], [hx + 50, hy - 52], [hx + 58, hy - 18]], b + 9, 2)} w={w} color={color} fill={color} />
          <Ink d={wobLine([[hx + 40, hy - 20], [hx + 98, hy - 16]], b + 10, 2)} w={w * 1.2} color={color} />
        </>
      )}
      <circle cx={hx - 19 + ex} cy={hy - 6 + ey} r={6.5} fill={color} />
      <circle cx={hx + 19 + ex} cy={hy - 6 + ey} r={6.5} fill={color} />
      {mood === "smile" && <Ink d={`M${hx - 20 + ex},${hy + 18 + ey} Q${hx + ex},${hy + 34 + ey} ${hx + 20 + ex},${hy + 18 + ey}`} w={w * 0.8} color={color} />}
      {mood === "big" && <Ink d={`M${hx - 24 + ex},${hy + 14 + ey} Q${hx + ex},${hy + 46 + ey} ${hx + 24 + ex},${hy + 14 + ey} Z`} w={w * 0.8} color={color} fill={color} />}
      {mood === "flat" && <Ink d={wobLine([[hx - 14 + ex, hy + 24 + ey], [hx + 14 + ex, hy + 24 + ey]], b + 11, 1)} w={w * 0.8} color={color} />}
      {mood === "sad" && <Ink d={`M${hx - 18 + ex},${hy + 30 + ey} Q${hx + ex},${hy + 16 + ey} ${hx + 18 + ex},${hy + 30 + ey}`} w={w * 0.8} color={color} />}
      {mood === "o" && <circle cx={hx + ex} cy={hy + 26 + ey} r={9} fill="none" stroke={color} strokeWidth={w * 0.7} />}
      {mood === "sheepish" && <Ink d={wobLine([[hx - 18 + ex, hy + 26 + ey], [hx - 6 + ex, hy + 20 + ey], [hx + 6 + ex, hy + 26 + ey], [hx + 18 + ex, hy + 20 + ey]], b + 12, 1)} w={w * 0.8} color={color} />}
      {front}
    </g>
  );
};

// ---------------------------------------------------------------- props (local coords, p = draw-on progress)
export const Phone: React.FC<{ x: number; y: number; f: number; s?: number; lit?: boolean; rot?: number }> = ({ x, y, f, s = 1, lit = true, rot = 0 }) => {
  const b = boil(f);
  const k = Math.floor(f / 7);
  const cols = [YELLOW, BLUE, "#E86A5B", "#6CC3A0"];
  return (
    <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
      <Ink d={wobLine([[-26, -46], [26, -46], [26, 46], [-26, 46]], b + 40, 1.5, true)} w={7} fill={INK} />
      {lit && <rect x={-18} y={-36} width={36} height={66} rx={4} fill={cols[k % 4]} opacity={0.9} />}
    </g>
  );
};

export const Timer: React.FC<{ x: number; y: number; text: string; f: number; p?: number; hot?: boolean; s?: number }> = ({ x, y, text, f, p = 1, hot = false, s = 1 }) => {
  const b = boil(f);
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <Ink d={wobLoop(0, 0, 150, 62, b + 50, 4)} w={8} fill={hot ? "#E86A5B" : YELLOW} p={p} />
      {p >= 1 && (
        <text x={0} y={20} textAnchor="middle" fontFamily="Space Mono" fontWeight={700} fontSize={58} fill={INK}>
          {text}
        </text>
      )}
    </g>
  );
};

export const fmt = (min: number) => {
  const sec = Math.max(0, Math.min(1800, Math.round(min * 60)));
  return `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;
};

export const Pot: React.FC<{ x: number; y: number; f: number; p?: number }> = ({ x, y, f, p = 1 }) => {
  const b = boil(f);
  return (
    <g transform={`translate(${x},${y})`}>
      <Ink d={wobLine([[-70, -40], [70, -40], [60, 40], [-60, 40]], b + 60, 2, true)} w={8} p={p} fill={PAPER} />
      <Ink d={wobLine([[-70, -40], [-92, -30]], b + 61, 1.5)} w={8} p={p} />
      <Ink d={wobLine([[70, -40], [92, -30]], b + 62, 1.5)} w={8} p={p} />
      {[-30, 0, 30].map((dx, i) => {
        const r = ((f / 18 + i / 3) % 1);
        return <Ink key={i} d={wobLine([[dx, -55 - r * 60], [dx + 10, -75 - r * 60], [dx - 6, -95 - r * 60]], b + 63 + i, 3)} w={5} color={GREY} p={p} opacity={1 - r} />;
      })}
    </g>
  );
};

export const Book: React.FC<{ x: number; y: number; f: number; p?: number }> = ({ x, y, f, p = 1 }) => {
  const b = boil(f);
  const flip = (f / 14) % 1;
  return (
    <g transform={`translate(${x},${y})`}>
      <Ink d={wobLine([[0, -10], [-80, -26], [-80, 50], [0, 66], [80, 50], [80, -26]], b + 70, 2, true)} w={7} p={p} fill="#FFFFFF" />
      <Ink d={wobLine([[0, -10], [0, 66]], b + 71, 1.5)} w={6} p={p} />
      {p >= 1 && <Ink d={wobLine([[0, -10], [80 - flip * 160, -26 - Math.sin(flip * Math.PI) * 30], [80 - flip * 160, 50 - Math.sin(flip * Math.PI) * 30], [0, 66]], b + 72, 1.5)} w={5} fill="#FFFFFF" />}
      {[0, 1, 2].map((i) => (
        <Ink key={i} d={wobLine([[-66, 2 + i * 14], [-14, 10 + i * 14]], b + 73 + i, 1)} w={3} color={GREY} p={p} />
      ))}
    </g>
  );
};

export const Guitar: React.FC<{ f: number; p?: number }> = ({ f, p = 1 }) => {
  const b = boil(f);
  return (
    <g>
      <Ink d={wobLine([[-10, -150], [-215, -235]], b + 80, 2)} w={14} p={p} color="#8A5A2B" />
      <Ink d={wobLoop(10, -110, 70, 52, b + 81, 3)} w={8} p={p} fill={YELLOW} />
      <Ink d={wobLoop(-6, -118, 16, 14, b + 82, 1)} w={6} p={p} fill={INK} />
    </g>
  );
};

export const Heart: React.FC<{ x: number; y: number; s?: number; f: number }> = ({ x, y, s = 1, f }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <Ink d={wobLine([[0, 18], [-22, -2], [-18, -16], [-6, -18], [0, -8], [6, -18], [18, -16], [22, -2]], boil(f) + 90, 1.5, true)} w={6} fill="#E86A5B" color="#E86A5B" />
  </g>
);

export const Notes: React.FC<{ x: number; y: number; f: number }> = ({ x, y, f }) => (
  <g transform={`translate(${x},${y})`}>
    {[0, 1].map((i) => {
      const r = (f / 20 + i / 2) % 1;
      return (
        <g key={i} transform={`translate(${i * 40 - r * 20},${-r * 90})`} opacity={1 - r}>
          <circle cx={0} cy={0} r={10} fill={INK} />
          <Ink d={wobLine([[9, 0], [9, -38], [24, -30]], boil(f) + 95 + i, 1)} w={5} />
        </g>
      );
    })}
  </g>
);
