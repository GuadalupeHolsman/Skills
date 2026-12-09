// Locky 2D rig: bones + skinned deformation of the official locky.svg outlines.
// The art is never redrawn: every outline is sampled once into points (the "mesh"),
// and each frame those points are moved by the bones and written back as paths.

const NS = 'http://www.w3.org/2000/svg';
const D = {
  armR: 'M740.61,579.84l10.51,60.38,2.48,14.24,6.79,39.02c12.16,6.54,21.21,18.52,23.35,33.23,3.59,24.67-13.5,47.59-38.17,51.18-24.67,3.59-47.59-13.5-51.18-38.17-2.14-14.72,3.11-28.77,12.9-38.51l-4.51-38.41-1.86-15.82-7.08-60.33c-2.36-16.2,44.42-23.01,46.78-6.81Z',
  legR: 'M578.99,697.48v134.69h22.77c11.33,0,20.52,9.19,20.52,20.52h0c0,11.33-9.19,20.52-20.52,20.52h-61.9c-11.33,0-20.52-9.19-20.52-20.52v-155.21h59.64Z',
  legL: 'M467.18,704.11v134.69h22.77c11.33,0,20.52,9.19,20.52,20.52h0c0,11.33-9.19,20.52-20.52,20.52h-61.9c-11.33,0-20.52-9.19-20.52-20.52v-155.21h59.64Z',
  shackle: 'M498.16,144.77h0c-83.37,0-150.96,67.59-150.96,150.96v54.08h83.22v-54.44c0-37.42,30.33-67.75,67.75-67.75h0c37.41,0,67.75,30.33,67.75,67.75v54.44h83.22v-54.08c0-83.37-67.59-150.96-150.96-150.96Z',
  side: 'M377.95,758.06l-86.2-5.43c-16.65.11-30.2-13.35-30.2-30l-2.26-343.96c0-14.99,11.07-27.68,25.92-29.72l90.48-12.43,2.26,421.53Z',
  front: 'M715.4,749.57l-337.45,8.49c-16.86.42-30.75-13.13-30.75-29.99v-361.54c0-16.57,13.43-30,30-30h337.45c16.57,0,30,13.43,30,30v353.05c0,16.27-12.98,29.58-29.25,29.99Z',
  armL: 'M284.21,591.45s-5.99,34.42-10.51,60.38-9.27,53.26-9.27,53.26c-12.16,6.54-21.21,18.52-23.35,33.23-3.59,24.67,13.5,47.59,38.17,51.18,24.67,3.59,47.59-13.5,51.18-38.17,2.14-14.72-3.11-28.77-12.9-38.51,0,0,3.56-30.3,6.37-54.23,2.81-23.94,7.08-60.33,7.08-60.33,2.36-16.2-44.42-23.01-46.78-6.81Z',
};
const N = { armR: 220, legR: 200, legL: 200, shackle: 260, side: 160, front: 300, armL: 220 };

// bones (rest pose, svg units). limb = [root, tip]; the joint sits in between.
export const BONES = {
  armL: { root: [307, 596], tip: [279, 742], joint: 0.48, side: -1 },
  armR: { root: [727, 592], tip: [737, 740], joint: 0.48, side: 1 },
  legL: { root: [437, 708], tip: [440, 862], joint: 0.5, side: -1 },
  legR: { root: [549, 702], tip: [560, 862], joint: 0.5, side: 1 },
};
const SHACKLE_BASE = [498, 349];
const FOOT_Y = 758, TOP_Y = 145;

const MESH = {};
export function initRig() {
  const svg = document.createElementNS(NS, 'svg');
  svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
  document.body.appendChild(svg);
  for (const k of Object.keys(D)) {
    const p = document.createElementNS(NS, 'path'); p.setAttribute('d', D[k]); svg.appendChild(p);
    const L = p.getTotalLength(), pts = [];
    for (let i = 0; i < N[k]; i++) { const q = p.getPointAtLength(L * i / N[k]); pts.push([q.x, q.y]); }
    MESH[k] = pts;
  }
  // skin weights for limbs: position along the bone axis -> blend between upper and lower bone
  for (const k of Object.keys(BONES)) {
    const b = BONES[k], ax = b.tip[0] - b.root[0], ay = b.tip[1] - b.root[1], l2 = ax * ax + ay * ay;
    b.len = Math.sqrt(l2);
    b.elbow = [b.root[0] + ax * b.joint, b.root[1] + ay * b.joint];
    b.w = MESH[k].map(([x, y]) => {
      const t = ((x - b.root[0]) * ax + (y - b.root[1]) * ay) / l2;
      const u = Math.min(1, Math.max(0, (t - (b.joint - 0.07)) / 0.14));
      return u * u * (3 - 2 * u); // smoothstep
    });
  }
  svg.remove();
}

const rot = (p, c, a) => { const s = Math.sin(a), co = Math.cos(a), x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * co - y * s, c[1] + x * s + y * co]; };
const rad = d => d * Math.PI / 180;

// torso bend deformer: lean bends the body like a rubber block, rooted at the feet
function bend(p, P) {
  const h = Math.min(1.25, Math.max(0, (FOOT_Y - p[1]) / (FOOT_Y - TOP_Y)));
  const lean = P.lean || 0, sq = P.squash || 0;
  let x = p[0] + lean * h * h * 160;
  let y = p[1] + Math.abs(lean) * h * h * 22;
  // local squash: widen low, narrow high (keeps the feet planted)
  x = 505 + (x - 505) * (1 + sq * (1 - h) * 0.25 - sq * h * 0.1);
  y = FOOT_Y - (FOOT_Y - y) * (1 - sq * 0.15);
  return [x, y];
}

function skinLimb(k, P) {
  const b = BONES[k];
  // same angle convention as the old per-part rotation: arms rotate(-a), legs rotate(+a)
  const sg = k.startsWith('arm') ? -1 : 1, A = P[k] || 0;
  const a1 = sg * rad(A);
  const a2 = sg * rad(P[k + 'B'] ?? (sg < 0 ? -0.06 : 0.06) * A);      // elbow/knee: a hint of elbow follows the swing (firm, no rubber) unless set
  const Y = yaw(P.turn || 0), r0 = [Y.map(b.root[0]), b.root[1]];
  const anchor = bend(r0, P), off = [anchor[0] - b.root[0], anchor[1] - b.root[1]];
  const e1 = rot(b.elbow, b.root, a1);
  return MESH[k].map((p, i) => {
    const w = b.w[i];
    const u = rot(p, b.root, a1);           // upper bone
    const l = rot(u, e1, a2);               // lower bone (child of upper)
    return [u[0] * (1 - w) + l[0] * w + off[0], u[1] * (1 - w) + l[1] * w + off[1]];
  });
}

// pseudo-3D yaw: Locky is drawn as a box (side panel 259..378, front 378..745).
// turn>0 swings the side panel toward camera (front foreshortens), turn<0 hides it.
// Every part is remapped along x so the art itself is never redrawn.
const SIDE_L = 259, EDGE = 378, FRONT_R = 745, CX = 502;
function yaw(t) {
  const ks = Math.max(0.06, t >= 0 ? 1 + 1.35 * t : 1 + 1.15 * t), kf = t >= 0 ? 1 - 0.32 * t : 1 - 0.1 * t;
  const ws = EDGE - SIDE_L, wf = FRONT_R - EDGE, E = CX - (wf * kf - ws * ks) / 2;
  const map = x => x < EDGE ? E - (EDGE - x) * ks : E + (x - EDGE) * kf;
  return { ks, kf, map };
}
const toD = pts => 'M' + pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L') + 'Z';

// P: { armL, armR, legL, legR (deg, same convention as before), armLB.. (bend deg), lean (-1..1), squash, shackle (deg) }
export function poseRig(P) {
  const out = {};
  out.armL = toD(skinLimb('armL', P));
  out.armR = toD(skinLimb('armR', P));
  out.legL = toD(skinLimb('legL', P));
  out.legR = toD(skinLimb('legR', P));
  const sa = rad(P.shackle || 0), Y = yaw(P.turn || 0), ym = p => [Y.map(p[0]), p[1]];
  const sc = Y.map(498); // shackle turns on its own axis: foreshortened around its mapped centre
  out.shackle = toD(MESH.shackle.map(p => { const q = rot(p, SHACKLE_BASE, sa); return bend([sc + (q[0] - 498) * (0.55 * Y.kf + 0.45 * Math.min(1.3, Y.ks)), q[1]], P); }));
  out.side = toD(MESH.side.map(p => bend(ym(p), P)));
  out.front = toD(MESH.front.map(p => bend(ym(p), P)));
  const fc = bend([Y.map(546), 505], P);
  out.face = [fc[0] - 546, fc[1] - 505];
  out.faceK = 1 - (1 - Y.kf) * 0.6; // the face is a decal: it foreshortens less than the box
  out.tilt = Math.atan2(bend([546, 420], P)[0] - bend([546, 590], P)[0], 170) * 180 / Math.PI; // face follows the bend
  return out;
}
