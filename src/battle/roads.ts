import type { V3 } from '../core/math';
interface Node { x: number; z: number; road: number; links: number[]; /** Trouble met here: wrecks, a broken bridge. Fades. */ bad: number }
/** The roads as a net for tanks, so they always find a way that a tank can drive. */
export class RoadNet {
  readonly nodes: Node[] = [];
  constructor(roads: readonly (readonly { x: number; z: number }[])[], gap = 2.5) {
    roads.forEach((r, k) => { let last = -1, lx = 1e9, lz = 1e9; r.forEach((m, i) => { if (Math.hypot(m.x - lx, m.z - lz) < gap && i < r.length - 1) return; const n = this.nodes.push({ x: m.x, z: m.z, road: k, links: [], bad: 0 }) - 1; if (last >= 0) { this.nodes[last].links.push(n); this.nodes[n].links.push(last); } last = n; lx = m.x; lz = m.z; }); });
    for (let i = 0; i < this.nodes.length; i++) for (let j = i + 1; j < this.nodes.length; j++) { const a = this.nodes[i], b = this.nodes[j]; if (a.road !== b.road && Math.hypot(a.x - b.x, a.z - b.z) < 4.5) { a.links.push(j); b.links.push(i); } }
  }
  nearest(x: number, z: number) { let b = 0, bd = Infinity; this.nodes.forEach((n, i) => { const d = (n.x - x) ** 2 + (n.z - z) ** 2; if (d < bd) { bd = d; b = i; } }); return b; }
  /** Something is in the way around here. */
  trouble(x: number, z: number, r = 7, much = 120) { for (const n of this.nodes) if (Math.hypot(n.x - x, n.z - z) < r) n.bad += much; }
  forget(dt: number) { for (let i1 = 0, L1 = this.nodes; i1 < L1.length; i1++) { const n = L1[i1]; if (n.bad > 0) n.bad = Math.max(0, n.bad - dt * 0.8); } }
  /** taste: how gladly each road is taken, 1 = like any other, 2 = as if it were twice as long. */
  path(from: V3, to: { x: number; z: number }, taste: readonly number[] = []): { x: number; z: number }[] {
    const N = this.nodes, s = this.nearest(from.x, from.z), e = this.nearest(to.x, to.z), cost = new Float64Array(N.length).fill(Infinity), back = new Int32Array(N.length).fill(-1), open = new Set([s]), done = new Uint8Array(N.length); cost[s] = 0;
    while (open.size) { let c = -1; for (const i of open) if (c < 0 || cost[i] < cost[c]) c = i; open.delete(c); if (c === e) break; done[c] = 1; for (const l of N[c].links) { if (done[l]) continue; const w = cost[c] + Math.hypot(N[l].x - N[c].x, N[l].z - N[c].z) * (taste[N[l].road] ?? 1) + N[l].bad; if (w < cost[l]) { cost[l] = w; back[l] = c; open.add(l); } } }
    if (cost[e] === Infinity) return []; const out: { x: number; z: number }[] = []; for (let i = e; i >= 0; i = back[i]) out.push({ x: N[i].x, z: N[i].z }); out.reverse();
    // starting beside the road: join it further on instead of driving back to the very nearest spot
    const D = (p: { x: number; z: number }) => Math.hypot(p.x - from.x, p.z - from.z); if (out.length > 3 && D(out[0]) > 6) { let run = 0, k = 0, best = D(out[0]) * 1.4; for (let i = 1; i < out.length - 1 && run < 34; i++) { run += Math.hypot(out[i].x - out[i - 1].x, out[i].z - out[i - 1].z); const s = D(out[i]) * 1.4 - run; if (s < best) { best = s; k = i; } } out.splice(0, k); } return out;
  }
}
