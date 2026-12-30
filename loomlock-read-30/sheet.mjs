// Contact sheet: bundle once, render stills at given frames, tile them.
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { execSync } from "child_process";
import fs from "fs";
const frames = process.argv[2].split(",").map(Number);
const outDir = process.argv[3] || "out/sheet";
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: "src/index.ts" });
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const comp = await selectComposition({ serveUrl, id: process.argv[4] || "Bookmark", browserExecutable });
const files = [];
for (const fr of frames) {
  const f = `${outDir}/f${String(fr).padStart(4, "0")}.png`;
  await renderStill({ composition: comp, serveUrl, output: f, frame: fr, browserExecutable, scale: 0.5 });
  files.push(f);
}
const cols = Math.min(files.length, 6);
execSync(`ffmpeg -v error -y ${files.map((f) => `-i ${f}`).join(" ")} -filter_complex "${files.map((_, i) => `[${i}]drawtext=text='${frames[i]}':fontcolor=red:fontsize=36:x=10:y=10[v${i}]`).join(";")};${files.map((_, i) => `[v${i}]`).join("")}xstack=inputs=${files.length}:layout=${files.map((_, i) => `${(i % cols) ? Array.from({length: i % cols}, () => "w0").join("+") : 0}_${Math.floor(i / cols) ? Array.from({length: Math.floor(i / cols)}, () => "h0").join("+") : 0}`).join("|")}:fill=black" ${outDir}/sheet.png`);
console.log("ok", `${outDir}/sheet.png`);
