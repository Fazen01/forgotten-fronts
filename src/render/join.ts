import * as THREE from 'three';
/** Several shapes made into one, so that they cost one order to the graphics chip and not one each. The corners stay the same, moved to where the matrix puts them; only what every shape has is kept. */
export function join(list: { geo: THREE.BufferGeometry; m?: THREE.Matrix4 }[]): THREE.BufferGeometry {
  const keys = Object.keys(list[0].geo.attributes).filter((k) => list.every((l) => l.geo.attributes[k])), total = list.reduce((s, l) => s + l.geo.attributes.position.count, 0), out = new THREE.BufferGeometry(), v = new THREE.Vector3(), nm = new THREE.Matrix3();
  for (const k of keys) {
    const a0 = list[0].geo.attributes[k], S = a0.itemSize, whole = k === 'skinIndex', arr = whole ? new Uint16Array(total * S) : new Float32Array(total * S); let o = 0;
    for (const { geo, m } of list) { const a = geo.attributes[k]; if (m && k === 'normal') nm.getNormalMatrix(m); for (let i = 0; i < a.count; i++, o += S) { if (m && k === 'position') v.fromBufferAttribute(a, i).applyMatrix4(m).toArray(arr, o); else if (m && k === 'normal') v.fromBufferAttribute(a, i).applyMatrix3(nm).normalize().toArray(arr, o); else for (let c = 0; c < S; c++) arr[o + c] = a.getComponent(i, c); } }
    out.setAttribute(k, new THREE.BufferAttribute(arr, S));
  }
  const idx: number[] = []; let base = 0; for (const { geo } of list) { const x = geo.index, n = geo.attributes.position.count; if (x) for (let i = 0; i < x.count; i++) idx.push(x.getX(i) + base); else for (let i = 0; i < n; i++) idx.push(i + base); base += n; }
  out.setIndex(idx); return out;
}
/** Joins the pieces of a model that never move by themselves, each to the moving piece it sits on, or to one body. Returns the shapes it made. The pieces are taken out of the model, but keep their own place for whoever asks. */
export function solder(root: THREE.Object3D, mat: THREE.Material, moves: (name: string) => boolean): THREE.BufferGeometry[] {
  const by = new Map<THREE.Object3D, THREE.Mesh[]>(), made: THREE.BufferGeometry[] = [], simple = (o: THREE.Object3D) => (o as THREE.Mesh).isMesh && (o as THREE.Mesh).material === mat && !(o as THREE.SkinnedMesh).isSkinnedMesh;
  root.traverse((o) => { if (o === root || !simple(o) || moves(o.name)) return; let on = o.parent!; while (on !== root && !moves(on.name)) { if (!simple(on)) return; on = on.parent!; } const l = by.get(on); if (l) l.push(o as THREE.Mesh); else by.set(on, [o as THREE.Mesh]); });
  for (const [on, list] of by) {
    const own = on !== root && simple(on) ? (on as THREE.Mesh) : null; if (list.length + (own ? 1 : 0) < 2) continue; if (list.some((o) => o.children.some((c) => !list.includes(c as THREE.Mesh)))) continue; // carries something else: leave it
    const inside = (o: THREE.Object3D) => { const m = new THREE.Matrix4(); for (let q: THREE.Object3D = o; q !== on; q = q.parent!) { q.updateMatrix(); m.premultiply(q.matrix); } return m; }, geo = join([...(own ? [{ geo: own.geometry }] : []), ...list.map((o) => ({ geo: o.geometry, m: inside(o) }))]); made.push(geo);
    if (own) own.geometry = geo; else { const like = list[0], one = new THREE.Mesh(geo, mat); one.name = 'body'; one.castShadow = like.castShadow; one.receiveShadow = like.receiveShadow; one.frustumCulled = like.frustumCulled; on.add(one); }
    for (const o of list) o.removeFromParent();
  }
  return made;
}
