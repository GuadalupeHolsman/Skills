import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, SHADOW, W, H, big, clamp, fadeIn, fadeOut, inOut, kick, lerp, mono, out, win } from "./lib";
import T from "./timing/v3/page12.json";

// "Page 12" v3. One real nightstand, one locked shot: the book lies where it was left, the bookmark on 12.
// Nights and mornings strobe past, the dust and the mugs pile up, the bookmark never moves. A key, thirty minutes
// of reading, and the same shot again with the bookmark on 41.

const w = T.w as number[];
const END = (T as unknown as Record<string, number>).end;
const S = W / 1152;                                   // the 1152x2048 photos fill the frame exactly
const TAB12 = { x: 865 * S, y: 1515 * S }, TAB41 = { x: 820 * S, y: 1572 * S };
const L0 = w[7], L1 = w[13];                          // the lapse: "Every night..." to "still"
const S3 = w[15] - 4, S4 = w[21] - 4, S5 = w[24] - 2;
const cap = (size = 112, color = "white"): React.CSSProperties => ({ ...big(size, color), textAlign: "center", textShadow: "0 6px 40px rgba(0,0,0,0.8)" });
const ph = (src: string, o = 1, filter?: string) => (
  <Img src={staticFile(`photos/v3/${src}`)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o, filter }} />
);

// day (1) or night (0) during the lapse: half-days shrink from 26 frames to 3, so the strobe speeds up
const halves = (() => { const out: number[] = []; let t = L0, d = 26; while (t < L1) { out.push(t); t += d; d = Math.max(3, d * 0.8); } return out; })();
const isDay = (f: number) => { if (f < L0 || f >= L1) return 0; let k = 0; for (const h of halves) if (f >= h) k++; return (k % 2 === 0) ? 1 : 0; };
const dayCount = (f: number) => Math.max(1, Math.min(47, Math.round(1 + 46 * Math.pow(lerp(f, L0, L1, 0, 1, (x) => x), 1.5))));

const Ring: React.FC<{ f: number; at: number; x: number; y: number; until: number }> = ({ f, at, x, y, until }) => {
  if (!win(f, at - 2, until + 10)) return null;
  const p = lerp(f, at - 2, at + 9, 0, 1); const r = 110 + 10 * Math.sin(f / 6);
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
      <ellipse cx={x} cy={y} rx={r * 1.35} ry={r * 0.8} fill="none" stroke={C.yellow} strokeWidth={9} strokeDasharray={`${p * 900} 2000`} transform={`rotate(-6 ${x} ${y})`} opacity={fadeOut(f, until, until + 10)} />
    </svg>
  );
};

export const Page12v3: React.FC = () => {
  const f = useCurrentFrame();
  const mess = lerp(f, L0 + 20, L1 - 10, 0, 1, (x) => x);   // the dusty night photo takes over
  const day = isDay(f);

  // the camera: one slow push toward the bookmark, a jolt on "forty-seven" and on "twelve"
  const push = f < S3 ? Math.pow(1.22, lerp(f, 0, S3, 0, 1, (x) => x)) : 1.22;
  const s = push + kick(f, w[5], 0.04) + kick(f, w[14], 0.04);
  const drift = `translate(${Math.sin(f / 23) * 3}px, ${Math.cos(f / 29) * 3}px)`;
  const keyBlur = f >= S3 ? lerp(f, S3, S3 + 12, 0, 16) : 0;
  const whip = lerp(f, S4 - 5, S4 + 4, 0, 1, inOut);

  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Audio src={staticFile("v3/page12/mix.wav")} />

      {/* ---------- the nightstand, days 1 to 47 ---------- */}
      {f < S4 + 5 && (
        <AbsoluteFill style={{ transform: `translateX(${-whip * W}px)` }}>
          <AbsoluteFill style={{ transform: `${drift} scale(${s})`, transformOrigin: `${TAB12.x}px ${TAB12.y}px`, filter: keyBlur ? `blur(${keyBlur}px) brightness(${1 - keyBlur / 40})` : undefined }}>
            {ph("flat_night.jpg")}
            {ph("flat_dusty.jpg", mess)}
            {day > 0 && ph("flat_morning.jpg", 1 - mess)}
            {day > 0 && ph("flat_dusty.jpg", mess, "brightness(1.35) saturate(0.55) hue-rotate(-18deg) contrast(0.92)")}
          </AbsoluteFill>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 75%, rgba(0,0,0,0.35) 100%)" }} />
          <Ring f={f} at={w[1]} until={L0 - 6} x={TAB12.x} y={TAB12.y} />
          <Ring f={f} at={w[13]} until={S3} x={TAB12.x} y={TAB12.y} />
        </AbsoluteFill>
      )}

      {/* hook (the cover frame): one sentence, readable with the sound off */}
      {f < L0 && (
        <Center top={170} o={fadeOut(f, L0 - 5, L0)}>
          <Kinetic f={f} at={w[0]} text={"my bookmark\nhasn't moved in"} style={cap(92)} stagger={0.4} dur={6} />
          {f >= w[5] && <div style={{ transform: `scale(${1 + kick(f, w[5], 0.18)})` }}><Kinetic f={f} at={w[5]} text={"*47 days.*"} style={{ ...cap(170), marginTop: 10 }} mode="slam" stagger={0.6} dur={4} /></div>}
        </Center>
      )}

      {/* the lapse */}
      {win(f, L0, S3) && (
        <>
          <div style={{ position: "absolute", right: 54, top: 560, padding: "16px 28px", borderRadius: 22, background: "rgba(11,11,16,0.6)", textAlign: "right", opacity: fadeIn(f, L0, L0 + 6) * fadeOut(f, S3 - 6, S3) }}>
            <div style={mono(32, "white", 400)}>day</div>
            <div style={{ ...mono(130, C.yellow), lineHeight: 1, letterSpacing: -6, transform: `scale(${1 + kick(f, L1, 0.15)})`, transformOrigin: "100% 50%" }}>{dayCount(f)}</div>
          </div>
          <Center top={170} o={fadeOut(f, w[11] - 3, w[11])}>
            <Kinetic f={f} at={L0} text="every night:" style={{ ...mono(54, "white"), textShadow: SHADOW }} mode="wipe" />
            {f >= w[10] && <Kinetic f={f} at={w[10]} text={"\u201C*tonight.*\u201D"} style={{ ...cap(150), marginTop: 14 }} mode="slam" stagger={0.6} dur={4} />}
          </Center>
          {f >= w[11] && (
            <Center top={170} o={fadeOut(f, S3 - 5, S3)}>
              <Kinetic f={f} at={w[11]} text="every morning:" style={{ ...mono(54, "white"), textShadow: SHADOW }} mode="wipe" />
              {f >= w[13] && <div style={{ transform: `scale(${1 + kick(f, w[14], 0.16)})` }}><Kinetic f={f} at={w[13]} text={"still *12.*"} style={{ ...cap(150), marginTop: 14 }} mode="slam" stagger={0.6} dur={4} /></div>}
            </Center>
          )}
        </>
      )}

      {/* ---------- the key ---------- */}
      {win(f, S3, S4 + 5) && (
        <AbsoluteFill style={{ transform: `translateX(${-whip * W}px)` }}>
          <Center top={170}>
            <Kinetic f={f} at={w[15]} text="so tonight," style={{ ...mono(56, "white"), textShadow: SHADOW }} mode="wipe" />
            {f >= w[18] && <Kinetic f={f} at={w[18]} text={"*scan* a key."} style={{ ...cap(128), marginTop: 16 }} mode="slam" stagger={0.5} dur={4} />}
            {f >= w[20] + 4 && <Kinetic f={f} at={w[20] + 4} text="apps pause." style={{ ...mono(56, C.yellow), marginTop: 24, textShadow: SHADOW }} mode="wipe" />}
          </Center>
          <KeyScan f={f} at={w[20]} y={1230} />
        </AbsoluteFill>
      )}

      {/* ---------- thirty minutes of reading ---------- */}
      {win(f, S4 - 5, S5 + 1) && (
        <AbsoluteFill style={{ transform: `translateX(${(1 - whip) * W}px)`, background: C.screen }}>
          {(() => { const hh = 1306, ww = hh * (1376 / 768); const p = lerp(f, S4, S5, 0, 1, (x) => x);
            return (
              <>
                <Img src={staticFile("photos/reading.png")} style={{ position: "absolute", left: -200, top: -100, width: W + 400, height: H + 200, objectFit: "cover", filter: "blur(40px) brightness(0.45)" }} />
                <div style={{ position: "absolute", left: 0, top: (H - hh) / 2, width: W, height: hh, overflow: "hidden" }}>
                  <Img src={staticFile("photos/reading.png")} style={{ position: "absolute", left: -(560 + 220 * inOut(p)), top: 0, width: ww, height: hh, transform: `scale(${Math.pow(1.1, p)})` }} />
                </div>
              </>
            ); })()}
          <Center top={70}>
            <Kinetic f={f} at={w[21]} text={"*30 minutes*\nlater..."} style={cap(104)} stagger={0.5} dur={5} />
          </Center>
          {(() => { const sec = Math.floor(1800 * Math.pow(lerp(f, w[21], S5 - 6, 0, 1, (x) => x), 1.2));
            return (
              <Center top={1560}>
                <div style={{ ...mono(116, "white"), letterSpacing: -4, textShadow: SHADOW }}>{`${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`}</div>
                <div style={{ width: 620, height: 16, borderRadius: 8, background: "rgba(255,255,255,0.2)", marginTop: 12, overflow: "hidden" }}>
                  <div style={{ width: `${(sec / 1800) * 100}%`, height: "100%", background: C.yellow }} />
                </div>
              </Center>
            ); })()}
        </AbsoluteFill>
      )}

      {/* ---------- the same shot, page 41 ---------- */}
      {win(f, S5, END + 10) && (
        <AbsoluteFill>
          <AbsoluteFill style={{ transform: `scale(${Math.pow(1.16, lerp(f, S5, END, 0, 1, (x) => x)) + kick(f, w[25], 0.05)})`, transformOrigin: `${TAB41.x}px ${TAB41.y}px` }}>
            {ph("flat_41.jpg")}
          </AbsoluteFill>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 30%)" }} />
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            {[0, 6, 12].map((d, i) => { const p = interpolate(f - w[25] - d, [0, 22], [0, 1], clamp); return p > 0 && p < 1 ? <circle key={i} cx={TAB41.x} cy={TAB41.y} r={60 + 420 * out(p)} fill="none" stroke={C.yellow} strokeWidth={12 * (1 - p)} opacity={1 - p} /> : null; })}
          </svg>
          <Ring f={f} at={w[24]} until={END} x={TAB41.x} y={TAB41.y} />
          <Center top={190}>
            <div style={{ transform: `scale(${1 + kick(f, w[25], 0.2)})` }}><Kinetic f={f} at={w[24]} text={"page *41.*"} style={cap(180)} mode="slam" stagger={0.6} dur={4} /></div>
          </Center>
        </AbsoluteFill>
      )}

      <EndCard f={f} at={END} t30={w[28]} scan={w[28] + 14} live={w[29]} />
      <Grain o={0.06} />
    </AbsoluteFill>
  );
};
