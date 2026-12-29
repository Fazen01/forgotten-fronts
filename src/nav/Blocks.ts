import type { Region } from '../physics/Destruction';
import type { Lay, NavGrid } from './NavGrid';
const DX = [1, 1, 0, -1, -1, -1, 0, 1], DZ = [0, 1, 1, 1, 0, -1, -1, -1], NONE = 255, SIDE = 4;
/** The bots' map drawn coarsely, for ways that take everything into account: blocks of 4 x 4 squares. Where a wall or a storey divides a block, each part counts for itself. A long way is looked for here first, and then only a strip along it is searched square by square. */
export class Blocks {
  readonly n: number; /** Which part of its block a square belongs to. */ private part: Uint8Array; /** The square in the middle of a part, -1 = there is no such part. */ private rep: Int32Array; /** Mean cost of walking there, x 16. */ private pay: Uint8Array; /** For each of the eight neighbours: with which of its parts this one is joined, a bit for each. */ private links: Uint8Array; /** How many parts a block may have: more where floors lie on top of each other. */ private most: number;
  private g: Float32Array; private from: Int32Array; private stamp: Uint32Array; private closed: Uint32Array; private strip: Uint32Array; private run = 0; private heap: number[] = []; private prio: number[] = []; private at = 0; private phase = 0; private goal = -1; private lay: Lay | null = null; private dw = 0; private sw = 1; private hw = 1; private typical = 1; expanded = 0; ready = false;
  /** Which parts one can walk between: all with the same number. */ private zone: Uint16Array; private spare: Uint16Array; /** The numbering under way. */ private count: { c: number; z: number; size: number; big: number; main: number; todo: number[]; zone: Uint16Array } | null = null; private main = 0; private stale = false; /** For the tests. */ zones = 0;
  /** The strip found last carries this number. */ private band = 0; /** A search is under way: from where. */ private busy = -1;
  constructor(private nav: NavGrid) { this.n = Math.ceil(nav.n / SIDE); this.most = nav.storeys ? 8 : 4; const b = this.n * this.n * this.most; this.part = new Uint8Array(nav.size).fill(NONE); this.rep = new Int32Array(b).fill(-1); this.pay = new Uint8Array(b); this.links = new Uint8Array(b * 8); this.zone = new Uint16Array(b); this.spare = new Uint16Array(b); this.g = new Float32Array(b); this.from = new Int32Array(b); this.stamp = new Uint32Array(b); this.closed = new Uint32Array(b); this.strip = new Uint32Array(b); }
  /** Get to know the map for some milliseconds. False = done. */
  work(ms: number) { const end = performance.now() + ms, c = this.n * this.n; while (!this.ready && performance.now() < end) for (let k = 0; k < 64 && !this.ready; k++) { if (this.at < c) { if (this.phase) this.join(this.at++); else this.divide(this.at++); } else if (this.phase) { if (!this.label(200)) continue; this.ready = true; let s = 0, m = 0; for (let i = 0; i < this.rep.length; i += 3) if (this.rep[i] >= 0) { s += this.pay[i] / 16; m++; } this.typical = m ? s / m : 1; } else { this.phase = 1; this.at = 0; } } return !this.ready; }
  /** The squares of a block, also those on upper floors. */
  private cells(b: number) { const { nav, n } = this, x0 = (b % n) * SIDE, z0 = ((b / n) | 0) * SIDE, o: number[] = []; for (let z = z0; z < Math.min(nav.n, z0 + SIDE); z++) for (let x = x0; x < Math.min(nav.n, x0 + SIDE); x++) { const q = z * nav.n + x; o.push(q); if (nav.storeys) { const s = nav.over(q); for (let k = 0; k < s.length; k++) o.push(s[k]); } } return o; }
  private divide(b: number) {
    const { nav, part, n, most: M } = this, l = this.cells(b), parts: number[][] = []; for (let i = 0; i < l.length; i++) part[l[i]] = NONE; const N = nav.n, x0 = (b % n) * SIDE, z0 = ((b / n) | 0) * SIDE, todo: number[] = [];
    for (let i = 0; i < l.length; i++) { const c = l[i]; if (part[c] !== NONE || !nav.cost[c]) continue; const k = parts.length, mine = [c]; part[c] = k; todo.push(c); while (todo.length) { const u = todo.pop()!, f = nav.flat(u), x = f % N, z = (f / N) | 0; for (let d = 0; d < 8; d++) { const X = x + DX[d], Z = z + DZ[d]; if (X < x0 || Z < z0 || X >= x0 + SIDE || Z >= z0 + SIDE || X >= N || Z >= N) continue; const v = nav.on(u, Z * N + X, d); if (v < 0 || part[v] !== NONE) continue; part[v] = k; mine.push(v); todo.push(v); } } parts.push(mine); }
    if (parts.length > M) { const s = parts.map((p, i) => [p, i] as const).sort((p, q) => q[0].length - p[0].length); s.forEach(([p], i) => { for (let q = 0; q < p.length; q++) part[p[q]] = i < M ? i : NONE; }); parts.splice(0, parts.length, ...s.slice(0, M).map((q) => q[0])); }
    for (let k = 0; k < M; k++) { const p = parts[k], id = b * M + k; if (!p) { this.rep[id] = -1; continue; } let x = 0, z = 0, s = 0; for (let i = 0; i < p.length; i++) { const c = p[i], f = nav.flat(c); x += f % N; z += (f / N) | 0; s += nav.cost[c]; } x /= p.length; z /= p.length; let best = p[0], bd = 1e9; for (let i = 0; i < p.length; i++) { const c = p[i], f = nav.flat(c), d = ((f % N) - x) ** 2 + (((f / N) | 0) - z) ** 2; if (d < bd) { bd = d; best = c; } } this.rep[id] = best; this.pay[id] = Math.min(255, s / p.length); }
  }
  private join(b: number) {
    const { nav, part, n, most: M } = this, N = nav.n, x0 = (b % n) * SIDE, z0 = ((b / n) | 0) * SIDE; this.links.fill(0, b * M * 8, (b + 1) * M * 8);
    const l = this.cells(b); for (let i = 0; i < l.length; i++) { const u = l[i]; if (part[u] === NONE) continue; const f = nav.flat(u), x = f % N, z = (f / N) | 0; if (x > x0 && z > z0 && x < x0 + SIDE - 1 && z < z0 + SIDE - 1) continue; for (let d = 0; d < 8; d++) { const X = x + DX[d], Z = z + DZ[d]; if (X < 0 || Z < 0 || X >= N || Z >= N || (X >= x0 && Z >= z0 && X < x0 + SIDE && Z < z0 + SIDE)) continue; const v = nav.on(u, Z * N + X, d); if (v < 0 || part[v] === NONE) continue; const bx = ((X / SIDE) | 0) - b % n, bz = ((Z / SIDE) | 0) - ((b / n) | 0); for (let e = 0; e < 8; e++) if (DX[e] === bx && DZ[e] === bz) this.links[(b * M + part[u]) * 8 + e] |= 1 << part[v]; } }
  }
  /** Number everything one can walk between. A roof without stairs or the top of a table gets a number of its own. */
  private label(/** So many parts at most in one go; false = there is more to do. */ left: number): boolean {
    const { rep, links, n, most: M } = this, step = DX.map((x, k) => DZ[k] * n + x); let j = this.count; if (!j) { this.stale = false; this.spare.fill(0); j = this.count = { c: 0, z: 0, size: 0, big: 0, main: 0, todo: [], zone: this.spare }; } const { zone, todo } = j;
    for (;;) {
      while (todo.length) { if (!left--) return false; const u = todo.pop()!, b = (u / M) | 0; j.size++; for (let k = 0; k < 8; k++) { let m = links[u * 8 + k]; for (let v = (b + step[k]) * M; m; v++, m >>= 1) if (m & 1 && rep[v] >= 0 && !zone[v]) { zone[v] = j.z; todo.push(v); } } }
      if (j.size > j.big) { j.big = j.size; j.main = j.z; } j.size = 0; while (j.c < rep.length && (rep[j.c] < 0 || zone[j.c])) j.c++; if (j.c >= rep.length) break; if (j.z < 65535) j.z++; zone[j.c] = j.z; todo.push(j.c);
    }
    this.spare = this.zone; this.zone = zone; this.main = j.main; this.zones = j.z; this.count = null; return true;
  }
  /** After something was destroyed there may be new ways. */
  relabel(left = 1e9) { return this.ready && (this.stale || !!this.count) && this.label(left); }
  /** Is there something to number again? */ get dirty() { return this.ready && (this.stale || !!this.count); }
  /** Can nobody walk to this square from the rest of the map? */
  cut(c: number) { if (!this.ready) return false; const k = this.node(c); return k >= 0 && this.zone[k] > 0 && this.zone[k] !== this.main; }
  /** Something was destroyed here, and the fine map has been put right already. */
  patch(r: Region) { if (!this.ready) return; this.stale = true; this.count = null; const { nav, n } = this, a = nav.index(r.x0 - 1, r.z0 - 1), b = nav.index(r.x1 + 1, r.z1 + 1), x0 = Math.floor((a % nav.n) / SIDE), x1 = Math.floor((b % nav.n) / SIDE), z0 = Math.floor(((a / nav.n) | 0) / SIDE), z1 = Math.floor(((b / nav.n) | 0) / SIDE); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) this.divide(z * n + x); for (let z = Math.max(0, z0 - 1); z <= Math.min(n - 1, z1 + 1); z++) for (let x = Math.max(0, x0 - 1); x <= Math.min(n - 1, x1 + 1); x++) this.join(z * n + x); }
  private node(c: number) { const { nav, part } = this; if (part[c] === NONE) return -1; const f = nav.flat(c), x = f % nav.n, z = (f / nav.n) | 0; return (((z / SIDE) | 0) * this.n + ((x / SIDE) | 0)) * this.most + part[c]; }
  /** Is this square in the strip found last? */
  inside(c: number) { const k = this.node(c); return k >= 0 && this.strip[k] === this.band; }
  /** Look for a way between two squares. False: it cannot be done here. */
  begin(s: number, e: number, lay: Lay, danger: number, surface: number) { const a = this.node(s), b = this.node(e); if (!this.ready || a < 0 || b < 0 || a === b) return false; this.goal = b; this.lay = lay; this.dw = danger; this.sw = surface; this.hw = 1.1 * (1 + (this.typical - 1) * surface + lay.least); this.expanded = 0; this.set(a); return true; }
  private set(a: number) { this.busy = a; this.run++; this.heap.length = this.prio.length = 0; this.g[a] = 0; this.from[a] = -1; this.stamp[a] = this.run; this.push(a, 0); }
  /** 1 = found, and the strip is marked, -1 = there is none, 0 = not finished. */
  search(max: number): 1 | 0 | -1 {
    const { nav, n, run, rep, goal, links, most: M } = this, N = nav.n, lay = this.lay!, G = nav.flat(rep[goal]), gx = G % N, gz = (G / N) | 0;
    while (max-- > 0) {
      if (!this.heap.length) { this.busy = -1; return -1; } const c = this.pop(); if (this.closed[c] === run) continue; this.closed[c] = run; this.expanded++; if (c === goal) { this.busy = -1; this.mark(goal); return 1; }
      const b = (c / M) | 0, bx = b % n, bz = (b / n) | 0, gc = this.g[c], f = nav.flat(rep[c]), x = f % N, z = (f / N) | 0;
      for (let k = 0; k < 8; k++) { let m = links[c * 8 + k]; for (let v = ((bz + DZ[k]) * n + bx + DX[k]) * M; m; v++, m >>= 1) { if (!(m & 1)) continue; const r = rep[v]; if (r < 0 || this.closed[v] === run) continue; const h = nav.flat(r), X = h % N, Z = (h / N) | 0, dx = X - x, dz = Z - z, up = nav.floor[r] - nav.floor[rep[c]], y = nav.floor[r], a = lay.cost(X, Z, y), e = lay.cost(X ^ 2, Z ^ 2, y);
        const ng = gc + (Math.sqrt(dx * dx + dz * dz) + 0.3) * (1 + (this.pay[v] / 16 - 1) * this.sw + (up > 1 ? 0.8 : 0) + nav.danger[r] * this.dw + (a < e ? a * 0.65 + e * 0.35 : e * 0.65 + a * 0.35)); if (this.stamp[v] === run && ng >= this.g[v]) continue; this.stamp[v] = run; this.g[v] = ng; this.from[v] = c; const u = Math.abs(X - gx), w = Math.abs(Z - gz); this.push(v, ng + (u + w - 0.5858 * Math.min(u, w)) * this.hw); } }
    } return 0;
  }
  /** Every place one can walk to from here within that many metres, and how far it is: squares of the fine map, one for each part of a block. */
  around(e: number, most: number): { c: number; d: number }[] {
    const { nav, n, rep, links, most: M } = this, N = nav.n, a = this.node(e), out: { c: number; d: number }[] = []; if (!this.ready || a < 0) return out; const run = ++this.run; this.heap.length = this.prio.length = 0; this.g[a] = 0; this.stamp[a] = run; this.push(a, 0);
    while (this.heap.length) { const c = this.pop(); if (this.closed[c] === run) continue; this.closed[c] = run; const gc = this.g[c]; out.push({ c: rep[c], d: gc }); const b = (c / M) | 0, bx = b % n, bz = (b / n) | 0, f = nav.flat(rep[c]), x = f % N, z = (f / N) | 0;
      for (let k = 0; k < 8; k++) { let m = links[c * 8 + k]; for (let v = ((bz + DZ[k]) * n + bx + DX[k]) * M; m; v++, m >>= 1) { if (!(m & 1)) continue; if (rep[v] < 0 || this.closed[v] === run) continue; const h = nav.flat(rep[v]), ng = gc + Math.hypot((h % N) - x, ((h / N) | 0) - z) * nav.cell; if (ng > most || (this.stamp[v] === run && ng >= this.g[v])) continue; this.stamp[v] = run; this.g[v] = ng; this.push(v, ng); } } }
    if (this.busy >= 0) this.set(this.busy); /* somebody's way was being looked for: once more from the beginning */ return out;
  }
  /** The blocks of the way and everything joined with them. */
  private mark(e: number) { const { n, strip, links, most: M } = this, run = (this.band = this.run); for (let c = e; c >= 0; c = this.from[c]) { strip[c] = run; const b = (c / M) | 0, bx = b % n, bz = (b / n) | 0; for (let k = 0; k < 8; k++) { let m = links[c * 8 + k]; for (let v = ((bz + DZ[k]) * n + bx + DX[k]) * M; m; v++, m >>= 1) if (m & 1) strip[v] = run; } } }
  private push(v: number, p: number) { const h = this.heap, q = this.prio; let i = h.length; h.push(v); q.push(p); while (i > 0) { const u = (i - 1) >> 1; if (q[u] <= p) break; h[i] = h[u]; q[i] = q[u]; i = u; } h[i] = v; q[i] = p; }
  private pop() { const h = this.heap, q = this.prio, r = h[0], v = h.pop()!, p = q.pop()!, n = h.length; if (n) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && q[c + 1] < q[c]) c++; if (q[c] >= p) break; h[i] = h[c]; q[i] = q[c]; i = c; } h[i] = v; q[i] = p; } return r; }
}
