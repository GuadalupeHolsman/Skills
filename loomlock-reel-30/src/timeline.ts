// 120 BPM, 30 fps -> 15 frames per beat. Everything is timed in beats.
export const FPS = 30;
export const FPB = 15;
export const b = (beats: number) => Math.round(beats * FPB);
export const TOTAL = b(44) + 9; // 22 s + a few frames of tail

export const C = {
  blue: "#2F3AD0",
  blueDeep: "#1E269C",
  yellow: "#FCCE21",
  screen: "#0B0B10",
  ink: "#16161C",
  paper: "#EFEBE3",
  text: "#EDEAE3",
  lilac: "#878ee5",
  sky: "#9fd8ff",
};

export const DISPLAY = "Montserrat, sans-serif";
export const MONO = "'Space Mono', monospace";

// Montage: clip, start beat, end beat, trim (s into the source), label
export type Shot = { clip: string; from: number; to: number; trim: number; label?: string[] };

export const SHOTS: Shot[] = [
  { clip: "pasta", from: 0, to: 6, trim: 0.3 },
  { clip: "call", from: 6, to: 8, trim: 1.5, label: ["call your", "grandma"] },
  { clip: "book", from: 8, to: 10, trim: 1.0, label: ["read", "40 pages"] },
  { clip: "run", from: 10, to: 12, trim: 1.0, label: ["run", "5k"] },
  { clip: "guitar", from: 12, to: 14, trim: 2.0, label: ["learn", "3 chords"] },
  { clip: "dog", from: 14, to: 16, trim: 2.0, label: ["walk", "the dog"] },
  { clip: "cards", from: 16, to: 18, trim: 4.5, label: ["win at", "cards"] },
  { clip: "dance", from: 18, to: 20, trim: 2.0, label: ["dance", "badly"] },
  { clip: "sunset", from: 20, to: 22, trim: 2.0, label: ["watch", "the waves"] },
  { clip: "swim", from: 22, to: 22.5, trim: 6.0, label: ["swim"] },
  { clip: "bake", from: 22.5, to: 23, trim: 4.0, label: ["bake"] },
  { clip: "plant", from: 23, to: 23.5, trim: 5.0, label: ["plant"] },
  { clip: "skate", from: 23.5, to: 24, trim: 1.0, label: ["skate"] },
  { clip: "hug", from: 24, to: 24.5, trim: 3.0, label: ["hug"] },
  { clip: "draw", from: 24.5, to: 25, trim: 3.0, label: ["draw"] },
];

export const T = {
  hookEnd: 3,
  cookIn: 3,
  cookOpen: 4.5,
  burst: 22,
  twist: 25,
  wait: 27.5,
  exactly: 30,
  product: 33,
  contact: 35,
  end: 38,
  logo: 41,
  loop: 43,
};
