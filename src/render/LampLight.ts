/** A lamp in a room, in the building's own space. */
export interface Light { x: number; y: number; z: number; on: boolean }
/** The light of all lamps is painted into the rooms beforehand, as one number for every corner of every surface. When a lamp goes out, only its own share may go. This works out for each corner which lamps reach it (walls stand in the way of some): the group of lamps whose light adds up to what was painted there. src and out hold four bytes per corner, the light in the last one. */
export function unlight(pos: ArrayLike<number>, nor: ArrayLike<number>, src: Uint8Array, lights: Light[]) {
  const out = src.slice(), n = src.length / 4, L = lights.length, c = new Float64Array(L), id = new Int32Array(L); if (!L || lights.every((l) => l.on)) return out;
  for (let i = 0; i < n; i++) {
    const was = src[i * 4 + 3]; if (!was) continue; const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], nx = nor[i * 4] / 127, ny = nor[i * 4 + 1] / 127, nz = nor[i * 4 + 2] / 127, t = was / 255; let k = 0, dark = false;
    for (let j = 0; j < L; j++) { const l = lights[j], dx = l.x - x, dy = l.y - y, dz = l.z - z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d >= 7.05) continue; const v = d < 0.16 ? 0.55 : ((Math.max(0, (nx * dx + ny * dy + nz * dz) / d) * 0.85 + 0.15) * 1.25) / (1 + (d / 1.5) ** 2); if (v < 0.004) continue; let q = k++; while (q > 0 && c[q - 1] < v) { c[q] = c[q - 1]; id[q] = id[q - 1]; q--; } c[q] = v; id[q] = j; if (!l.on) dark = true; }
    if (!dark) continue; if (k > 6) k = 6; let best = 0, miss = 1e9; for (let m = 1; m < 1 << k; m++) { let s = 0, w = 0; for (let q = 0; q < k; q++) if (m & (1 << q)) { s += c[q]; w++; } const e = Math.abs(Math.min(1, s) - t) + w * 0.002; if (e < miss) { miss = e; best = m; } }
    let all = 0, lit = 0; for (let q = 0; q < k; q++) if (best & (1 << q)) { all += c[q]; if (lights[id[q]].on) lit += c[q]; } if (all > 0) out[i * 4 + 3] = Math.round(Math.min(1, lit) * 255 * Math.min(1, t / Math.min(1, all)));
  } return out;
}
