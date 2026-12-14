// Pose the WebXR generic right hand (MIT, Amazon) around a phone and bake it to a smooth static mesh.
// The model's bones are flat (no hierarchy): we chain them, curl each finger about its own hinge axis, then bake.
export function buildHand(THREE, gltf, P = {}, clone) {
  const src = clone(gltf.scene); if (P.scale) src.scale.setScalar(P.scale);
  let skinned; src.traverse(o => { if (o.isSkinnedMesh) skinned = o; });
  const B = {}; src.traverse(o => { if (o.isBone) B[o.name] = o; });
  src.updateMatrixWorld(true);
  const F = ['index-finger', 'middle-finger', 'ring-finger', 'pinky-finger'];
  const J = ['metacarpal', 'phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal', 'tip'];
  // chain the bones (attach keeps world transforms)
  for (const f of F) { let p = B.wrist; for (const j of J) { const b = B[f + '-' + j]; p.attach(b); p = b; } }
  { let p = B.wrist; for (const j of ['metacarpal', 'phalanx-proximal', 'phalanx-distal', 'tip']) { const b = B['thumb-' + j]; p.attach(b); p = b; } }
  src.updateMatrixWorld(true);
  const wp = b => new THREE.Vector3().setFromMatrixPosition(b.matrixWorld);
  const wq = b => { const q = new THREE.Quaternion(); b.getWorldQuaternion(q); return q; };
  const Q0 = {}; for (const n in B) Q0[n] = wq(B[n]);
  // rotate a bone about a world-space axis through its own joint (rotateOnWorldAxis assumes an unrotated parent)
  const rotW = (b, axis, a) => { const pq = new THREE.Quaternion(); b.parent.getWorldQuaternion(pq);
    const la = axis.clone().applyQuaternion(pq.invert()).normalize(); b.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(la, a)); b.updateMatrixWorld(true); };
  const palmN = new THREE.Vector3(-1, 0, 0);          // rest pose: palm faces -x, fingers point -y, thumb toward -z
  const curl = (f, angs, spread = 0) => {
    const base = B[f + '-phalanx-proximal'], tip = B[f + '-tip'];
    const dir = wp(tip).sub(wp(base)).normalize();
    const ax = new THREE.Vector3().crossVectors(dir, palmN).normalize();
    if (spread) { rotW(base, palmN, spread); }
    ['phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal'].forEach((j, i) => { rotW(B[f + '-' + j], ax, angs[i] * (P.sign ?? 1)); });
  };
  const c = P.curl || [[.25, 1.35, .6], [.2, 1.4, .6], [.2, 1.45, .6], [.25, 1.5, .55]];
  const sp = P.spread || [.06, 0, -.05, -.12];
  F.forEach((f, i) => curl(f, c[i], sp[i]));
  // thumb
  const th = P.thumb || [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  ['metacarpal', 'phalanx-proximal', 'phalanx-distal'].forEach((j, i) => { const b = B['thumb-' + j]; const [x, y, z] = th[i];
    if (x) rotW(b, new THREE.Vector3(1, 0, 0), x); if (y) rotW(b, new THREE.Vector3(0, 1, 0), y); if (z) rotW(b, new THREE.Vector3(0, 0, 1), z); });
  src.updateMatrixWorld(true); skinned.skeleton.update();
  // bake the skinned pose
  const g0 = skinned.geometry, n = g0.attributes.position.count, pos = new Float32Array(n * 3), v = new THREE.Vector3();
  for (let i = 0; i < n; i++) { skinned.getVertexPosition(i, v); v.applyMatrix4(skinned.matrixWorld); pos.set([v.x, v.y, v.z], i * 3); }
  let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(g0.index.clone());
  if (P.subdiv && P.LS) { g.scale(100, 100, 100); g = P.LS.modify(g, P.subdiv, { split: false, uvSmooth: false, preserveEdges: false, flatOnly: false }); g.scale(.01, .01, .01); }
  if (P.MV) { g.deleteAttribute('normal'); g.deleteAttribute('uv'); g = P.MV(g, 1e-6); }
  // open the wrist: drop the cap beyond a plane across the wrist, so a forearm can be lofted from the opening
  if (P.cut !== undefined && g.index) { const W0 = wp(B.wrist), A = W0.clone().sub(wp(B['middle-finger-metacarpal'])).normalize(), pa = g.attributes.position, ix = g.index.array, keep = [], v = new THREE.Vector3();
    const out = i => v.fromBufferAttribute(pa, i).sub(W0).dot(A) > P.cut;
    for (let t = 0; t < ix.length; t += 3) if (!out(ix[t]) && !out(ix[t + 1]) && !out(ix[t + 2])) keep.push(ix[t], ix[t + 1], ix[t + 2]);
    g.setIndex(keep); }
  g.computeVertexNormals();
  // skin tone: warmer, pinker at the fingertips and over the knuckles
  const FING = ['thumb', ...F], tips = FING.map(f => wp(B[f + '-tip'])), knk = F.map(f => wp(B[f + '-phalanx-proximal'])).concat(F.map(f => wp(B[f + '-phalanx-intermediate'])));
  const base = new THREE.Color(P.skin || '#c48a6c'), pink = new THREE.Color('#d47f72'), pa = g.attributes.position, col = new Float32Array(pa.count * 3), cc = new THREE.Color(), q = new THREE.Vector3();
  for (let i = 0; i < pa.count; i++) { q.fromBufferAttribute(pa, i);
    let dt = 1e9; for (const tp of tips) dt = Math.min(dt, q.distanceTo(tp)); let dk = 1e9; for (const kp of knk) dk = Math.min(dk, q.distanceTo(kp));
    const k = Math.max(Math.exp(-dt / .012) * .7, Math.exp(-dk / .009) * .35); cc.copy(base).lerp(pink, k); col.set([cc.r, cc.g, cc.b], i * 3); }
  // fingernails, painted into the skin's own vertices so they follow the fingertip exactly (no floating discs)
  const nailC = new THREE.Color('#e2a596'), nailTip = new THREE.Color('#eecbbd'), seg = new THREE.Vector3(), rv = new THREE.Vector3();
  for (const f of FING) { const d = wp(B[f + '-phalanx-distal']), tp = wp(B[f + '-tip']); const ax = tp.clone().sub(d), L = ax.length(); ax.normalize();
    const dq = wq(B[f + '-phalanx-distal']).multiply(Q0[f + '-phalanx-distal'].clone().invert());
    const dors = new THREE.Vector3(1, 0, 0).applyQuaternion(dq); dors.sub(ax.clone().multiplyScalar(dors.dot(ax))).normalize();
    for (let i = 0; i < pa.count; i++) { q.fromBufferAttribute(pa, i); seg.copy(q).sub(d); const s = seg.dot(ax) / L; if (s < .3 || s > 1.15) continue;
      rv.copy(seg).addScaledVector(ax, -s * L); const r = rv.length(); if (r < 1e-5 || r > .013) continue; const c = rv.dot(dors) / r;
      const e = Math.pow((s - .72) / .4, 2) + Math.pow((1 - c) / .42, 2); if (e >= 1) continue; const edge = Math.min(1, (1 - e) / .3);
      cc.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]).lerp(s > 1.0 ? nailTip : nailC, edge * .65); col.set([cc.r, cc.g, cc.b], i * 3); } }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.MeshPhysicalMaterial({ color: '#ffffff', vertexColors: true, roughness: .5, sheen: .7, sheenRoughness: .45, sheenColor: new THREE.Color('#ffc2a8'), clearcoat: .12, clearcoatRoughness: .55 });
  const mesh = new THREE.Mesh(g, m);
  // place: root rotation maps rest frame (fingers -y, palm -x) onto the grip
  const root = new THREE.Group(); root.add(mesh);
  // basis: rest finger axis (-y) -> P.f, rest palm normal (-x) -> P.n
  const f = new THREE.Vector3(...(P.f || [-1, .3, 0])).normalize(), nn = new THREE.Vector3(...(P.n || [0, 0, 1]));
  nn.sub(f.clone().multiplyScalar(nn.dot(f))).normalize();
  const X = nn.clone().negate(), Y = f.clone().negate(), Z = new THREE.Vector3().crossVectors(X, Y);
  mesh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  // put the knuckle line (index..pinky proximal joints) at P.k
  const K = wp(B['index-finger-phalanx-proximal']).add(wp(B['pinky-finger-phalanx-proximal'])).multiplyScalar(.5).applyQuaternion(mesh.quaternion);
  const k = new THREE.Vector3(...(P.k || [0, .05, -.016])); mesh.position.copy(k.sub(K));
  // contact: skin that would sink into the phone is pressed flat onto its surface (soft tissue against a hard body)
  if (P.box) { const [W, H, D] = P.box, M = P.margin ?? .0016, m4 = new THREE.Matrix4().compose(mesh.position, mesh.quaternion, new THREE.Vector3(1, 1, 1)), inv = m4.clone().invert(), pa = g.attributes.position, v = new THREE.Vector3();
    const hit = new Uint8Array(pa.count), lerp3 = (a, b) => a + (b - a) * .6;
    // each point is pressed onto the face it lies against, chosen from the skin's own normal: neighbours agree, so the contact edge stays clean
    const na = g.attributes.normal, nq = mesh.quaternion, nv = new THREE.Vector3(), F = P.soft ?? .0012;
    const FACES = [['x', 1], ['x', -1], ['z', 1], ['z', -1]];
    const press = i => { v.fromBufferAttribute(pa, i).applyMatrix4(m4); if (v.y < -M || v.y > H + M) return false;
      nv.fromBufferAttribute(na, i).applyQuaternion(nq); let best = null, bs = -1e9;
      for (const [ax, sg] of FACES) { const lim = (ax === 'x' ? W / 2 : D / 2) + M, o = sg * (ax === 'x' ? v.x : v.z), oth = ax === 'x' ? Math.abs(v.z) - D / 2 : Math.abs(v.x) - W / 2;
        if (oth > 0) continue;                                       // beside this face, not over it
        if (o - lim > 3 * F) continue;                               // far enough outside: untouched
        const push = Math.max(0, lim - o); if (push > .008) continue;  // that face is on the far side
        const sc = -sg * (ax === 'x' ? nv.x : nv.z) - push / .002;    // facing it, and only a short push away
        if (sc > bs) { bs = sc; best = [ax, sg, lim, o]; } }
      if (!best) return false; const [ax, sg, lim, o] = best;
      const on = lim + F * Math.log(1 + Math.exp((o - lim) / F)); if (on - o < 1e-6) return false;
      if (ax === 'x') v.x = sg * on; else v.z = sg * on; v.applyMatrix4(inv); pa.setXYZ(i, v.x, v.y, v.z); return true; };
    let n = 0; for (let i = 0; i < pa.count; i++) if (press(i)) n++;
    pa.needsUpdate = true; g.computeVertexNormals(); root.userData.pressed = n; }
  // the wrist opening: the longest boundary loop of the skin, in root space (a forearm is lofted from it)
  { const ix = g.index.array, E = new Map(), key = (a, b) => a < b ? a + '_' + b : b + '_' + a;
    for (let t = 0; t < ix.length; t += 3) for (let k = 0; k < 3; k++) { const a = ix[t + k], b = ix[t + (k + 1) % 3], kk = key(a, b); const e = E.get(kk); if (e) e.n++; else E.set(kk, { a, b, n: 1 }); }
    const nx = new Map(); for (const e of E.values()) if (e.n === 1) { (nx.get(e.a) || nx.set(e.a, []).get(e.a)).push(e.b); (nx.get(e.b) || nx.set(e.b, []).get(e.b)).push(e.a); }
    const seen = new Set(); let best = []; for (const st of nx.keys()) { if (seen.has(st)) continue; const loop = [st]; seen.add(st); let prev = -1, cur = st;
      for (;;) { const nb = nx.get(cur).find(x => x !== prev && !seen.has(x)); if (nb === undefined) break; loop.push(nb); seen.add(nb); prev = cur; cur = nb; }
      if (loop.length > best.length) best = loop; }
    const pa = g.attributes.position, w = new THREE.Vector3(); root.userData.wristLoop = best.map(i => w.fromBufferAttribute(pa, i).applyQuaternion(mesh.quaternion).add(mesh.position).clone()); }
  root.userData.bones = {}; for (const n in B) root.userData.bones[n] = wp(B[n]).applyQuaternion(mesh.quaternion).add(mesh.position);
  return root;
}
