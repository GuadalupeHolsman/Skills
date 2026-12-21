// The reel runs on the measured grid of audio/afro.mp3: 126 BPM, one beat = 0.4764 s.
// Reel beat 0 is a kick; every cut and every word lands on a beat (or a half / quarter beat).
import plan from "./plan.json";

export const FPS = 30;
export const PER = 0.4764;
export const fr = (beats: number) => Math.round(beats * PER * FPS);
export const TOTAL = 671; // = length of public/mix.wav

export const C = {
  blue: "#2F3AD0",
  yellow: "#FCCE21",
  screen: "#0B0B10",
  ink: "#16161C",
};
export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";

export type Shot = {
  clip: string;
  from: number;
  to: number;
  f0: number;
  f1: number;
  rate: number;
  startFrom: number;
  label: string[] | null;
};
export const SHOTS: Shot[] = plan.shots as Shot[];

// Section beats
export const T = {
  cook: 4,
  cookOpen: 5,
  burst: 18,
  clockHero: 22,
  twist: 24,
  spin: 26,
  wait: 28,
  exactly: 30,
  product: 32,
  contact: 34,
  end: 36,
  logo: 40,
  loop: 42,
  final: 44,
};

// Beats that carry a kick the picture should bounce on
export const kickBeats: number[] = [
  ...Array.from({ length: 24 }, (_, i) => i),
  ...Array.from({ length: 13 }, (_, i) => 32 + i),
];
