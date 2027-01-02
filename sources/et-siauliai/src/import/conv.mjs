// node conv.mjs in.glb outdir target  : joins, reduces to about `target` triangles, writes mesh.json and the base colour pictures
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, flatten, join, weld, simplify, dequantize } from '@gltf-transform/functions'; import { MeshoptSimplifier } from 'meshoptimizer';
import fs from 'fs';
const [,, src, out, target] = process.argv; await MeshoptSimplifier.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(src);
const count = () => doc.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((n, p) => n + (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3, 0);
for (const a of doc.getRoot().listAnimations()) a.dispose();
await doc.transform(dequantize(), dedup(), flatten(), join({ keepNamed: false }), weld()); const before = count();
for (const e of [.002, .005, .01, .02, .04]) { if (count() <= target * 1.1) break; await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio: Math.min(1, target / count()), error: e, lockBorder: false })); }
fs.mkdirSync(out, { recursive: true }); const prims = []; const I = doc.getRoot().listTextures();
for (const node of doc.getRoot().listNodes()) { const m = node.getMesh(); if (!m) continue; const w = node.getWorldMatrix();
  for (const p of m.listPrimitives()) { const mat = p.getMaterial(), t = mat?.getBaseColorTexture(); const P = p.getAttribute('POSITION').getArray(), N = p.getAttribute('NORMAL')?.getArray(), U = p.getAttribute('TEXCOORD_' + (mat?.getBaseColorTextureInfo()?.getTexCoord() ?? 0))?.getArray();
    const X = (a, k) => { const r = []; for (let i = 0; i < a.length; i += 3) for (let j = 0; j < 3; j++) r.push(w[j] * a[i] + w[4 + j] * a[i + 1] + w[8 + j] * a[i + 2] + (k ? w[12 + j] : 0)); return r; };
    prims.push({ mat: mat?.getName() ?? '', alpha: mat?.getAlphaMode(), colour: mat?.getBaseColorFactor(), image: t ? I.indexOf(t) : -1, pos: X(P, 1), nor: N ? X(N, 0) : null, uv: U ? [...U] : null, idx: p.getIndices() ? [...p.getIndices().getArray()] : [...Array(P.length / 3).keys()] }); } }
const used = new Set(prims.map(p => p.image)); I.forEach((t, i) => used.has(i) && fs.writeFileSync(`${out}/img${i}.${t.getMimeType().split('/')[1]}`, t.getImage()));
fs.writeFileSync(out + '/mesh.json', JSON.stringify(prims)); console.log(out.split('/').pop(), before, '->', Math.round(count()), 'pieces', prims.length);
