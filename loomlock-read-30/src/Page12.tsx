import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, SHADOW, W, H, big, clamp, fadeIn, fadeOut, inOut, kick, lerp, mono, out, rnd, win, backOut } from "./lib";
import T from "./timing/bookmark.json";

// "Page 12", photo version. A real bedside table at night: the camera pushes in to the bookmark that never moves,
// nights and mornings flash by (the clock races, notes and a cobweb pile up, the day counter runs to 47),
// the lamp clicks on, the real loomlock key, then the same person reading, and the bookmark at 41.

const w = T.w as number[];
const TM = T as unknown as Record<string, number>;
const cap = (size = 112, color = "white"): React.CSSProperties => ({ ...big(size, color), textAlign: "center", textShadow: "0 6px 40px rgba(0,0,0,0.75)" });

// the vertical photo (768x1376) covers the frame at this scale; the bookmark tab sits here in frame coordinates
const PS = W / 768, PH = 1376 * PS, PY = (H - PH) / 2;
const TAB = { x: 272 * PS, y: 540 * PS + PY };

const LAPSE0 = TM.lapse0, LAPSE1 = TM.lapse1;
const S3 = w[25] - 6;           // "So tonight": the key
const S4 = w[38] - 4;           // "Thirty minutes later": reading
const S5 = w[41];               // "page forty-one!"

// day/night through the lapse: night until "Every morning", one slow morning, then the days strobe faster and faster
const dayness = (f: number) => {
  if (f < w[21] - 4) return 0;
  if (f < w[23]) return lerp(f, w[21] - 4, w[21] + 6, 0, 1, inOut);
  const t = (f - w[23]) / (LAPSE1 - w[23]);
  const cycles = 3 + 9 * t * t;                       // speeds up
  return 0.5 + 0.5 * Math.cos(2 * Math.PI * cycles * t);
};
const dayCount = (f: number) => {
  if (f < w[21]) return 1;
  if (f < w[23]) return 2;
  return Math.min(47, Math.round(2 + 45 * Math.pow(lerp(f, w[23], LAPSE1 - 4, 0, 1, (x) => x), 1.6)));
};

// the bedside photo with everything that lives on it (moves with the camera)
const Table: React.FC<{ f: number; day: number; mess: number; web: number; lamp: number }> = ({ f, day, mess, web, lamp }) => {
  const notes: [number, number, number, string, number][] = [
    [60, 150, -7, "tonight!", w[18]], [262, 112, 6, "tonight!!", w[20] + 4], [34, 860, -4, "TONIGHT.", w[24]],
  ];
  return (
    <div style={{ position: "absolute", left: 0, top: PY, width: W, height: PH }}>
      <Img src={staticFile("photos/night.png")} style={{ position: "absolute", width: W, height: PH,
        filter: `brightness(${(0.35 + 0.65 * lamp) * (1 + 0.25 * day)}) saturate(${1 - 0.3 * day}) hue-rotate(${-12 * day}deg) contrast(${1 - 0.06 * day})` }} />
      {/* morning: cool daylight from the window, the lamp glow gone */}
      <div style={{ position: "absolute", inset: 0, opacity: day, mixBlendMode: "screen",
        background: "radial-gradient(ellipse 70% 55% at 85% 35%, rgba(205,225,255,0.85), rgba(170,195,235,0.35) 55%, rgba(120,140,170,0.15) 100%)" }} />
      <div style={{ position: "absolute", inset: 0, opacity: day * 0.55, mixBlendMode: "multiply",
        background: "radial-gradient(circle at 15% 30%, rgba(60,70,90,1), rgba(255,255,255,0) 45%)" }} />
      {/* dust in the lamp light */}
      <svg width={W} height={PH} style={{ position: "absolute", left: 0, top: 0 }}>
        {Array.from({ length: 46 }, (_, i) => {
          const x = 40 + rnd(i) * 700, y0 = 200 + rnd(i + 50) * 1300;
          const y = y0 - ((f * (0.25 + rnd(i + 9) * 0.5)) % 300);
          const r = 1.2 + rnd(i + 3) * 2.8;
          return <circle key={i} cx={x + Math.sin(f / 30 + i) * 12} cy={y} r={r} fill="#FFE7B0" opacity={(0.15 + 0.5 * rnd(i + 7)) * (0.3 + 0.7 * mess) * (1 - day * 0.7) * lamp} />;
        })}
        {/* the cobweb: from the top of the book to the lamp base, grows strand by strand */}
        {web > 0 && (() => {
          const ax = TAB.x - 70, ay = 830, bx = 60, by = 1290;
          const strands = 9;
          return (
            <g stroke="rgba(255,245,225,0.55)" strokeWidth={1.6} fill="none" strokeLinecap="round">
              {Array.from({ length: strands }, (_, i) => {
                const p = Math.min(1, Math.max(0, web * strands - i));
                const t = i / (strands - 1);
                const mx = ax + (bx - ax) * 0.5 - 40 * t, my = ay + (by - ay) * 0.5 + 60;
                return <path key={i} d={`M ${ax} ${ay + t * 30} Q ${mx} ${my} ${bx + t * 40} ${by - t * 140}`} strokeDasharray={`${1200 * p} 2000`} />;
              })}
              {[0.3, 0.55, 0.8].map((k, i) => web > 0.5 + i * 0.15 && (
                <path key={`r${i}`} d={`M ${ax - (ax - bx) * k * 0.6} ${ay + (by - ay) * k * 0.45} q 40 ${30 + i * 8} 90 ${10 + i * 6}`} />
              ))}
            </g>
          );
        })()}
      </svg>
      {/* sticky notes pile up on the wall */}
      {notes.map(([x, y, rot, txt, at], i) => {
        if (f < at) return null;
        const p = backOut(lerp(f, at, at + 7, 0, 1));
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, width: 200, height: 170, background: "#F8DC5A", transform: `rotate(${rot}deg) scale(${p})`,
            boxShadow: "0 18px 30px rgba(0,0,0,0.45), inset 0 -18px 30px rgba(0,0,0,0.08)", display: "flex", alignItems: "center", justifyContent: "center",
            filter: `brightness(${(0.55 + 0.45 * lamp) * (1 + 0.15 * day)})` }}>
            <div style={{ ...mono(i === 2 ? 40 : 36, C.ink), transform: `rotate(${-rot / 2}deg)` }}>{txt}</div>
          </div>
        );
      })}
    </div>
  );
};

// a horizontal photo shown full height-ish, panning, over a blurred copy of itself
const Wide: React.FC<{ f: number; src: string; a: number; b: number; x0: number; x1: number; s0?: number; s1?: number; ox?: number; oy?: number; children?: React.ReactNode }> = ({ f, src, a, b, x0, x1, s0 = 1, s1 = 1.06, ox = 0.5, oy = 0.5, children }) => {
  const hh = 1306, ww = hh * (1376 / 768);
  const p = lerp(f, a, b, 0, 1, (x) => x);
  const x = x0 + (x1 - x0) * inOut(p);
  const s = s0 * Math.pow(s1 / s0, p);
  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", left: -200, top: -100, width: W + 400, height: H + 200, objectFit: "cover", filter: "blur(40px) brightness(0.45) saturate(1.2)" }} />
      <div style={{ position: "absolute", left: 0, top: (H - hh) / 2, width: W, height: hh, overflow: "hidden", boxShadow: "0 0 120px rgba(0,0,0,0.7)" }}>
        <div style={{ position: "absolute", left: -x, top: 0, width: ww, height: hh, transform: `scale(${s})`, transformOrigin: `${ox * 100}% ${oy * 100}%` }}>
          <Img src={staticFile(src)} style={{ width: ww, height: hh }} />
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Page12: React.FC = () => {
  const f = useCurrentFrame();
  const day = f >= LAPSE0 && f < S3 ? dayness(f) : 0;
  const mess = lerp(f, LAPSE0, LAPSE1, 0, 1, (x) => x);
  const web = f < w[13] ? 0 : f < LAPSE0 ? lerp(f, w[13], w[15] + 14, 0, 0.45) : lerp(f, LAPSE0, LAPSE1, 0.45, 1, (x) => x);
  // "So tonight,": lights out, then the lamp clicks on
  const lamp = f < S3 ? 1 : f < w[26] ? lerp(f, S3, S3 + 8, 1, 0.25) : lerp(f, w[26], w[26] + 3, 0.25, 1, (x) => x);

  // camera over the bedside photo, in log space (constant-rate dolly)
  let s = 1, ox = TAB.x, oy = TAB.y;
  if (f < w[8]) s = Math.pow(1.14, lerp(f, 0, w[8], 0, 1, (x) => x)) + kick(f, w[7], 0.06);
  else if (f < LAPSE0) s = 1.14 * Math.pow(1.5 / 1.14, lerp(f, w[8], LAPSE0, 0, 1, inOut)) + kick(f, w[12], 0.05);
  else if (f < S3) { s = 1.5 * Math.pow(1.02 / 1.5, lerp(f, LAPSE0, LAPSE0 + 14, 0, 1, inOut)); ox = W / 2; oy = H / 2 + 120; }
  else { s = 1.02 * Math.pow(1.1, lerp(f, S3, S4, 0, 1, (x) => x)); ox = W / 2; oy = H / 2; }
  if (win(f, LAPSE0 - 1, LAPSE0 + 14)) { const p = lerp(f, LAPSE0 - 1, LAPSE0 + 14, 0, 1, inOut); ox = TAB.x + (W / 2 - TAB.x) * p; oy = TAB.y + (H / 2 + 120 - TAB.y) * p; }
  const shakeX = win(f, LAPSE0, LAPSE1) ? Math.sin(f * 0.9) * 2 + Math.sin(f * 2.3) * 1.2 : Math.sin(f / 23) * 3;
  const shakeY = Math.cos(f / 29) * 3;

  // whip from the table to the reading photo: both on screen
  const whip = lerp(f, S4 - 5, S4 + 4, 0, 1, inOut);
  const keyBlur = f >= S3 ? lerp(f, S3, S3 + 14, 0, 14) : 0;

  return (
    <AbsoluteFill style={{ background: C.screen, overflow: "hidden" }}>
      <Audio src={staticFile("bookmark/mix.wav")} />

      {f < S4 + 5 && (
        <AbsoluteFill style={{ transform: `translateX(${-whip * W}px)` }}>
          <AbsoluteFill style={{ transform: `translate(${shakeX}px, ${shakeY}px) scale(${s})`, transformOrigin: `${ox}px ${oy}px`, filter: keyBlur ? `blur(${keyBlur}px)` : undefined }}>
            <Table f={f} day={day} mess={mess} web={web} lamp={lamp} />
          </AbsoluteFill>
          {/* vignette */}
          <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%)" }} />
          {f >= S3 && <AbsoluteFill style={{ background: `rgba(11,11,16,${lerp(f, S3, S3 + 14, 0, 0.45)})` }} />}
        </AbsoluteFill>
      )}

      {/* ---------- 1. the hook ---------- */}
      {f < LAPSE0 && (
        <>
          <Center top={190} o={fadeOut(f, w[8] - 6, w[8])}>
            <Kinetic f={f} at={w[0]} text={"this is\n*my book.*"} style={cap(132)} stagger={0.6} dur={6} />
          </Center>
          {f >= w[4] && f < w[8] && (
            <Center top={1460}>
              <div style={{ transform: `scale(${1 + kick(f, w[7], 0.2)})` }}><Kinetic f={f} at={w[4]} text={"page *12.*"} style={cap(150)} mode="slam" stagger={0.6} dur={4} /></div>
            </Center>
          )}
          {f >= w[8] && (
            <Center top={1420} o={fadeOut(f, LAPSE0 - 6, LAPSE0)}>
              <Kinetic f={f} at={w[8]} text={"I've been on *page 12...*"} style={cap(84)} stagger={0.4} dur={6} />
              {f >= w[13] && <Kinetic f={f} at={w[13]} text="for a while." style={{ ...mono(54, "white"), marginTop: 26, textShadow: SHADOW }} mode="wipe" />}
            </Center>
          )}
          {/* the ring on the tab */}
          {win(f, w[6], w[8] + 10) && (
            <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
              {(() => { const p = lerp(f, w[7] - 2, w[7] + 8, 0, 1); const r = 120 + 20 * Math.sin(f / 6);
                return <ellipse cx={TAB.x} cy={TAB.y} rx={r * 1.25} ry={r} fill="none" stroke={C.yellow} strokeWidth={9} strokeDasharray={`${p * 900} 2000`} transform={`rotate(-8 ${TAB.x} ${TAB.y})`} opacity={fadeOut(f, w[8], w[8] + 10)} />; })()}
            </svg>
          )}
        </>
      )}

      {/* ---------- 2. the lapse ---------- */}
      {win(f, LAPSE0, S3) && (
        <>
          <div style={{ position: "absolute", right: 60, top: 150, textAlign: "right", opacity: fadeIn(f, LAPSE0, LAPSE0 + 6) * fadeOut(f, S3 - 6, S3) }}>
            <div style={mono(34, "white", 400)}>day</div>
            <div style={{ ...mono(150, C.yellow), lineHeight: 1, letterSpacing: -6, textShadow: SHADOW, transform: `scale(${1 + kick(f, LAPSE1 - 4, 0.15)})`, transformOrigin: "100% 50%" }}>{dayCount(f)}</div>
          </div>
          <Center top={1380} o={fadeOut(f, w[21] - 3, w[21])}>
            <Kinetic f={f} at={w[16]} text="every night:" style={{ ...mono(52, "white"), textShadow: SHADOW }} mode="wipe" />
            {f >= w[18] && <Kinetic f={f} at={w[18]} text={"\u201Ctonight\nI'll *read.*\u201D"} style={{ ...cap(118), marginTop: 18 }} stagger={0.5} dur={5} />}
          </Center>
          {f >= w[21] && (
            <Center top={1380} o={fadeOut(f, S3 - 6, S3)}>
              <Kinetic f={f} at={w[21]} text="every morning:" style={{ ...mono(52, "white"), textShadow: SHADOW }} mode="wipe" />
              {f >= w[23] && <div style={{ transform: `scale(${1 + kick(f, w[24], 0.15)})` }}><Kinetic f={f} at={w[23]} text={"page *12.*"} style={{ ...cap(150), marginTop: 18 }} mode="slam" stagger={0.6} dur={4} /></div>}
            </Center>
          )}
        </>
      )}

      {/* ---------- 3. the key ---------- */}
      {win(f, S3, S4 + 5) && (
        <AbsoluteFill style={{ transform: `translateX(${-whip * W}px)` }}>
          <Center top={150} o={fadeOut(f, w[31] - 4, w[31] + 2)}>
            <Kinetic f={f} at={w[25]} text="so tonight," style={{ ...mono(56, "white"), textShadow: SHADOW }} mode="wipe" />
            {f >= w[28] && <Kinetic f={f} at={w[28]} text={"I *scan* a key."} style={{ ...cap(124), marginTop: 18 }} mode="slam" stagger={0.5} dur={4} />}
          </Center>
          {f >= w[27] && <KeyScan f={f} at={w[30]} y={1270} />}
          {f >= w[31] && (
            <Center top={150}>
              <Kinetic f={f} at={w[31]} text={"my apps *pause.*"} style={cap(120)} stagger={0.5} dur={5} />
              {f >= w[34] && (
                <div style={{ marginTop: 34, padding: "18px 34px", borderRadius: 60, background: "rgba(11,11,16,0.72)", border: `3px solid ${C.yellow}`, transform: `scale(${backOut(lerp(f, w[34], w[34] + 8, 0, 1))})` }}>
                  <div style={mono(36, "white")}>calls · messages · maps · SOS</div>
                  <div style={{ ...mono(30, C.yellow, 400), textAlign: "center", marginTop: 6 }}>always on</div>
                </div>
              )}
            </Center>
          )}
        </AbsoluteFill>
      )}

      {/* ---------- 4. reading ---------- */}
      {win(f, S4 - 5, S5) && (
        <AbsoluteFill style={{ transform: `translateX(${(1 - whip) * W}px)` }}>
          <Wide f={f} src="photos/reading.png" a={S4} b={S5} x0={560} x1={820} s0={1} s1={1.12} ox={0.5} oy={0.45}>
            {/* page light flickers with every turn during the flip montage */}
            {win(f, TM.flip0, TM.flip1) && (
              <div style={{ position: "absolute", left: 1150, top: 560, width: 700, height: 560, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,240,200,0.55), rgba(255,240,200,0) 70%)",
                opacity: 0.25 + 0.75 * Math.abs(Math.sin((f - TM.flip0) * (0.5 + (f - TM.flip0) * 0.012))) }} />
            )}
          </Wide>
          <Center top={150}>
            <Kinetic f={f} at={w[38]} text={"*30 minutes*\nlater..."} style={cap(110)} stagger={0.5} dur={6} />
          </Center>
          {f >= TM.flip0 - 8 && (() => {
            const sec = Math.floor(30 * 60 * Math.pow(lerp(f, TM.flip0 - 8, TM.flip1 - 2, 0, 1, (x) => x), 1.3));
            return (
              <Center top={1500}>
                <div style={{ ...mono(120, "white"), letterSpacing: -4, textShadow: SHADOW }}>{`${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`}</div>
                <div style={{ width: 640, height: 16, borderRadius: 8, background: "rgba(255,255,255,0.18)", marginTop: 14, overflow: "hidden" }}>
                  <div style={{ width: `${(sec / 1800) * 100}%`, height: "100%", background: C.yellow }} />
                </div>
              </Center>
            );
          })()}
        </AbsoluteFill>
      )}

      {/* ---------- 5. page 41 ---------- */}
      {win(f, S5, T.end + 12) && (
        <AbsoluteFill style={{ transform: `scale(${1 + kick(f, w[42], 0.06)})` }}>
          <Wide f={f} src="photos/p41.png" a={S5} b={T.end + 12} x0={720} x1={780} s0={1.25} s1={1.42} ox={0.52} oy={0.45} />
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            {[0, 6, 12].map((d, i) => { const p = interpolate(f - w[42] - d, [0, 22], [0, 1], clamp); return p > 0 && p < 1 ? <circle key={i} cx={W / 2 + 30} cy={H / 2 - 40} r={90 + 480 * out(p)} fill="none" stroke={C.yellow} strokeWidth={12 * (1 - p)} opacity={1 - p} /> : null; })}
          </svg>
          <Center top={1440}>
            <div style={{ transform: `scale(${1 + kick(f, w[42], 0.2)})` }}><Kinetic f={f} at={w[41]} text={"page *41!*"} style={cap(170)} mode="slam" stagger={0.6} dur={4} /></div>
          </Center>
        </AbsoluteFill>
      )}

      <EndCard f={f} at={T.end} t30={w[45]} scan={w[46]} live={w[49]} />
      <Grain o={0.07} />
    </AbsoluteFill>
  );
};
