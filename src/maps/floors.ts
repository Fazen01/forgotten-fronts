/** Floors above each other, worked out once from what really stands on a map and kept as runs of cells: [row, first cell, how many, height in decimetres]. */
export interface Floors { size: number; cell: number; runs: number[][] }
/** The heights of all upper floors at a spot, for NavGrid. */
export function floorsOf(f: Floors) {
  let at: Map<number, number[]> | null = null; const n = Math.floor(f.size / f.cell);
  return (x: number, z: number): number[] => { if (!at) { at = new Map(); for (const [j, i, l, h] of f.runs) for (let k = 0; k < l; k++) { const c = j * n + i + k, o = at.get(c); if (o) o.push(h / 10); else at.set(c, [h / 10]); } } return at.get(Math.floor((z + f.size / 2) / f.cell) * n + Math.floor((x + f.size / 2) / f.cell)) ?? []; };
}
