// Finds out what holds a picture up: the processor (js) or the graphics chip. After tools/look/go.js: await import('/tools/look/ab.js'), then await A.scales()
const ff = window.ff, S = window.S, st = ff.stage, P = st.pipe, c = st.gl.getContext(), px = new Uint8Array(4);
const mid = (a) => [...a].sort((x, y) => x - y)[a.length >> 1], wait = (ms) => new Promise((r) => setTimeout(r, ms)), flush = () => c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px);
const low = (a) => [...a].sort((x, y) => x - y)[a.length >> 2]; // the calm quarter: other programs only ever make it slower
/** One picture at a time: how long the processor needs to describe it, and how long until it is painted. Waiting for the chip after every picture keeps the two apart. */
const one = (n) => { const js = [], all = []; for (let i = 0; i < n; i++) { const t = performance.now(); ff.loop.advance(1 / 60); const a = performance.now(); flush(); const b = performance.now(); js.push(a - t); all.push(b - t); } return [mid(js), mid(all)]; };
window.A = {
  mid, one, wait,
  /** list = { name: () => switch to it }. js = processor, all = until painted, run = in a stream of pictures as in the game. */
  async ab(list, spots = ['street', 'bridge', 'ridge'], rounds = 4, n = 6) {
    st.auto.enabled = false; P.setScale(P.q.scale); /* it may have been lowered while loading */ const out = {}, tot = {}; for (const k of spots) { S.go(k); const r = {}; for (let q = 0; q < rounds; q++) { const names = Object.keys(list); if (q % 2) names.reverse(); for (const a of names) { list[a](); S.T(2); const [js, all] = one(n), run = S.T(n), o = (r[a] ??= { js: [], all: [], run: [] }); o.js.push(js); o.all.push(all); o.run.push(run); o.calls = st.info.calls; o.Mtris = +(st.info.tris / 1e6).toFixed(2); } await wait(0); }
      out[k] = Object.fromEntries(Object.entries(r).map(([a, o]) => { const v = { js: +low(o.js).toFixed(1), all: +low(o.all).toFixed(1), run: +low(o.run).toFixed(1), calls: o.calls, Mtris: o.Mtris }, s = (tot[a] ??= { js: 0, all: 0, run: 0 }); for (const w in s) s[w] += v[w] / spots.length; return [a, Object.values(v).join(' / ')]; })); }
    out.mean = Object.fromEntries(Object.entries(tot).map(([a, s]) => [a, Object.values(s).map((v) => v.toFixed(2)).join(' / ')])); return out;
  },
  scales: (list = [1.5, 1, 0.55, 0.2], spots, rounds) => A.ab(Object.fromEntries(list.map((s) => [String(s), () => P.setScale(s)])), spots, rounds).then((r) => { P.setScale(1); return r; }),
};
