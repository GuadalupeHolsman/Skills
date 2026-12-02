#!/usr/bin/env python3
"""Render the shared editor's timeline (edit/main JSON from the artifact db) to one MP4.

Usage: python3 render_timeline.py <edit_main.json> <out.mp4> [--no-text]
Clip files are resolved by each library entry's "file" path, relative to this folder.
Text is burned in only as a preview aid; the final text goes in CapCut.
"""
import json, subprocess, sys, tempfile, pathlib

HERE = pathlib.Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def main(src, out, burn_text=True):
    doc = json.loads(pathlib.Path(src).read_text())
    doc = doc.get("data", doc)
    lib = {l["id"]: l for l in doc["library"]}
    tmp = pathlib.Path(tempfile.mkdtemp())
    parts = []
    for i, c in enumerate(doc["timeline"]):
        L = lib[c["lib"]]
        sp = float(c.get("speed") or 1)
        vf = [f"setpts=(PTS-STARTPTS)/{sp}", "scale=1080:1920", "fps=24"]
        text = (c.get("text") or "").strip()
        if burn_text and text:
            tf = tmp / f"t{i}.txt"; tf.write_text(text)
            vf.append(f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=64:fontcolor=white:"
                      "borderw=4:bordercolor=black@0.6:line_spacing=12:x=(w-text_w)/2:y=h*0.11")
        p = tmp / f"p{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["in"]), "-i", str(HERE / L["file"]),
                        "-t", str(c["out"] - c["in"]), "-vf", ",".join(vf), "-an",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(p)], check=True)
        parts.append(p)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", out], check=True)
    print("rendered", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--no-text" not in sys.argv)
