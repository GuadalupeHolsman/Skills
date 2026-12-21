// v3: the reel runs on the measured grid of audio/afro.mp3 (126 BPM, one beat = 0.4764 s).
// Cuts follow the bars; only four moments are hit hard: the open, the break, the drop ("Exactly.") and the end card.
import plan from "./plan.json";

export const FPS = 30;
export const PER = 0.4764;
export const fr = (beats: number) => Math.round(beats * PER * FPS);
export const TOTAL = 699; // = length of public/mix.wav (46 beats + 1.4 s ring-out)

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
  small: string;
  big: string;
};
export const SHOTS: Shot[] = plan.shots as Shot[];

// Section beats
export const T = {
  montage: 4,
  burst: 18,
  twist: 22, // the track's break: one held shot, no hits
  twist2: 26, // the build into the drop
  exactly: 30, // the drop
  product: 32,
  contact: 34,
  live: 36,
  end: 40,
  logo: 42,
  final: 46,
};
