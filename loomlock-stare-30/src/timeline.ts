// The stare: a narrated dare, 30 s staring at a dot, then the drop of audio/afro.mp3 (one beat = 0.4764 s).
export const FPS = 30;
export const PER = 0.4764;
// Frames measured from the narration take by audio/edit.py (src/timing.json)
import timing from "./timing.json";
export const TM = timing;
export const S0 = timing.S0; // the stare starts on "Go."
export const S1 = timing.S1; // 30 s later: time's up, the drop
export const TOTAL = timing.total; // = length of public/mix.wav
export const P = (k: number) => S1 + Math.round(k * PER * FPS); // beats after the drop

export const C = { blue: "#2F3AD0", yellow: "#FCCE21", screen: "#0B0B10", ink: "#16161C" };
export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";
