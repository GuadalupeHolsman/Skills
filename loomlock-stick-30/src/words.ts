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
  [0, 2], [3, 6], [7, 11], [12, 15], [16, 17], [18, 20], [21, 25], [26, 31], [32, 33], [34, 35], [36, 37],
  [38, 40], [41, 43], [44, 45], [46, 47], [48, 49], [50, 51], [52, 53], [54, 56], [57, 60], [61, 64],
  [65, 67], [68, 72], [73, 75], [76, 77], [78, 79], [80, 82],
];
// Numbers read as digits on screen
export const SHOW: Record<string, string> = { thirty: "30", forty: "40", three: "3", Thirty: "30" };
