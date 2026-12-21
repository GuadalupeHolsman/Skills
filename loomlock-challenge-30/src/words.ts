// Word timings of the narration in public/mix.wav (from ElevenLabs alignment + the pauses in audio/build.py).
import data from "../public/words.json";

export const FPS = 30;
export const WORDS: { w: string; s: number; e: number }[] = data.words;
export const TOTAL = Math.round(data.total * FPS);
/** frame where word i starts */
export const fw = (i: number) => Math.round(WORDS[i].s * FPS);
export const fe = (i: number) => Math.round(WORDS[i].e * FPS);

// Caption chunks: [first word, last word]
export const CHUNKS: [number, number][] = [
  [0, 0], [1, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12, 15], [16, 19], [20, 20], [21, 23], [24, 25],
  [26, 28], [29, 32], [33, 34], [35, 38], [39, 40], [41, 42], [43, 49], [50, 50], [51, 52], [53, 56], [57, 57],
  [58, 59], [60, 62], [63, 67], [68, 69], [70, 70], [71, 73], [74, 76], [77, 81], [82, 83], [84, 86], [87, 88], [89, 96],
];
// Numbers read as digits on screen
export const SHOW: Record<string, string> = { Thirty: "30", three: "3", five: "5", nine: "9", fourteen: "14", twenty: "20", "twenty-nine": "29", ten: "10" };
export const SHOWI: Record<number, string> = { 4: "30", 6: "1", 27: "1:", 85: "1", 74: "1", 87: "30" };
