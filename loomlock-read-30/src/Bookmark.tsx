import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, OpenBook, SHADOW, Typed, W, big, clamp, fadeIn, fadeOut, inOut, kick, lerp, mono, out, win, backOut } from "./lib";
import T from "./timing/bookmark.json";

// "Page 12". A book on a nightstand whose bookmark never moves while the days go by (mugs pile up, sticky notes
// say "tonight!"). Tonight: scan a key, the apps pause, calls still come through; the book opens, the pages fly,
// and the bookmark lands on page 41. Every caption and change lands on the narrator's word (timing/bookmark.json).

const w = T.w as number[];
const we = T.we as number[];
const NIGHT = "#10142E", DAY = C.blue;

// ---- time of day: 1 = night, 0 = day
const nightAt = (f: number) => {
  if (f < w[16]) return 1;                                        // the first night
  if (f < w[21] - 4) return 1;                                    // "every night: tonight I'll read."
  if (f < w[25]) return 1 - lerp(f, w[21] - 4, w[21] + 4, 0, 1);  // "every morning: page twelve."
  return lerp(f, w[25] - 6, w[25] + 6, 0, 1);                     // "so tonight,"
};
const lampOn = (f: number) => (f < w[16] ? 1 : f < w[21] - 4 ? 1 : f < w[26] ? 0 : 1);
const dayCount = (f: number) => {
  if (f < w[13]) return 1;
  if (f < w[16]) return Math.round(lerp(f, w[13], w[15] + 6, 1, 14));
  if (f < w[25]) return Math.round(lerp(f, w[16], w[24] + 10, 14, 47, inOut));
  return 47;
};

const Window: React.FC<{ f: number; n: number }> = ({ f, n }) => {
  // the moon or the sun crosses the window while a part lasts
  const arc = (a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);
  const p = n > 0.5 ? (f < w[21] ? arc(w[16], w[21]) : arc(w[25], T.flip0)) : arc(w[21], w[25]);
  const bx = 150 + p * 300, by = 300 - Math.sin(p * Math.PI) * 170;
  return (
    <div style={{ position: "absolute", left: 110, top: 640, width: 390, height: 540, borderRadius: 14, background: "#E9E1CF", padding: 22, boxSizing: "border-box", boxShadow: "0 20px 60px rgba(0,0,0,0.35)" }}>
      <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: 6, overflow: "hidden",
        background: `linear-gradient(180deg, rgba(11,14,40,${n}) 0%, rgba(30,36,90,${n}) 100%), linear-gradient(180deg, #9FD8FF 0%, #DDF1FF 100%)` }}>
        {Array.from({ length: 14 }, (_, i) => (
          <div key={i} style={{ position: "absolute", left: (i * 73) % 330, top: (i * 131) % 300, width: 5, height: 5, borderRadius: 3, background: "white", opacity: n * (0.4 + 0.6 * ((Math.sin(f / 9 + i) + 1) / 2)) }} />
        ))}
        <div style={{ position: "absolute", left: bx - 45, top: by - 45, width: 90, height: 90, borderRadius: 45,
          background: n > 0.5 ? "#F6F1E0" : C.yellow, boxShadow: n > 0.5 ? "0 0 40px rgba(255,255,230,0.5)" : "0 0 60px rgba(252,206,33,0.8)" }} />
        {n > 0.5 && <div style={{ position: "absolute", left: bx - 20, top: by - 52, width: 90, height: 90, borderRadius: 45, background: `rgb(${11 + 19 * 0.5},${14 + 22 * 0.5},${40 + 50 * 0.5})` }} />}
        {/* window bars */}
        <div style={{ position: "absolute", left: "50%", top: 0, width: 14, height: "100%", marginLeft: -7, background: "#E9E1CF" }} />
        <div style={{ position: "absolute", top: "50%", left: 0, height: 14, width: "100%", marginTop: -7, background: "#E9E1CF" }} />
      </div>
    </div>
  );
};

const NOTES: [number, string, number, number][] = [[w[18], "tonight!", -8, 0], [w[19], "tonight!!", 6, 1], [w[20], "TONIGHT.", -3, 2]];
const Lamp: React.FC<{ f: number; on: number }> = ({ f, on }) => (
  <>
    {on > 0 && <div style={{ position: "absolute", left: 860 - 520, top: 1030, width: 1040, height: 700, opacity: 0.32 * on,
      background: "radial-gradient(ellipse at 50% 10%, rgba(252,206,33,0.9) 0%, rgba(252,206,33,0.25) 40%, rgba(252,206,33,0) 70%)" }} />}
    <div style={{ position: "absolute", left: 852, top: 1080, width: 16, height: 340, background: "#2a2a35" }} />
    <div style={{ position: "absolute", left: 800, top: 1396, width: 120, height: 26, borderRadius: "14px 14px 4px 4px", background: "#2a2a35" }} />
    <div style={{ position: "absolute", left: 710, top: 930, width: 300, height: 160, background: on > 0.5 ? "#FFE58A" : "#C9BFA6",
      clipPath: "polygon(20% 0, 80% 0, 100% 100%, 0 100%)", boxShadow: "inset 0 -10px 0 rgba(0,0,0,0.12)" }} />
    {NOTES.map(([at, txt, rot, i]) => f >= at && (
      <div key={i} style={{ position: "absolute", left: [740, 880, 800][i], top: [690, 730, 820][i], width: 170, height: 118, background: i === 2 ? C.yellow : "#FFF3A8",
        transform: `rotate(${rot}deg) scale(${backOut(lerp(f, at, at + 7, 0, 1))})`, boxShadow: "0 8px 18px rgba(0,0,0,0.25)", padding: 12, boxSizing: "border-box",
        ...mono(27, C.ink), lineHeight: 1.1, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center" }}>{txt}</div>
    ))}
  </>
);

const Mugs: React.FC<{ f: number }> = ({ f }) => {
  const at = [0, w[22], w[23]];
  return (
    <>
      {at.map((a, i) => f >= a && (
        <div key={i} style={{ position: "absolute", left: 150 + i * 92, top: 1290 + (i ? 10 : 0), transform: `scale(${i ? backOut(lerp(f, a, a + 7, 0, 1)) : 1})`, transformOrigin: "50% 100%" }}>
          <div style={{ width: 96, height: 120, borderRadius: "8px 8px 22px 22px", background: ["#E9E1CF", C.yellow, "#9FD8FF"][i] }} />
          <div style={{ position: "absolute", left: 82, top: 26, width: 40, height: 56, borderRadius: 24, border: `12px solid ${["#E9E1CF", C.yellow, "#9FD8FF"][i]}` }} />
          {i === 0 && nightSteam(f)}
        </div>
      ))}
    </>
  );
};
const nightSteam = (f: number) => (
  <svg width={100} height={110} style={{ position: "absolute", left: 0, top: -110 }}>
    {[24, 48, 72].map((x, i) => (
      <path key={i} d={`M ${x} 100 C ${x - 14} 75, ${x + 14} 55, ${x} 30`} fill="none" stroke="white" strokeWidth={6} strokeLinecap="round"
        opacity={0.35 * (0.5 + 0.5 * Math.sin(f / 7 + i * 2))} transform={`translate(${Math.sin(f / 11 + i) * 4} ${-((f + i * 12) % 30) / 3})`} />
    ))}
  </svg>
);

// the book, standing on the nightstand, cover to camera; the bookmark pokes out of the top with its page number
const Book: React.FC<{ f: number }> = ({ f }) => {
  const tabKick = kick(f, w[7], 0.35) + kick(f, w[12], 0.2) + kick(f, w[24], 0.3);
  const web = lerp(f, w[13], w[15] + 10, 0, 1);
  return (
    <div style={{ position: "absolute", left: 440, top: 920, width: 330, height: 500 }}>
      {/* bookmark */}
      <div style={{ position: "absolute", left: 196, top: -118, width: 74, height: 160, background: C.yellow, borderRadius: "6px 6px 0 0",
        transform: `translateY(${-tabKick * 60}px) rotate(${tabKick * 10}deg)`, transformOrigin: "50% 100%", boxShadow: "0 -4px 14px rgba(0,0,0,0.25)" }}>
        <div style={{ ...mono(38, C.ink), textAlign: "center", marginTop: 14 }}>12</div>
      </div>
      {/* pages edge + cover */}
      <div style={{ position: "absolute", left: 18, top: -6, width: 300, height: 500, background: C.paperDark, borderRadius: 6 }} />
      <div style={{ position: "absolute", inset: 0, background: C.blue, borderRadius: "6px 14px 14px 6px", boxShadow: "0 30px 70px rgba(0,0,0,0.5), inset 18px 0 0 rgba(0,0,0,0.18)" }}>
        <div style={{ position: "absolute", left: 44, right: 26, top: 40, bottom: 40, border: `5px solid ${C.yellow}`, borderRadius: 8 }} />
        <div style={{ position: "absolute", left: 60, top: 96, ...big(50, C.paper), lineHeight: 0.98, letterSpacing: -1 }}>the<br />long<br />summer</div>
        <div style={{ position: "absolute", left: 62, bottom: 74, ...mono(22, C.yellow) }}>a novel</div>
        <svg width={120} height={120} viewBox="0 0 120 120" style={{ position: "absolute", left: 190, top: 300, opacity: 0.9 }}>
          <circle cx={60} cy={60} r={40} fill="none" stroke={C.yellow} strokeWidth={6} />
          <path d="M 20 60 Q 40 45 60 60 T 100 60" fill="none" stroke={C.yellow} strokeWidth={6} />
        </svg>
      </div>
      {/* "for a while": a cobweb grows on the corner */}
      {web > 0 && (
        <svg width={170} height={170} style={{ position: "absolute", left: -18, top: -18 }}>
          {[0, 15, 30, 45, 60, 75, 90].map((a, i) => {
            const r = 160 * web, x = Math.cos((a * Math.PI) / 180) * r, y = Math.sin((a * Math.PI) / 180) * r;
            return <line key={i} x1={8} y1={8} x2={8 + x} y2={8 + y} stroke="white" strokeWidth={2.5} opacity={0.75} />;
          })}
          {[40, 75, 110, 145].map((r, i) => r < 160 * web && (
            <path key={i} d={Array.from({ length: 7 }, (_, k) => { const a = (k * 15 * Math.PI) / 180; return `${k ? "L" : "M"} ${8 + Math.cos(a) * r} ${8 + Math.sin(a) * r}`; }).join(" ")} fill="none" stroke="white" strokeWidth={2} opacity={0.6} />
          ))}
        </svg>
      )}
    </div>
  );
};

const Nightstand: React.FC = () => (
  <>
    <div style={{ position: "absolute", left: 90, top: 1420, width: 900, height: 44, borderRadius: 10, background: "#2a2a35" }} />
    <div style={{ position: "absolute", left: 120, top: 1464, width: 840, height: 520, background: C.ink }} />
    <div style={{ position: "absolute", left: 170, top: 1520, width: 740, height: 230, borderRadius: 10, border: "6px solid #2a2a35" }} />
    <div style={{ position: "absolute", left: 510, top: 1618, width: 60, height: 22, borderRadius: 11, background: "#3a3a46" }} />
  </>
);

const Scene: React.FC<{ f: number }> = ({ f }) => {
  const n = nightAt(f);
  const on = lampOn(f) > 0 ? lerp(f, f < w[16] ? -10 : w[26] - 2, f < w[16] ? -9 : w[26] + 2, 0, 1) : 0;
  // camera: open close on the book, pull back on "I've been on page twelve", push in for the key
  const zIn = f < w[8] ? 1.75 : lerp(f, w[8], w[13] + 6, 1.75, 1, inOut);
  const zKey = lerp(f, w[27] - 6, w[29], 0, 1, inOut) * (1 - lerp(f, we[37] + 4, we[37] + 18, 0, 1, inOut));
  const s = zIn * (1 + 0.12 * zKey);
  const ox = 605, oy = 980;
  const wall = `rgb(${lerpC(NIGHT, DAY, 1 - n).join(",")})`;
  return (
    <AbsoluteFill style={{ background: wall }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: `${ox}px ${oy}px`, transform: `scale(${s})` }}>
        <Window f={f} n={n} />
        <Lamp f={f} on={on} />
        <Nightstand />
        <Mugs f={f} />
        <Book f={f} />
      </div>
      <AbsoluteFill style={{ background: `rgba(5,5,10,${0.55 * zKey})` }} />
    </AbsoluteFill>
  );
};
const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const lerpC = (a: string, b: string, t: number) => hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t));

// ---- captions, on the words
const cap = (size = 118): React.CSSProperties => ({ ...big(size), textAlign: "center", textShadow: SHADOW });
const Captions: React.FC<{ f: number }> = ({ f }) => (
  <>
    {win(f, w[0], w[4]) && <Center top={170}><Kinetic f={f} at={w[0]} text={"this is *my book.*"} style={cap(104)} stagger={0.6} dur={6} /></Center>}
    {win(f, w[4], w[13]) && <Center top={170}><div style={{ display: "flex", alignItems: "baseline", gap: 30 }}><Kinetic f={f} at={w[6]} text={"page"} style={cap(120)} stagger={0.6} dur={6} />
      <div style={{ transform: `scale(${1 + kick(f, w[7], 0.12)})` }}><Kinetic f={f} at={w[7]} text={"*12.*"} mode="slam" style={{ ...cap(200), lineHeight: 0.9 }} stagger={1} dur={4} /></div></div></Center>}
    {win(f, w[13], w[16]) && <Center top={260}><Kinetic f={f} at={w[13]} text={"...for a"} style={cap(110)} stagger={0.8} dur={7} /><Kinetic f={f} at={w[15]} text={"*while.*"} style={cap(150)} mode="pop" stagger={1} dur={6} /></Center>}
    {win(f, w[16], w[21] - 2) && <Center top={230}><Typed f={f} at={w[16]} text="every night:" style={{ ...mono(58, "white"), textShadow: SHADOW }} />
      <div style={{ height: 14 }} /><Kinetic f={f} at={w[18]} text={"\u201Ctonight\nI\u2019ll *read.*\u201D"} style={cap(118)} stagger={0.6} dur={6} /></Center>}
    {win(f, w[21] - 2, w[25] - 2) && <Center top={230}><Typed f={f} at={w[21]} text="every morning:" style={{ ...mono(58, "white"), textShadow: SHADOW }} />
      <div style={{ height: 14 }} /><Kinetic f={f} at={w[23]} text={"page"} style={cap(120)} stagger={0.6} dur={6} />
      <div style={{ transform: `scale(${1 + kick(f, w[24], 0.12)})` }}><Kinetic f={f} at={w[24]} text={"*12.*"} mode="slam" style={{ ...cap(240), lineHeight: 0.9 }} stagger={1} dur={4} /></div></Center>}
    {win(f, w[25] - 2, w[28]) && <Center top={260}><Kinetic f={f} at={w[25]} text={"so *tonight:*"} style={cap(124)} stagger={0.6} dur={6} /></Center>}
    {win(f, w[28], we[37] + 12) && (
      <Center top={230} o={fadeOut(f, we[37] + 2, we[37] + 12)}>
        <Kinetic f={f} at={w[28]} text={"*scan* a key."} style={cap(120)} mode="slam" stagger={0.5} dur={4} />
        {f >= w[31] && <Kinetic f={f} at={w[31]} text={"apps pause."} style={{ ...cap(96), opacity: 0.95, marginTop: 14 }} mode="wipe" />}
      </Center>
    )}
    {win(f, w[34], we[37] + 12) && (
      <Center top={1560} o={fadeOut(f, we[37] + 2, we[37] + 12)}>
        <Typed f={f} at={w[34]} text="calls · messages · maps · SOS" style={{ ...mono(40, C.yellow), textShadow: SHADOW }} speed={2.2} />
        <Typed f={f} at={w[36]} text="always on" style={{ ...mono(40, "white"), textShadow: SHADOW }} speed={1.5} />
      </Center>
    )}
  </>
);

// ---- 30 minutes later: the book opens and the pages fly
const Reading: React.FC<{ f: number }> = ({ f }) => {
  const a = we[37] + 6;
  if (f < a || f >= T.end + 10) return null;
  const inP = lerp(f, a, a + 14, 0, 1, out);
  const nFlips = 14;
  const fp = interpolate(f, [T.flip0, T.flip1], [0, 1], clamp);
  const k = Math.pow(fp, 1.35) * nFlips;                // accelerate
  const flipIdx = Math.min(nFlips, Math.floor(k));
  const page = 12 + flipIdx * 2;
  const flip = fp >= 1 ? 0 : k - flipIdx;
  const landed = f >= w[41];
  const shown = landed ? 41 : f >= T.flip0 ? Math.min(40, 12 + Math.round(fp * 28)) : 12;
  const mins = f < T.flip0 ? 0 : Math.round(fp * 30);
  return (
    <AbsoluteFill style={{ background: NIGHT, opacity: inP }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, rgba(252,206,33,0.22) 0%, rgba(252,206,33,0) 60%)" }} />
      <div style={{ position: "absolute", inset: 0, transform: `scale(${0.7 + 0.3 * inP}) translateY(${(1 - inP) * 80}px)` }}>
        <OpenBook x={W / 2} y={1040} w={1000} page={landed ? 40 : page} flip={landed ? 0 : flip} ribbon />
      </div>
      <Center top={210}>
        {win(f, a, w[41]) && <Kinetic f={f} at={w[38]} text={"30 minutes\n*later...*"} style={cap(112)} stagger={0.5} dur={6} />}
        {landed && <div style={{ transform: `scale(${1 + kick(f, w[42], 0.14)})` }}><Kinetic f={f} at={w[41]} text={"page *41!*"} mode="slam" style={cap(170)} stagger={0.8} dur={4} /></div>}
      </Center>
      <Center top={1610}>
        <div style={{ ...mono(64, landed ? C.yellow : "white"), textShadow: SHADOW, transform: `scale(${1 + kick(f, w[42], 0.25)})` }}>p. {shown}</div>
        <div style={{ ...mono(34, "white"), opacity: 0.6, marginTop: 6 }}>{String(mins).padStart(2, "0")}:00 / 30:00</div>
      </Center>
      {landed && (
        <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          {[0, 6].map((d, i) => { const p = interpolate(f - w[42] - d, [0, 22], [0, 1], clamp); return p > 0 && p < 1 ? <circle key={i} cx={W / 2} cy={1650} r={60 + 260 * out(p)} fill="none" stroke={C.yellow} strokeWidth={10 * (1 - p)} opacity={1 - p} /> : null; })}
        </svg>
      )}
    </AbsoluteFill>
  );
};

export const Bookmark: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: NIGHT }}>
      <Audio src={staticFile("bookmark/mix.wav")} />
      <Scene f={f} />
      {win(f, w[28] - 24, we[37] + 20) && <KeyScan f={f} at={w[30]} y={1120} s={1.05} o={fadeOut(f, we[37] + 4, we[37] + 16)} />}
      <div style={{ position: "absolute", left: 70, top: 110, ...mono(40, C.yellow), opacity: f < we[37] ? 0.9 : 0, textShadow: SHADOW }}>
        day {dayCount(f)}
      </div>
      <Captions f={f} />
      <Reading f={f} />
      <EndCard f={f} at={T.end} t30={w[45]} scan={w[46]} live={w[49]} />
      <Grain />
    </AbsoluteFill>
  );
};
