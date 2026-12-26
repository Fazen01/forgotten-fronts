import { afterEach, beforeEach, expect, test, vi } from 'vitest';
// @ts-expect-error Node is only used by tests.
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Armoury, gunFolder } from '../src/weapons/Armoury';
import { Arsenal } from '../src/weapons/Arsenal';
import { ViewModel } from '../src/weapons/ViewModel';
import { KITS_ALL, look, setEra, setOf, THROWS, WEAPONS } from '../src/weapons/defs';
import { DEFAULT_KEYS } from '../src/core/Input';

// Use the game's real loader and files, replacing only browser I/O.
beforeEach(() => {
  vi.spyOn(GLTFLoader.prototype, 'loadAsync').mockImplementation(async function (this: GLTFLoader, url) {
    const b = readFileSync('public/' + url);
    return this.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '');
  });
  vi.spyOn(THREE.TextureLoader.prototype, 'loadAsync').mockImplementation(async (url) => {
    const b = readFileSync('public/' + url);
    expect(b.toString('ascii', 8, 12), url).toBe('WEBP');
    return new THREE.Texture();
  });
  vi.stubGlobal('fetch', async (url: string) => new Response(readFileSync('public/' + url)));
});
afterEach(() => { setEra(1940); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

for (const fresh of [false, true]) for (const year of [1940, 1944] as const) {
  test((fresh ? 'New' : 'Old') + ' has complete models, textures and grips for ' + year, async () => {
    setEra(year);
    const store = new Armoury(), ids = new Set<string>();
    for (const side of ['fi', 'su'] as const) {
      const arms = await store.arms(side, fresh);
      expect(arms.scene.getObjectByName('hand')?.userData.rig).toBeTruthy();
      expect(arms.scene.getObjectByName('sleeve')).toBeTruthy();
      for (const cls of KITS_ALL[year][side]) for (const item of new Arsenal(side, cls.id).items) ids.add(item.id);
    }
    for (const id of [...Object.keys(WEAPONS), ...Object.keys(THROWS)]) {
      const m = await store.gun(id, fresh), gun = id in WEAPONS;
      const required = gun ? ['hold','fore'] : ['hold',setOf(id) === 'mines' ? 'fore' : 'pin'];
      for (const name of required) expect(m.grips[name], id + ' ' + name).toBeDefined();
      for (const g of Object.values(m.grips)) {
        expect(g.pose).toHaveLength(20); expect([...g.m.elements,...g.pose].every(Number.isFinite)).toBe(true);
        if (g.on) expect(m.parts.has(g.on), id + ' ' + g.on).toBe(true);
      }
      if (!gun) expect(m.parts.has(id)).toBe(true);
      if (fresh && gunFolder(setOf(id),true) === 'guns_new') {
        const original = await store.gun(id, false);
        expect(m.marks).toEqual(original.marks);
        expect([...m.parts.keys()]).toEqual([...original.parts.keys()]);
        expect(Object.keys(m.grips)).toEqual(Object.keys(original.grips));
      }
    }
    expect(ids.has('faust')).toBe(year === 1944);
    await store.keep([]);
  });
}

test('Y has one binding. Switching during a reload preserves the kit and releases the previous meshes', async () => {
  expect(Object.values(DEFAULT_KEYS).filter(keys => keys.includes('KeyY'))).toEqual([DEFAULT_KEYS.hands]);
  setEra(1944);
  const store = new Armoury(), vm = new ViewModel(store, new THREE.Scene()), kit = new Arsenal('fi','rifle');
  const ids = kit.items.map(item => item.id), equip = (fresh: boolean) => vm.equip('fi', ids, fresh, () => kit.cur.id);
  await equip(false);
  const old = await store.gun('m2830'), arm = await store.arms('fi'), dispose = vi.spyOn(arm.mat,'dispose');
  const grenade = await store.gun('m32');
  kit.gun!.play('loadEmpty'); const clip = kit.gun!.act!; clip.t = 1.35;
  await equip(true); await store.keep([...ids,'arms_'+look('fi')],true);
  expect(dispose).toHaveBeenCalledOnce(); expect(old.root.parent).toBeNull();
  expect(await store.gun('m32',true)).not.toBe(grenade); // the new look lights everything in the hands its own way
  expect(kit.gun!.act === clip && clip.t === 1.35).toBe(true);
  await equip(false); expect(await store.gun('m2830')).not.toBe(old);
});

test('both sights line up with aim while turning, leaning and moving. Muzzle and ejection follow the rifle', async () => {
  const store = new Armoury(), vm = new ViewModel(store, new THREE.Scene()), kit = new Arsenal('fi','rifle');
  await vm.equip('fi',['m2830'],true,()=>kit.cur.id);
  const m = await store.gun('m2830',true), cam = new THREE.Quaternion().setFromEuler(new THREE.Euler(.34,.7,.14,'YXZ'));
  kit.gun!.act=null; kit.gun!.aim=1;
  const fov=52, off={pitch:-.04,yaw:.03};
  for(let i=0;i<20;i++) vm.frame(1/60, cam, kit.cur, {speed:3,stride:i*.12,sprint:false,air:false,low:false,rested:false,yaw:.04,pitch:.02,off,lean:1,wall:0,trigger:false,fov});
  const direction=new THREE.Vector3(0,0,-1).applyEuler(new THREE.Euler(.34+off.pitch,.7+off.yaw,0,'YXZ')).applyQuaternion(cam.clone().invert());
  const point=(key:string) => {
    const v=m.marks[key].clone().applyMatrix4(m.root.parent!.matrix);
    const ratio=Math.tan(fov*Math.PI/360)/Math.tan(vm.fov*Math.PI/360);
    v.x*=ratio; v.y*=ratio; return v;
  };
  m.root.parent!.updateMatrix();
  for(const key of ['eye','front']) expect(point(key).normalize().distanceTo(direction)).toBeLessThan(1e-6);
  expect(point('muzzle').distanceTo(vm.muzzle)).toBeLessThan(1e-6);
  expect(point('eject').distanceTo(vm.eject)).toBeLessThan(1e-6);
});
