// The stare: a narrated 5 s dare, 30 s staring at a dot, then the drop of audio/afro.mp3 (one beat = 0.4764 s).
export const FPS = 30;
export const PER = 0.4764;
export const S0 = 129; // stare starts on "Go." (4.3 s)
export const S1 = 1029; // 30 s later: time's up, the drop
export const P = (k: number) => S1 + Math.round(k * PER * FPS); // beats after the drop
export const TOTAL = 1385; // = length of public/mix.wav

export const C = { blue: "#2F3AD0", yellow: "#FCCE21", screen: "#0B0B10", ink: "#16161C" };
export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";
