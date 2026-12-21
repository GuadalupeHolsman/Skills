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
  [0, 2], [3, 8], [9, 10], [11, 13], [14, 15], [16, 19], [20, 24], [25, 29], [30, 32], [33, 39], [40, 42],
  [43, 45], [46, 51], [52, 55], [56, 57], [58, 58], [59, 60], [61, 64], [65, 68], [69, 69], [70, 72],
  [73, 74], [75, 76], [77, 77], [78, 79], [80, 82], [83, 85],
];
// Numbers read as digits on screen
export const SHOW: Record<string, string> = { thirty: "30", Thirty: "30", three: "3", Three: "3", Ten: "10" };
