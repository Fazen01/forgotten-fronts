import { Rng } from '../core/Rng';
import type { Destruction, Structure } from './Destruction';
type Box = Structure['pieces'][number]['def']['boxes'][number];
/** Takes away what a fire has eaten: gone = how much of the roof and walls has fallen, most of it on one side. */
export function burnDown(d: Destruction, s: Structure, gone: number, seed: number) {
  s.burnt = true; const r = new Rng(seed * 7 + 3), side = r.range(0, 6.28), cx = Math.cos(side), cz = Math.sin(side), R = Math.max(1, s.radius); if (gone <= 0) return r;
  d.strip(s, (p) => { const k = p.def.kind, lean = ((p.at.x - s.at.x) * cx + (p.at.z - s.at.z) * cz) / R; return k === 'glass' || k === 'door' ? r.chance(0.3 + gone) : k === 'roof' || k === 'beam' ? r.next() < gone * (0.75 + lean * 1.4) : k === 'chimney' ? false : p.box.min.y > 1.8 ? r.next() < gone * (0.5 + lean) : r.next() < gone * (0.22 + lean * 0.5); });
  // ridges and beams that would be left hanging in the air
  for (let q = 0; q < 2; q++) d.strip(s, (p) => { if ((p.def.kind !== 'roof' && p.def.kind !== 'beam') || p.def.boxes.length > 1) return false; const b = p.def.boxes[0].h; if ([b.x, b.y, b.z].sort((i, j) => i - j)[1] > 0.3) return false; const near = [...p.under.map((u) => u[0]), ...p.beside], up = near.filter((i) => s.pieces[i].state === 'ok').length; return up < near.length * 0.7; });
  // things that stood on a floor that is gone, one of several in the same heap
  const near = (a: Box, b: Box) => (['x', 'y', 'z'] as const).every((k) => Math.abs(a.c[k] - b.c[k]) < a.h[k] + b.h[k] + 0.1); d.strip(s, (p) => { if (p.def.kind !== 'panel' || p.def.boxes.length < 2) return false; const B = p.def.boxes, ok = B.map((b) => s.pieces.some((q) => q !== p && q.state === 'ok' && q.def.kind !== 'glass' && q.def.kind !== 'door' && q.def.boxes.some((o) => near(b, o)))); for (let k = 0; k < 3; k++) B.forEach((b, i) => { if (!ok[i]) ok[i] = B.some((o, j) => ok[j] && near(b, o)); }); return ok.includes(false); }); return r;
}
