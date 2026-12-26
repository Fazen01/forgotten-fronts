/** Reads the files that tools/clay/bake.ts writes: blocks of triangles with their light. */
export interface ClayLump { key: string; pos: Float32Array; nor: Int8Array; /** Which name on the list, light, sky, warm light from sunny walls. */ surf: Uint8Array; idx: Uint32Array }
export function unpack(b: ArrayBuffer): { names: string[]; lumps: ClayLump[] } {
  const n = new Uint32Array(b, 0, 1)[0], head = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))) as { names: string[]; lumps: { key: string; v: number; i: number }[] }; let o = 4 + n; const take = <T>(K: new (b: ArrayBuffer, o: number, n: number) => T, size: number, k: number) => { const a = new K(b, o, k); o += Math.ceil((k * size) / 4) * 4; return a; };
  return { names: head.names, lumps: head.lumps.map((l) => ({ key: l.key, pos: take(Float32Array, 4, l.v * 3), nor: take(Int8Array, 1, l.v * 4), surf: take(Uint8Array, 1, l.v * 4), idx: take(Uint32Array, 4, l.i) })) };
}
