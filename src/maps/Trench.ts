import { clamp01, lerp, smoothstep } from '../core/math';
/** Trenches: walls that meet at every bend and junction, posts in the corners, and one unbroken bank of snow that follows the real ground. */
type P2 = [number, number]; type Net = P2[]; type Ground = (x: number, z: number) => number;
/** Half the width between the walls. */
export const HALF = 1.02;
/** How long the ramps are at the open ends, and how far in the walls begin. */
const RAMP = 4.2, CUT = 1.1;
interface Seg { a: P2; b: P2; dx: number; dz: number; l: number; net: number; i: number }
export interface Bank { /** Where the numbers in pos count from. */ at: P2; pos: Float32Array; normal: Float32Array; /** 0..1, less daylight under the edge. */ light: Float32Array; /** 0..1, how much it should look like the ground it runs out into. */ edge: Float32Array; index: Uint32Array }
export interface TrenchPart { n: string; x: number; z: number; yaw: number }
const segs = (nets: Net[]) => nets.flatMap((n, net) => n.slice(1).map((b, i): Seg => { const a = n[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return { a, b, dx: (b[0] - a[0]) / l, dz: (b[1] - a[1]) / l, l, net, i }; }));
const near = (s: Seg, x: number, z: number) => { const t = Math.min(s.l, Math.max(0, (x - s.a[0]) * s.dx + (z - s.a[1]) * s.dz)); return Math.hypot(x - s.a[0] - s.dx * t, z - s.a[1] - s.dz * t); };
const nearest = (S: Seg[], x: number, z: number) => { let d = 1e9; for (const s of S) d = Math.min(d, near(s, x, z)); return d; };
/** Ends that lead out into the open instead of into another trench. */
export function openEnds(nets: Net[]): P2[] { const S = segs(nets); return nets.flatMap((n, k) => [n[0], n[n.length - 1]].filter(([x, z]) => nearest(S.filter((s) => s.net !== k), x, z) > 1.5)); }
/** 0 at an open end, 1 where the trench has its full depth. */
export const deep = (ends: P2[], x: number, z: number) => { let k = 1; for (const [a, b] of ends) k = Math.min(k, smoothstep(0, RAMP, Math.hypot(x - a, z - b))); return k; };

/** One straight stretch of wall. n = away from the trench, t0..t1 = from where to where along the segment. */
interface Run { s: Seg; nx: number; nz: number; t0: number; t1: number; /** What happens at each end: how far the trench turns there (more than 0 = the wall goes round the outside of the bend). */ turn: [number, number]; open: [boolean, boolean] }
function runs(nets: Net[], S: Seg[]): Run[] {
  const out: Run[] = []; for (const s of S) for (const side of [1, -1]) {
    const nx = -s.dz * side, nz = s.dx * side, net = nets[s.net], mates = S.filter((o) => o.net === s.net), prev = mates.find((o) => o.i === s.i - 1), next = mates.find((o) => o.i === s.i + 1), bend = (p: Seg, q: Seg) => side * Math.atan2(p.dx * q.dz - p.dz * q.dx, p.dx * q.dx + p.dz * q.dz);
    const others = S.filter((o) => o !== s && o !== prev && o !== next), a = prev ? bend(prev, s) : 0, b = next ? bend(s, next) : 0, free = (e: P2) => nearest(S.filter((o) => o.net !== s.net), e[0], e[1]) > 1.5, oa = !prev && free(net[0]), ob = !next && free(net[net.length - 1]);
    const from = prev ? HALF * Math.tan(a / 2) : oa ? CUT : 0, to = s.l - (next ? HALF * Math.tan(b / 2) : ob ? CUT : 0), clear = (t: number) => nearest(others, s.a[0] + s.dx * t + nx * HALF, s.a[1] + s.dz * t + nz * HALF) > HALF - 0.004;
    const N = Math.max(1, Math.ceil((to - from) / 0.02)); let start = -1; for (let i = 0; i <= N + 1; i++) { const t = from + ((to - from) * i) / N, ok = i <= N && clear(t); if (ok && start < 0) start = i; if (!ok && start >= 0) { const t0 = from + ((to - from) * start) / N, t1 = from + ((to - from) * (i - 1)) / N; if (t1 - t0 > 0.12) out.push({ s, nx, nz, t0, t1, turn: [start ? 1.5 : a, i <= N ? 1.5 : b], open: [!start && oa, i > N && ob] }); start = -1; } }
  } return out;
}
/** Walls, corner posts and duckboards. */
export function trenchParts(nets: Net[]): TrenchPart[] {
  const S = segs(nets), out: TrenchPart[] = [], ends = openEnds(nets), posts: P2[] = [], R = runs(nets, S);
  for (const r of R) { const { s, nx, nz } = r, kind = s.i % 2 ? 'trenchboards' : 'trench', L = r.t1 - r.t0, yaw = Math.atan2(-s.dz, s.dx) + (nx * -s.dz + nz * s.dx < 0 ? Math.PI : 0) + Math.PI, put = (n: string, t: number, off = 0) => out.push({ n, x: s.a[0] + s.dx * t + nx * (HALF + off), z: s.a[1] + s.dz * t + nz * (HALF + off), yaw });
    // long and short pieces that cover the stretch exactly; what is too much is spread over the joints, or pushed into the earth where the wall goes round the outside of a bend
    let n = Math.max(1, Math.ceil(L - 0.06)); const list: number[] = []; if (n === 2 && L < 1.9) list.push(1, 1); else { while (n >= 2) { list.push(2); n -= 2; } if (n) list.splice(list.length >> 1, 0, 1); }
    const sum = list.reduce((p, q) => p + q, 0), over = sum - L, lap = list.length > 1 ? over / (list.length - 1) : 0; let t = r.t0 - (list.length > 1 ? 0 : r.turn[0] < -0.05 ? over : r.turn[1] < -0.05 ? 0 : over / 2); list.forEach((w, i) => { put(w > 1 ? kind : kind + '_s', t + w / 2, i % 2 ? 0.014 : 0); t += w - lap; });
    for (const e of [r.t0, r.t1]) { const p: P2 = [s.a[0] + s.dx * e + nx * (HALF - 0.01), s.a[1] + s.dz * e + nz * (HALF - 0.01)]; if (!posts.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 0.3)) { posts.push(p); out.push({ n: 'trenchpost', x: p[0], z: p[1], yaw: posts.length * 1.7 }); } } }
  for (const s of S) { const cut = (v: P2, o?: Seg) => { if (!o) return ends.some(([x, z]) => x === v[0] && z === v[1]) ? RAMP * 0.86 : 1.15; const c = Math.min(1, Math.max(-1, s.dx * o.dx + s.dz * o.dz)); return 0.05 + 0.42 * Math.tan(Math.acos(c) / 2); }, a = cut(s.a, S.find((o) => o.net === s.net && o.i === s.i - 1)), b = cut(s.b, S.find((o) => o.net === s.net && o.i === s.i + 1)), L = s.l - a - b, n = Math.floor(L / 2.03); for (let i = 0; i < n; i++) { const t = a + (L * (i + 0.5)) / n; out.push({ n: 'duckboard', x: s.a[0] + s.dx * t, z: s.a[1] + s.dz * t, yaw: Math.atan2(-s.dz, s.dx) + Math.PI / 2 }); } }
  return out;
}
/** Rows of the bank: distance from the wall and height over the old ground. The first two hang out over the wall a little. */
const ROWS: [number, number][] = [[0.07, -0.1], [-0.05, -0.05], [-0.09, 0.03], [-0.03, 0.11], [0.2, 0.17], [0.6, 0.19], [1.05, 0.13], [1.55, 0.06], [2.05, 0.02], [2.6, -0.05]], LAST = ROWS.length - 1;
/** Snow bank along the walls. top = the ground before digging, ground = as it is now, wave = smooth noise. */
export function snowBanks(nets: Net[], top: Ground, ground: Ground, wave: (x: number, z: number, seed: number) => number): Bank[] {
  const S = segs(nets), R = runs(nets, S), profile = (w: number) => { for (let i = 1; i <= LAST; i++) if (w <= ROWS[i][0]) { if (i < 3) continue; const [a, p] = ROWS[i - 1], [b, q] = ROWS[i]; return lerp(p, q, clamp01((w - a) / (b - a))); } return ROWS[LAST][1]; };
  return nets.map((net, k) => {
    const at = net[net.length >> 1], pos: number[] = [], light: number[] = [], edges: number[] = [], index: number[] = [], known = new Map<string, number>();
    const vert = (x: number, y: number, z: number, l: number, e: number) => { const id = `${Math.round(x * 200)},${Math.round(y * 200)},${Math.round(z * 200)}`; let i = known.get(id); if (i === undefined) { known.set(id, (i = light.length)); pos.push(x - at[0], y, z - at[1]); light.push(l); edges.push(e); } return i; };
    for (const r of R) { if (r.s.net !== k) continue; const { s } = r;
      // cross-sections along the wall: [distance along, direction outward, share of the ramp end]
      const cuts: { t: number; nx: number; nz: number; out: number }[] = [], add = (t: number, a = 0, out = 0) => { const c = Math.cos(a), q = Math.sin(a); cuts.push({ t, nx: r.nx * c + s.dx * q, nz: r.nz * c + s.dz * q, out }); };
      const fan = (turn: number, sg: number) => { const m = Math.max(1, Math.ceil(-turn / 2 / 0.3)); return Array.from({ length: m }, (_, i) => ((-turn / 2) * (i + 1) * sg) / m); };
      if (r.open[0]) for (const q of [1, 0.75, 0.5, 0.25]) add(r.t0 - 1.5 * q, 0, q); else if (r.turn[0] < -0.02) for (const a of fan(r.turn[0], -1).reverse()) add(r.t0, a);
      const n = Math.max(1, Math.round((r.t1 - r.t0) / 0.5)); for (let i = 0; i <= n; i++) add(lerp(r.t0, r.t1, i / n));
      if (r.open[1]) for (const q of [0.25, 0.5, 0.75, 1]) add(r.t1 + 1.5 * q, 0, q); else if (r.turn[1] < -0.02) for (const a of fan(r.turn[1], 1)) add(r.t1, a);
      const rows = cuts.map((c, i) => { const px = s.a[0] + s.dx * c.t + r.nx * HALF, pz = s.a[1] + s.dz * c.t + r.nz * HALF, inner = i === 0 && r.turn[0] > 0.02 ? -Math.tan(Math.min(1.5, r.turn[0]) / 2) : i === cuts.length - 1 && r.turn[1] > 0.02 ? Math.tan(Math.min(1.5, r.turn[1]) / 2) : 0;
        // never past the middle between two walls: there the bank of the other one takes over
        let far = ROWS[LAST][0]; if (c.out === 0) { const ok = (w: number) => nearest(S, px + c.nx * w, pz + c.nz * w) - HALF > w - 0.05; if (!ok(far)) { let lo = 0; for (let q = 0; q < 12; q++) { const m = (lo + far) / 2; if (ok(m)) lo = m; else far = m; } far = lo; } }
        return ROWS.map(([w0, h0], j) => { const w = j < 3 ? w0 : Math.min(w0, far), slide = w < 0 ? -w * inner : 0, x = px + c.nx * w + s.dx * slide, z = pz + c.nz * w + s.dz * slide, g = ground(x, z), wob = 0.75 + 0.5 * wave(x / 1.7, z / 1.7, 41) + 0.25 * wave(x / 0.6, z / 0.6, 42), h = j < 3 ? h0 : profile(w) * (h0 > 0 ? wob : 1), base = top(x, z), edge = smoothstep(1.7, 2.6, w);
          let y = lerp(base + h, Math.min(g, base) - 0.07, edge); if (c.out) y = j < 3 ? Math.min(y, g) - 0.08 : lerp(y, g - 0.08, smoothstep(0, 0.95, c.out)); return vert(x, y, z, j === 0 ? 0.35 : j === 1 ? 0.6 : 1, j < 3 ? 0 : Math.max(smoothstep(1, 2, w), smoothstep(0, 0.6, c.out))); }); });
      const flip = r.nx * s.dz - r.nz * s.dx < 0; for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j < LAST; j++) { const a = rows[i][j], b = rows[i + 1][j], c = rows[i + 1][j + 1], d = rows[i][j + 1]; for (const [u, v, w] of [[a, b, c], [a, c, d]]) if (u !== v && v !== w && u !== w) { if (flip) index.push(u, w, v); else index.push(u, v, w); } } }
    const P = Float32Array.from(pos), normal = new Float32Array(P.length), I = Uint32Array.from(index); for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3], ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; for (const o of [a, b, c]) { normal[o] += nx; normal[o + 1] += ny; normal[o + 2] += nz; } }
    for (let i = 0; i < normal.length; i += 3) { const l = Math.hypot(normal[i], normal[i + 1], normal[i + 2]) || 1; normal[i] /= l; normal[i + 1] /= l; normal[i + 2] /= l; const e = edges[i / 3]; if (!e) continue; // out at the edge it catches the light just like the ground there, so no seam shows
      const x = P[i] + at[0], z = P[i + 2] + at[1], gx = ground(x - 1, z) - ground(x + 1, z), gz = ground(x, z - 1) - ground(x, z + 1), gl = Math.hypot(gx, 2, gz), a = lerp(normal[i], gx / gl, e), b = lerp(normal[i + 1], 2 / gl, e), c = lerp(normal[i + 2], gz / gl, e), m = Math.hypot(a, b, c) || 1; normal[i] = a / m; normal[i + 1] = b / m; normal[i + 2] = c / m; }
    return { at, pos: P, normal, light: Float32Array.from(light), edge: Float32Array.from(edges), index: I };
  });
}
