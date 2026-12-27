import * as THREE from 'three';
/** What three.js keeps for itself and does not describe in its types. */
interface Uniform { setValue(gl: WebGL2RenderingContext, v: unknown): void }
interface Program { getAttributes(): Record<string, { location: number }>; getUniforms(): { map: Record<string, Uniform | undefined> } }
type Attr = THREE.BufferAttribute & { data?: unknown };
type Direct = (cam: THREE.Camera, scene: THREE.Scene | null, geo: THREE.BufferGeometry, mat: THREE.Material, o: THREE.Object3D, group: unknown) => void;
type Inner = { renderBufferDirect: Direct; properties: { get(m: THREE.Material): { currentProgram?: Program } }; info: { update(count: number, mode: number, instances: number): void } };
/** How one thing was drawn last time with one program: as long as nothing about its shape has been replaced, the same order can be given again. */
interface Known { program: Program; geo: THREE.BufferGeometry; vao: WebGLVertexArrayObject | null; index: THREE.BufferAttribute; version: number; type: number; names: string[]; refs: (Attr | null | undefined)[]; /** The bigger list an attribute is a part of. */ data: unknown[]; age: number; times: number }
interface Drawable extends THREE.Mesh { known?: Known[]; isInstancedMesh?: boolean; isSkinnedMesh?: boolean; isBatchedMesh?: boolean; instanceMatrix?: Attr; instanceColor?: Attr | null; morphTexture?: unknown }
/** three.js goes through its whole list of questions for everything it draws, also when the thing before used the very same material, camera and light. In that case only the place and the shape differ, and this gives just those orders. The picture is the same.
 *  Anything out of the ordinary goes the normal way. */
export class Quick {
  on = true; /** Orders given the short and the long way. */ short = 0; long = 0; private age = 0; private last = false; private raw = false;
  private cam: THREE.Camera | null = null; private scene: THREE.Scene | null = null; private mat: THREE.Material | null = null; private version = 0; private side = 0; private program: Program | null = null; private shade = false; private many = false; private tint = false; private flip = false; private bound: WebGLVertexArrayObject | null = null; private vao: WebGLVertexArrayObject | null = null; /** The one three.js bound last. */ private held: WebGLVertexArrayObject | null = null; private mv?: Uniform; private nm?: Uniform; private mm?: Uniform;
  constructor(r: THREE.WebGLRenderer) {
    const inner = r as unknown as Inner, gl = r.getContext() as WebGL2RenderingContext, slow = inner.renderBufferDirect, bind = gl.bindVertexArray.bind(gl), render = r.render, target = r.setRenderTarget, info = inner.info;
    gl.bindVertexArray = (v) => { this.held = v; bind(v); }; // asking the graphics chip which shape is bound takes longer than remembering it
    inner.renderBufferDirect = (cam, scene, geo, mat, o, group) => {
      const m = o as Drawable; if (this.last && this.on && group === null && mat === this.mat && cam === this.cam && scene === this.scene && mat.version === this.version && mat.side === this.side && m.receiveShadow === this.shade && (m.isInstancedMesh === true) === this.many && !(mat as THREE.ShaderMaterial).uniformsNeedUpdate) {
        const k = this.find(m, geo); if (k && (!this.many || (m.instanceColor != null) === this.tint) && m.matrixWorld.determinantAffine() < 0 === this.flip) {
          this.mv?.setValue(gl, m.modelViewMatrix); this.nm?.setValue(gl, m.normalMatrix); this.mm?.setValue(gl, m.matrixWorld); if (k.vao !== this.bound) { bind(k.vao); this.bound = k.vao; this.raw = true; }
          const n = k.index.count, g = geo as THREE.InstancedBufferGeometry & { _maxInstanceCount?: number }, times = this.many ? m.count : g.isInstancedBufferGeometry ? Math.min(g.instanceCount, g._maxInstanceCount ?? Infinity) : -1; if (times >= 0) { if (times) { gl.drawElementsInstanced(4, n, k.type, 0, times); info.update(n, 4, times); } } else { gl.drawElements(4, n, k.type, 0); info.update(n, 4, 1); } this.short++; return;
        }
      }
      if (this.raw) { bind(this.vao); this.raw = false; } // three.js remembers which shape is bound
      slow(cam, scene, geo, mat, o, group); this.long++; if (this.on) this.note(gl, inner, cam, scene, geo, mat, m, group);
    };
    r.setRenderTarget = (...a: Parameters<typeof target>) => { this.last = false; target.apply(r, a); };
    r.render = (s, c) => { this.last = false; render.call(r, s, c); this.last = this.raw = false; }; // at its end three.js lets go of every shape by itself
    r.domElement.addEventListener('webglcontextrestored', () => { this.age++; this.last = this.raw = false; });
  }
  private find(m: Drawable, geo: THREE.BufferGeometry): Known | null {
    const l = m.known; if (!l) return null; for (const k of l) if (k.program === this.program) { const x = geo.index, d = geo.drawRange; if (k.geo !== geo || x !== k.index || x.version !== k.version || k.age !== this.age || k.times !== times(geo) + times(m) || d.start !== 0 || d.count !== Infinity) return null; const A = geo.attributes; for (let i = 0; i < k.names.length; i++) { const a = (A[k.names[i]] ?? own(m, k.names[i])) as Attr | null | undefined; if (a !== k.refs[i] || (a && a.data !== k.data[i])) return null; } return k; } return null;
  }
  /** Remember how three.js has just drawn this. */
  private note(gl: WebGL2RenderingContext, inner: Inner, cam: THREE.Camera, scene: THREE.Scene | null, geo: THREE.BufferGeometry, mat: THREE.Material, m: Drawable, group: unknown) {
    const p = inner.properties.get(mat).currentProgram; this.last = false; const x = geo.index as THREE.BufferAttribute | null, M = mat as THREE.MeshBasicMaterial; if (!p || !m.isMesh || m.isSkinnedMesh || m.isBatchedMesh || m.morphTexture || M.wireframe || group !== null || !x || (x as Attr).data || Object.keys(geo.morphAttributes).length) return;
    const l = (m.known ??= []); let k = l.find((q) => q.program === p); const u = p.getUniforms().map;
    this.vao = this.bound = this.held; this.last = true; this.cam = cam; this.scene = scene; this.mat = mat; this.version = mat.version; this.side = mat.side; this.program = p; this.shade = m.receiveShadow; this.many = m.isInstancedMesh === true; this.tint = m.instanceColor != null; this.flip = m.matrixWorld.determinantAffine() < 0; this.mv = u.modelViewMatrix; this.nm = u.normalMatrix; this.mm = u.modelMatrix;
    if (k && k.vao === this.vao && this.find(m, geo) === k) return;
    const names: string[] = [], refs: Known['refs'] = [], data: unknown[] = [], at = p.getAttributes(); for (const n in at) if (at[n].location >= 0) { const a = (geo.attributes[n] ?? own(m, n)) as Attr | null | undefined; names.push(n); refs.push(a); data.push(a?.data); }
    if (!k) { if (l.length > 5) l.length = 0; l.push((k = {} as Known)); } Object.assign(k, { program: p, geo, vao: this.vao, index: x, version: x.version, type: x.array instanceof Uint32Array ? gl.UNSIGNED_INT : x.array instanceof Uint16Array ? gl.UNSIGNED_SHORT : gl.UNSIGNED_BYTE, names, refs, data, age: this.age, times: times(geo) + times(m) } satisfies Known);
  }
}
const own = (m: Drawable, n: string) => (n === 'instanceMatrix' ? m.instanceMatrix : n === 'instanceColor' ? (m.instanceColor ?? undefined) : undefined);
/** How often something has been thrown away and taken into use again: its old shape on the graphics chip is gone then. */
const thrown = new WeakMap<object, { n: number }>();
function times(o: THREE.EventDispatcher<{ dispose: object }> | Drawable) { let t = thrown.get(o); if (!t) { const c = (t = { n: 0 }); thrown.set(o, c); (o as THREE.EventDispatcher<{ dispose: object }>).addEventListener('dispose', () => { c.n++; }); } return t.n; }
const twins = new WeakMap<THREE.Material, THREE.Material>();
/** The same paint once more, for things that are drawn many at a time. three.js builds two programs from one paint for these two, and going back and forth between them in one picture makes it look everything up again. */
export function twin<T extends THREE.Material>(m: T): T { let t = twins.get(m); if (!t) { t = m.clone(); t.onBeforeCompile = m.onBeforeCompile; t.customProgramCacheKey = m.customProgramCacheKey; twins.set(m, t); } return t as T; }
export const MANY = new THREE.MeshDepthMaterial(), SKIN = new THREE.MeshDepthMaterial();
/** three.js has one paint for the shadows of everything. The same story: with one each for single things, for many at a time and for bodies with bones it stays the same from one picture to the next. Paint with holes in it has its own already. */
export function shadePaints(root: THREE.Object3D) { root.traverse((o) => { if (o.userData.still) for (const c of o.children) if (c.children.length) shadeOrder(c); const m = o as Drawable, p = m.material as THREE.MeshStandardMaterial | undefined; if (!m.isMesh || !p || Array.isArray(p) || m.customDepthMaterial || p.alphaTest > 0 || p.alphaToCoverage || p.displacementMap) return; if (m.isInstancedMesh) m.customDepthMaterial = MANY; else if (m.isSkinnedMesh) m.customDepthMaterial = SKIN; }); }
/** Things are drawn into the shadow picture in the order in which they hang in the scene: those with the same paint one after the other. The nearest one wins whatever the order is. */
function shadeOrder(g: THREE.Object3D) { const k = (o: THREE.Object3D) => { const m = o as THREE.Mesh, p = m.material as THREE.MeshStandardMaterial | undefined; return m.customDepthMaterial && m.customDepthMaterial !== MANY ? m.customDepthMaterial.id : p?.alphaTest ? p.id : 0; }; g.children.sort((a, b) => k(a) - k(b)); }
