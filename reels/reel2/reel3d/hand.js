// Pose the WebXR generic right hand (MIT, Amazon) around a phone and bake it to a smooth static mesh.
// The model's bones are flat (no hierarchy): we chain them, curl each finger about its own hinge axis, then bake.
export function buildHand(THREE, gltf, P = {}, clone) {
  const src = clone(gltf.scene);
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
  g.computeVertexNormals();
  // skin tone: warmer, pinker at the fingertips and over the knuckles
  const FING = ['thumb', ...F], tips = FING.map(f => wp(B[f + '-tip'])), knk = F.map(f => wp(B[f + '-phalanx-proximal'])).concat(F.map(f => wp(B[f + '-phalanx-intermediate'])));
  const base = new THREE.Color(P.skin || '#c48a6c'), pink = new THREE.Color('#d47f72'), pa = g.attributes.position, col = new Float32Array(pa.count * 3), cc = new THREE.Color(), q = new THREE.Vector3();
  for (let i = 0; i < pa.count; i++) { q.fromBufferAttribute(pa, i);
    let dt = 1e9; for (const tp of tips) dt = Math.min(dt, q.distanceTo(tp)); let dk = 1e9; for (const kp of knk) dk = Math.min(dk, q.distanceTo(kp));
    const k = Math.max(Math.exp(-dt / .012) * .7, Math.exp(-dk / .009) * .35); cc.copy(base).lerp(pink, k); col.set([cc.r, cc.g, cc.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.MeshPhysicalMaterial({ color: '#ffffff', vertexColors: true, roughness: .5, sheen: .7, sheenRoughness: .45, sheenColor: new THREE.Color('#ffc2a8'), clearcoat: .12, clearcoatRoughness: .55 });
  const mesh = new THREE.Mesh(g, m);
  // fingernails on the back of each last phalanx
  const nailM = new THREE.MeshPhysicalMaterial({ color: '#e8b3a4', roughness: .25, clearcoat: .8, clearcoatRoughness: .2, sheen: .3 });
  for (const f of FING) { const d = wp(B[f + '-phalanx-distal']), tp = wp(B[f + '-tip']); const dir = tp.clone().sub(d).normalize();
    const dq = wq(B[f + '-phalanx-distal']).multiply(Q0[f + '-phalanx-distal'].clone().invert());
    const dors = new THREE.Vector3(1, 0, 0).applyQuaternion(dq); dors.sub(dir.clone().multiplyScalar(dors.dot(dir))).normalize();
    const thumb = f === 'thumb', r = thumb ? .0078 : f === 'pinky-finger' ? .0058 : .0066, L = d.distanceTo(tp);
    const ng = new THREE.SphereGeometry(1, 20, 12); ng.scale(thumb ? .0068 : .0056, L * .42, .0014);
    const nm = new THREE.Mesh(ng, nailM); const side = new THREE.Vector3().crossVectors(dir, dors);
    nm.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(side, dir, dors));
    nm.position.copy(d).lerp(tp, .62).addScaledVector(dors, r * (P.nailK ?? .92)); mesh.add(nm); }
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
  root.userData.bones = {}; for (const n in B) root.userData.bones[n] = wp(B[n]).applyQuaternion(mesh.quaternion).add(mesh.position);
  return root;
}
