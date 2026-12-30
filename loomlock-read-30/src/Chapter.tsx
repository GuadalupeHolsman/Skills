import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, Center, EndCard, Grain, Kinetic, KeyScan, OpenBook, SHADOW, Typed, W, big, clamp, fadeOut, inOut, kick, lerp, mono, out, win, backOut } from "./lib";
import T from "./timing/chapter.json";

// "I bet you can't read one chapter in 30 minutes." The dare over the build, the rules, the key; "Go." on the drop,
// then 16 beats of the 30 minutes: a page turns on every beat, the clock races from 30:00, the chapter bar fills and
// the reader's thoughts pop up. "Done! Six minutes to spare."

const w = T.w as number[];
const TM = T as unknown as Record<string, number>;
const N = 16;
const beat = (k: number) => TM[`b${k}`];
const BEAT = (beat(N) - beat(0)) / N;
const cap = (size = 118): React.CSSProperties => ({ ...big(size), textAlign: "center", textShadow: SHADOW });

// the clock: 30:00 at "Go", 06:00 on "Done!" (24 minutes in 16 beats), jumping on each beat with a quick roll
const clockAt = (f: number) => {
  if (f < T.drop) return 30 * 60;
  if (f >= T.done) return 6 * 60;
  const k = (f - T.drop) / BEAT - 1;          // holds 30:00 on "Go." for a beat
  if (k < 0) return 30 * 60;
  const step = Math.floor(k), frac = Math.min(1, (k - step) * 3);
  return 30 * 60 - Math.min(N - 1, step + out(frac)) * 96;
};
const fmt = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const THOUGHTS: [number, string, number][] = [[1, "okay. hooked.", -4], [4, "wait. WHAT.", 5], [7, "no way.", -6], [10, "one more page.", 4], [13, "last pages...", -3]];

const Ring: React.FC<{ f: number }> = ({ f }) => {
  // the 30 minutes as a ring behind the type: fills on "thirty minutes", empties as the clock runs
  const fill = f < T.drop ? lerp(f, w[8], w[9] + 8, 0, 1, inOut) : clockAt(f) / 1800;
  const r = 380, circ = 2 * Math.PI * r;
  return (
    <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <circle cx={W / 2} cy={f < T.drop ? 1180 : 560} r={r} fill="none" stroke="#1E1E28" strokeWidth={34} />
      <circle cx={W / 2} cy={f < T.drop ? 1180 : 560} r={r} fill="none" stroke={C.yellow} strokeWidth={34} strokeLinecap="round"
        strokeDasharray={`${circ * fill} ${circ}`} transform={`rotate(-90 ${W / 2} ${f < T.drop ? 1180 : 560})`} opacity={f < T.drop && fill > 0.01 ? 0.9 : 0} />
      <text x={W / 2} y={1180 + 52} textAnchor="middle" fill={fill > 0.5 ? C.yellow : "white"} style={{ fontFamily: "'Space Mono', monospace", fontWeight: 700, fontSize: 150, letterSpacing: -4 }}
        opacity={win(f, w[15] - 2, T.drop) ? 0 : 1}>30:00</text>
    </svg>
  );
};

const Dare: React.FC<{ f: number }> = ({ f }) => {
  if (f >= T.drop) return null;
  return (
    <>
      {win(f, 0, w[10] - 2) && (
        <Center top={200} o={fadeOut(f, w[10] - 8, w[10] - 2)}>
          <Kinetic f={f} at={w[0]} text="I bet you" style={cap(120)} stagger={0.5} dur={5} />
          <div style={{ transform: `scale(${1 + kick(f, w[3], 0.1)})` }}><Kinetic f={f} at={w[3]} text="*can't*" mode="slam" style={{ ...cap(250), lineHeight: 0.95 }} stagger={1} dur={4} /></div>
          <Kinetic f={f} at={w[4]} text={"read *one chapter*"} style={{ ...cap(104), marginTop: 12 }} stagger={0.5} dur={5} />
          {f >= w[7] && <Kinetic f={f} at={w[7]} text={"in *30 minutes.*"} style={{ ...cap(104), marginTop: 8 }} stagger={0.5} dur={5} />}
        </Center>
      )}
      {win(f, w[10], w[15] - 2) && (
        <Center top={300} o={fadeOut(f, w[15] - 8, w[15] - 2)}>
          <Typed f={f} at={w[10]} text="the rules:" style={mono(56, "white")} />
          <div style={{ height: 40 }} />
          {[[w[10], "no skimming."], [w[12], "no \u201Cjust checking.\u201D"]].map(([at, txt], i) => f >= (at as number) && (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 30, marginBottom: 40, transform: `translateX(${(1 - out(lerp(f, at as number, (at as number) + 8, 0, 1))) * -300}px)` }}>
              <div style={{ width: 80, height: 80, borderRadius: 16, background: C.yellow, position: "relative" }}>
                <div style={{ position: "absolute", left: 18, top: 37, width: 44, height: 10, borderRadius: 5, background: C.ink, transform: "rotate(45deg)" }} />
                <div style={{ position: "absolute", left: 18, top: 37, width: 44, height: 10, borderRadius: 5, background: C.ink, transform: "rotate(-45deg)" }} />
              </div>
              <div style={{ ...big(86), textShadow: SHADOW }}>{txt as string}</div>
            </div>
          ))}
        </Center>
      )}
      {win(f, w[15] - 2, T.drop) && (
        <>
          <Center top={220} o={fadeOut(f, w[22] - 4, w[22] + 2)}>
            <Kinetic f={f} at={w[15]} text={"*scan* a key,"} style={cap(130)} mode="slam" stagger={0.5} dur={4} />
            {f >= w[18] && <Kinetic f={f} at={w[18]} text={"the apps pause."} style={{ ...cap(92), marginTop: 10 }} mode="wipe" />}
          </Center>
          <KeyScan f={f} at={w[17]} y={1180} o={fadeOut(f, w[22] - 4, w[22] + 2)} />
          {f >= w[22] && <Center top={880}><Typed f={f} at={w[22]} text="ready?" style={mono(96, "white")} /></Center>}
        </>
      )}
    </>
  );
};

const Montage: React.FC<{ f: number }> = ({ f }) => {
  if (f < T.drop || f >= T.end + 10) return null;
  const k = Math.min(N, (f - T.drop) / BEAT);
  const step = Math.floor(k);
  const flip = f >= T.done ? 0 : Math.min(1, (k - step) * 1.7);
  const page = 112 + Math.min(step, N) * 2;
  const pulse = kick(f, beat(Math.min(step, N)), 0.035);
  const bar = f >= T.done ? 1 : k / N;
  const done = f >= T.done;
  const flash = 1 - interpolate(f, [T.drop, T.drop + 5], [0, 1], clamp);
  const bg = done ? C.screen : step % 4 < 2 ? C.screen : "#121640";
  return (
    <AbsoluteFill style={{ background: bg }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + pulse})` }}>
        <div style={{ position: "absolute", inset: 0, filter: done ? `brightness(${1 - 0.55 * lerp(f, T.done, T.done + 6, 0, 1)})` : undefined }}><OpenBook x={W / 2} y={1260} w={1000} page={page} flip={flip} tilt={done ? 0 : Math.sin(step * 1.7) * 2} ribbon /></div>
      </div>
      {/* clock + chapter bar */}
      <Center top={170}>
        <div style={{ ...mono(done ? 200 : 210, done ? C.yellow : "white"), letterSpacing: -6, textShadow: SHADOW, transform: `scale(${1 + kick(f, T.done, 0.15)})` }}>{fmt(clockAt(f))}</div>
        <div style={{ width: 760, marginTop: 20, display: "flex", alignItems: "center", gap: 24 }}>
          <div style={mono(36, "white")}>chapter 7</div>
          <div style={{ flex: 1, height: 26, borderRadius: 13, background: "#24242f", overflow: "hidden" }}>
            <div style={{ width: `${bar * 100}%`, height: "100%", background: C.yellow, borderRadius: 13 }} />
          </div>
        </div>
      </Center>
      {/* the reader's thoughts */}
      {!done && THOUGHTS.map(([b, txt, rot], i) => {
        const a = beat(b);
        if (!win(f, a, a + BEAT * 3)) return null;
        const p = backOut(lerp(f, a, a + 6, 0, 1));
        return (
          <div key={i} style={{ position: "absolute", left: i % 2 ? 470 : 110, top: 690 + (i % 3) * 40, transform: `rotate(${rot}deg) scale(${p})`, opacity: fadeOut(f, a + BEAT * 3 - 5, a + BEAT * 3),
            background: i % 2 ? C.yellow : "white", padding: "18px 30px", borderRadius: 18, boxShadow: "0 16px 40px rgba(0,0,0,0.45)", ...mono(50, C.ink), zIndex: 5 }}>{txt}</div>
        );
      })}
      {/* "GO." on the drop */}
      {win(f, T.drop, T.drop + 16) && (
        <AbsoluteFill style={{ background: `rgba(252,206,33,${0.9 * flash})` }}>
          <Center top={760} o={fadeOut(f, T.drop + 9, T.drop + 16)}>
            <Kinetic f={f} at={T.drop} text="GO." mode="slam" style={{ ...big(360, flash > 0.3 ? C.ink : "white") }} stagger={0.8} dur={3} />
          </Center>
        </AbsoluteFill>
      )}
      {/* done */}
      {done && (
        <>
          <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
            {[0, 5, 10].map((d, i) => { const p = interpolate(f - T.done - d, [0, 24], [0, 1], clamp); return p > 0 && p < 1 ? <circle key={i} cx={W / 2} cy={1000} r={120 + 560 * out(p)} fill="none" stroke={C.yellow} strokeWidth={14 * (1 - p)} opacity={1 - p} /> : null; })}
          </svg>
          <Center top={760}>
            <div style={{ transform: `scale(${1 + kick(f, T.done, 0.2)})` }}><Kinetic f={f} at={T.done} text="*DONE!*" mode="slam" style={cap(250)} stagger={0.8} dur={4} /></div>
            {f >= w[25] && <Kinetic f={f} at={w[25]} text={"6 minutes\nto spare."} style={{ ...cap(110), marginTop: 20 }} mode="wipe" />}
          </Center>
          {f >= w[29] && (
            <Center top={1450}>
              <Kinetic f={f} at={w[29]} text={"your *turn.*"} style={cap(120)} stagger={0.5} dur={5} />
            </Center>
          )}
        </>
      )}
    </AbsoluteFill>
  );
};

export const Chapter: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: C.screen }}>
      <Audio src={staticFile("chapter/mix.wav")} />
      {f < T.drop && <Ring f={f} />}
      <Dare f={f} />
      <Montage f={f} />
      <EndCard f={f} at={T.end} t30={w[33]} scan={w[34]} live={w[37]} />
      <Grain />
    </AbsoluteFill>
  );
};
