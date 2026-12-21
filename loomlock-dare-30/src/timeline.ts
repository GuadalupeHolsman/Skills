// The dare: 28 beats of audio/afro.mp3 (126 BPM, one beat = 0.4764 s) + a 1.4 s ring-out.
export const FPS = 30;
export const PER = 0.4764;
export const fr = (beats: number) => Math.round(beats * PER * FPS);
export const TOTAL = 442; // = length of public/mix.wav

export const C = {
  blue: "#2F3AD0",
  yellow: "#FCCE21",
  screen: "#0B0B10",
  ink: "#16161C",
};
export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";

// Section beats
export const T = {
  minutes: 2, // "do 30 minutes of ONE thing."
  list: 4, // one dare per beat
  whole: 12, // the build: "for 30 whole minutes?"
  rules: 14,
  prove: 16, // the drop
  run: 17, // the clock races over half-beat cuts
  done: 21, // 30:00
  tag: 22,
  end: 25,
  scan: 26.5,
};
