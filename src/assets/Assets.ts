import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { Physics } from '../physics/Physics';
export interface ColliderPart { pos: THREE.Vector3; quat: THREE.Quaternion; half?: THREE.Vector3; hull?: Float32Array; material: string }
/** A loaded model: visible meshes plus collision shapes made in Blender (objects ending in -convcolonly). */
export interface Model { scene: THREE.Group; clips: THREE.AnimationClip[]; colliders: ColliderPart[] }
/** Loads and caches textures and models from public/assets. */
export class Assets {
  readonly manager = new THREE.LoadingManager(); private tex = new Map<string, THREE.Texture>(); private models = new Map<string, Promise<Model>>(); private tl = new THREE.TextureLoader(this.manager); private gl = new GLTFLoader(this.manager); aniso = 4; onProgress: (f: number) => void = () => {};
  constructor(private base = 'assets/') { this.manager.onProgress = (_, a, b) => this.onProgress(a / b); }
  url(texture: string) { return `${this.base}textures/${texture}.webp`; }
  /** Buildings and props packed by tools/blender/kit.py. */
  async pack(name: string) { const b = await this.bytes(name); if (new DataView(b).getUint32(0, true) !== 0x314d4646) throw new Error(name + ' is not a model pack'); return b; }
  /** A model file as it is, unpacked if need be. */
  async bytes(name: string) { this.manager.itemStart(name); const r = await fetch(`${this.base}models/${name}.ffm`); if (!r.ok) throw new Error('missing model ' + name); let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); /* the finished build stores models gzipped */ this.manager.itemEnd(name); return b; }
  /** Waits until the picture of a texture is there. */
  async ready(...list: THREE.Texture[]) { for (const t of list) while (!t.image) await new Promise((r) => setTimeout(r, 20)); }
  /** Makes sure that a cut-out picture (leaves) really is in the graphics chip. Once in a while a browser hands over an empty picture, and then every leaf in the game is missing; so look, and hand it over again. Says how many times it had to. */
  async sure(gl: THREE.WebGLRenderer, t: THREE.Texture) {
    await this.ready(t); const src = (t.image as HTMLImageElement).src, g = gl.getContext() as WebGL2RenderingContext; await (t.image as HTMLImageElement).decode?.().catch(() => {});
    for (let k = 0; ; k++) {
      gl.initTexture(t); const { width, height } = t.image as HTMLImageElement, l = Math.max(0, Math.floor(Math.log2(Math.max(width, height))) - 5), w = Math.max(1, width >> l), h = Math.max(1, height >> l), px = new Uint8Array(w * h * 4), was = g.getParameter(g.FRAMEBUFFER_BINDING) as WebGLFramebuffer | null, fb = g.createFramebuffer();
      g.bindFramebuffer(g.FRAMEBUFFER, fb); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, (gl.properties.get(t) as { __webglTexture: WebGLTexture }).__webglTexture, l); const can = g.checkFramebufferStatus(g.FRAMEBUFFER) === g.FRAMEBUFFER_COMPLETE; if (can) g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, px); g.bindFramebuffer(g.FRAMEBUFFER, was); g.deleteFramebuffer(fb);
      if (!can || k > 5 || px.some((v, i) => i % 4 === 3 && v > 8)) { if (k) console.warn(`${src.split('/').pop()} arrived empty, loaded again ${k} times`); return k; }
      await new Promise((r) => setTimeout(r, 60 * k)); t.image = await createImageBitmap(await (await fetch(src, { cache: 'reload' })).blob(), { imageOrientation: t.flipY ? 'flipY' : 'none', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); t.needsUpdate = true;
    }
  }
  /** Colour textures by default; pass false for data such as normals and masks. Atlases mapped in Blender need flipY = false. */
  /** A name with a dot in it says itself what kind of file it is. */
  texture(name: string, color = !name.endsWith('_n'), repeat = true, flipY = true) { const k = name + color; let t = this.tex.get(k); if (!t) { t = this.tl.load(`${this.base}textures/${name.includes('.') ? name : name + '.webp'}`); t.flipY = flipY; if (color) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = this.aniso; this.tex.set(k, t); } return t; }
  /** Stack same-size images so terrain can blend many surfaces with one texture slot. */
  async array(names: string[], color: boolean, size = 1024) {
    const data = new Uint8Array(size * size * 4 * names.length), cv = new OffscreenCanvas(size, size), c = cv.getContext('2d', { willReadFrequently: true })!;
    for (let i = 0; i < names.length; i++) { const r = await fetch(`${this.base}textures/${names[i]}.webp`); if (!r.ok) throw new Error('missing texture ' + names[i]); const b = await createImageBitmap(await r.blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); c.drawImage(b, 0, 0, size, size); data.set(c.getImageData(0, 0, size, size).data, i * size * size * 4); b.close(); }
    const t = new THREE.DataArrayTexture(data, size, size, names.length); t.format = THREE.RGBAFormat; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = this.aniso; t.needsUpdate = true; return t;
  }
  model(name: string) { let p = this.models.get(name); if (!p) { p = this.gl.loadAsync(`${this.base}models/${name}.glb`).then((g) => { const colliders = Assets.colliders(g.scene); return { scene: g.scene, clips: g.animations, colliders }; }); this.models.set(name, p); } return p; }
  /** Pull collision shapes out of a model. The object name may start with a material, e.g. "brick_wall-convcolonly". */
  static colliders(root: THREE.Object3D) {
    root.updateMatrixWorld(true); const out: ColliderPart[] = [], rm: THREE.Object3D[] = [];
    root.traverse((o) => { const n = (o.userData.name as string) ?? o.name; if (!/colonly/.test(n) || !(o as THREE.Mesh).isMesh) return; rm.push(o); const g = (o as THREE.Mesh).geometry, pos = new THREE.Vector3(), quat = new THREE.Quaternion(), sc = new THREE.Vector3(); o.matrixWorld.decompose(pos, quat, sc); g.computeBoundingBox(); const material = n.split(/[_-]/)[0], bb = g.boundingBox!, uniq = new Set<string>(), P = g.getAttribute('position'); for (let i = 0; i < P.count; i++) uniq.add([P.getX(i), P.getY(i), P.getZ(i)].map((v) => v.toFixed(3)).join()); const pts = [...uniq].map((s) => s.split(',').map(Number)), corner = pts.every((p) => [0, 1, 2].every((a) => Math.abs(p[a] - bb.min.getComponent(a)) < 0.004 || Math.abs(p[a] - bb.max.getComponent(a)) < 0.004)); if (corner && pts.length === 8) { const c = bb.getCenter(new THREE.Vector3()).multiply(sc).applyQuaternion(quat).add(pos); out.push({ pos: c, quat, half: bb.getSize(new THREE.Vector3()).multiply(sc).multiplyScalar(0.5), material }); } else out.push({ pos, quat, hull: new Float32Array(pts.flatMap((p) => [p[0] * sc.x, p[1] * sc.y, p[2] * sc.z])), material }); });
    rm.forEach((o) => o.removeFromParent()); return out;
  }
  /** Place a model's collision into the world. */
  static addColliders(ph: Physics, parts: ColliderPart[], at: THREE.Matrix4, owner?: unknown) { const p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); at.decompose(p, q, s); return parts.map((c) => { const pos = c.pos.clone().multiply(s).applyQuaternion(q).add(p), rot = q.clone().multiply(c.quat); return c.half ? ph.addBox(pos, c.half.clone().multiply(s), { rot, material: c.material, owner }) : ph.addHull(c.hull!, pos, { rot, material: c.material, owner }); }); }
}
