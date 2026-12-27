// What the processor tells the graphics chip in one picture, counted, not timed: the numbers are the same whatever else the computer does.
// await (await import('/tools/look/go.js')).go(); const O = await import('/tools/look/orders.js'); O.count('street')
const ff = window.ff, S = window.S, st = ff.stage, gl = st.gl, c = gl.getContext(), P = st.pipe;
const where = (o) => { const n = []; for (let q = o; q && q !== st.scene && q !== st.view; q = q.parent) if (q.name) n.push(q.name.replace(/[\d_.]+$/, '')); return n.reverse().slice(0, 3).join('/') || o.type; };
/** Draws `n` pictures at a place and returns the orders per picture. what: 'who' = by object, 'mat' = by material. */
export function count(spot, n = 4, top = 40, what = 'who') {
  st.auto.enabled = false; if (spot) S.go(spot); for (let i = 0; i < 4; i++) ff.loop.advance(1 / 60);
  const draw = gl.renderBufferDirect, by = {}, pass = {}, calls = {}, progs = new Set(), sizes = {}; let now = 'other', last = null, sw = 0, inst = 0;
  gl.renderBufferDirect = function (cam, scene, geo, mat, o, group) { const p = o.parent === null && !o.name && scene === null ? 'post' : cam === st.viewCam ? 'hands' : cam === st.cam ? 'scene' : 'shadow'; pass[p] = (pass[p] ?? 0) + 1; const k = `${p} ${what === 'mat' ? `${mat.name || mat.type}#${mat.id}` : where(o)}`; by[k] = (by[k] ?? 0) + 1; if (o.isInstancedMesh) inst++; draw.call(gl, cam, scene, geo, mat, o, group); };
  const own = []; for (const k in WebGL2RenderingContext.prototype) { let f; try { f = c[k]; } catch { continue; } if (typeof f !== 'function' || k.startsWith('get') || k === 'isContextLost') continue; own.push(k); c[k] = function (...a) { calls[k] = (calls[k] ?? 0) + 1; if (k === 'useProgram') { progs.add(a[0]); } if (/^(bufferSubData|texSubImage2D|bufferData|uniformMatrix4fv|uniform4fv)$/.test(k)) { const v = [...a].reverse().find((x) => x && x.byteLength !== undefined) ?? (Array.isArray(a.at(-1)) ? { byteLength: a.at(-1).length * 4 } : null); sizes[k] = (sizes[k] ?? 0) + (v?.byteLength ?? 0); } return f.apply(c, a); }; }
  try { for (let i = 0; i < n; i++) ff.loop.advance(1 / 60); } finally { gl.renderBufferDirect = draw; for (const k of own) delete c[k]; }
  void now; void last; void sw; const r = (o, m = 99) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, +(v / n).toFixed(1)]).sort((a, b) => b[1] - a[1]).slice(0, m)), all = Object.values(calls).reduce((a, b) => a + b, 0) / n;
  return { spot, all: Math.round(all), instanced: inst / n, programs: progs.size, pass: r(pass), calls: r(calls, 30), kB: Object.fromEntries(Object.entries(sizes).map(([k, v]) => [k, +(v / n / 1024).toFixed(1)])), by: r(by, top) };
}
/** The objects that three.js walks over every picture, and how many of them it works out the place of again. */
export function walk() { let all = 0, auto = 0, vis = 0, mesh = 0, still = 0; const go = (o, v) => { all++; v &&= o.visible; if (v) vis++; if (o.isMesh) mesh++; if (o.matrixAutoUpdate) auto++; if (!o.matrixWorldAutoUpdate) still++; for (const k of o.children) go(k, v); }; go(st.scene, true); return { all, vis, mesh, auto, still, top: st.scene.children.map((o) => { let n = 0; o.traverse(() => n++); return [where(o), n, o.visible, o.matrixAutoUpdate]; }).filter((x) => x[1] > 15).sort((a, b) => b[1] - a[1]).slice(0, 25) }; }
const low = (a) => { const s = [...a].sort((x, y) => x - y), n = Math.max(1, s.length >> 2); return s.slice(0, n).reduce((x, y) => x + y, 0) / n; };
/** Processor time for drawing one picture, the settings in turns, on a tiny picture so that the graphics chip never holds it up. list = { name: [switch on, switch back] }. Gives what each one saves, in milliseconds: only good for comparing within one run. */
export async function cost(spot, list, rounds = 10, n = 6) {
  st.auto.enabled = false; if (spot) S.go(spot); P.setScale(0.2); const was = ff.loop.paused; ff.loop.paused = true; const r = { base: [] }, one = () => { const t = performance.now(); ff.loop.advance(1 / 60); return performance.now() - t; }, turn = async (k) => { one(); one(); for (let i = 0; i < n; i++) (r[k] ??= []).push(one()); await new Promise((f) => setTimeout(f, 12)); };
  try { for (let q = 0; q < rounds; q++) { await turn('base'); for (const k in list) { list[k][0](); await turn(k); list[k][1](); } } } finally { P.setScale(1); ff.loop.paused = was; }
  const b = low(r.base); return { spot, base: +b.toFixed(3), saves: Object.fromEntries(Object.entries(r).filter(([k]) => k !== 'base').map(([k, a]) => [k, +(b - low(a)).toFixed(3)])) };
}
/** Hide some things of the scene: pick = which. */
export const without = (root, pick) => { let l = []; return [() => { l = []; root.traverse((o) => { if (o.visible && pick(o)) l.push(o); }); for (const o of l) o.layers.mask = 0; }, () => { for (const o of l) o.layers.mask = 1; }]; };
/** Where the processor's time goes in the running battle, as a tree from the top down, in thousandths of all of it. Walks round several places. */
export async function tree(spots, sec = 25, least = 6) {
  st.auto.enabled = false; ff.botsOn = true; P.setScale(0.2); const p = new Profiler({ sampleInterval: 1, maxBufferSize: 400000 }), end = performance.now() + sec * 1000; let n = 0, k = 0;
  while (performance.now() < end) { if (k++ % 40 === 0) S.go(spots[(k / 40 | 0) % spots.length]); if (ff.war?.you) ff.war.you.hp = 1e6; for (let i = 0; i < 3; i++) { ff.loop.advance(1 / 60); n++; } await new Promise((r) => setTimeout(r, 4)); }
  const t = await p.stop(), root = { n: 0, k: new Map() }; P.setScale(1); const name = (f) => `${f.name || '?'} ${(t.resources[f.resourceId] || '').split('/').pop().split('?')[0].replace(/three\.module.*/, '3').replace(/.*rapier.*/, 'rapier')}:${f.line ?? ''}`;
  for (const s of t.samples) { if (s.stackId === undefined) continue; const l = []; for (let q = s.stackId; q !== undefined; q = t.stacks[q].parentId) l.push(name(t.frames[t.stacks[q].frameId])); l.reverse(); const a = l.findIndex((x) => x.startsWith('advance ')); if (a < 0) continue; root.n++; let o = root; for (const x of l.slice(a + 1)) { if (/^timed |^wasm-|^js-to-wasm/.test(x)) continue; let c = o.k.get(x); if (!c) o.k.set(x, (c = { n: 0, k: new Map() })); c.n++; o = c; } }
  const out = [], go = (o, d) => { for (const [x, c] of [...o.k].sort((a, b) => b[1].n - a[1].n)) { const v = (c.n / root.n) * 1000; if (v < least) continue; out.push(`${' '.repeat(d)}${Math.round(v)} ${x}`); if (d < 14) go(c, d + 1); } }; go(root, 0); return { pictures: n, samples: root.n, tree: out.join('\n') };
}
/** The drawing orders of one picture, one after the other: runs of the same thing are put together. ! = the chip had to change its program. */
export function order(spot) {
  st.auto.enabled = false; if (spot) S.go(spot); for (let i = 0; i < 4; i++) ff.loop.advance(1 / 60); const draw = gl.renderBufferDirect, l = []; let sw = 0; const use = c.useProgram; c.useProgram = function (p) { sw++; return use.call(c, p); };
  gl.renderBufferDirect = function (cam, scene, geo, mat, o, g) { const s = sw; draw.call(gl, cam, scene, geo, mat, o, g); const k = `${cam === st.viewCam ? 'hands' : cam === st.cam ? (o.parent ? 'scene' : 'post') : 'shadow'} ${where(o)}${o.isInstancedMesh ? '[]' : ''} ${mat.name || mat.type.replace('Material', '')}#${mat.id}${mat.transparent ? ' T' : ''} r${o.renderOrder}`, e = l.at(-1); if (e && e.k === k) { e.n++; e.s += sw - s; } else l.push({ k, n: 1, s: sw - s }); };
  try { ff.loop.advance(1 / 60); } finally { gl.renderBufferDirect = draw; delete c.useProgram; } return { switches: sw, list: l.map((e) => `${e.n} x ${e.k}${e.s ? ' ' + '!'.repeat(Math.min(5, e.s)) + (e.s > 5 ? e.s : '') : ''}`).join('\n') };
}
/** Processor time per picture in the running battle, thinking and drawing together, on a tiny picture so that the graphics chip never holds it up. Gives the middle value and the slowest twentieth for every place. */
export async function work(spots = Object.keys(S.SPOTS).slice(0, 6), rounds = 4, n = 30) {
  st.auto.enabled = false; ff.botsOn = true; P.setScale(0.2); const r = {}, sim = [], one = () => { const t = performance.now(); ff.loop.step(); const a = performance.now(); ff.loop.paused = true; ff.loop.advance(1 / 60); ff.loop.paused = false; const b = performance.now(); sim.push(a - t); return b - t; };
  for (let q = 0; q < rounds; q++) for (const k of spots) { if (ff.war?.you) ff.war.you.hp = 1e6; S.go(k); for (let i = 0; i < n; i++) { (r[k] ??= []).push(one()); if (i % 6 === 5) await new Promise((f) => setTimeout(f, 5)); } }
  P.setScale(1); const all = Object.values(r).flat(), avg = (a) => { const s = [...a].sort((x, y) => x - y), m = s.slice(0, Math.ceil(s.length * 0.9)); return +(m.reduce((x, y) => x + y, 0) / m.length).toFixed(2); }, slow = (a) => +[...a].sort((x, y) => x - y)[Math.floor(a.length * 0.95)].toFixed(1);
  return { men: ff.bots.length, picture: avg(all), think: avg(sim), draw: +(avg(all) - avg(sim)).toFixed(2), slow: slow(all), spots: Object.fromEntries(Object.entries(r).map(([k, a]) => [k, avg(a)])) };
}
/** How many orders of a picture take the short way, for some places. */
export function short(spots = Object.keys(S.SPOTS).slice(0, 5)) { const q = st.quick; return Object.fromEntries(spots.map((k) => { S.go(k); q.short = q.long = 0; S.T(10); return [k, `${q.short / 10} short, ${q.long / 10} long`]; })); }
/** Paints that three.js has to look up again within a picture, because different kinds of things take turns using them. */
export function flips(spot = Object.keys(S.SPOTS)[0]) {
  S.go(spot); const r = st.gl, was = r.renderBufferDirect, kind = new Map(), out = {}, k = (o) => (o.isInstancedMesh ? 'many' + (o.instanceColor ? '+colour' : '') : o.isSkinnedMesh ? 'bones' : 'one'); r.renderBufferDirect = function (c, s, g, m, o, q) { const n = k(o) + (m.vertexColors && g.attributes.color?.itemSize === 4 ? '+alpha' : ''), b = kind.get(m); if (b && b !== n) { const t = `${m.name || m.type}#${m.id} ${b}>${n} ${o.name || o.parent?.name || ''}`; out[t] = (out[t] ?? 0) + 1; } kind.set(m, n); return was.call(this, c, s, g, m, o, q); };
  S.T(4); r.renderBufferDirect = was; for (const t in out) out[t] /= 4; return out;
}
