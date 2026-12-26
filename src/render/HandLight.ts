import * as THREE from 'three';
/** How the weapon and the arms in your own hands take the light, in the new look: skin that lets a little light through, cloth with a soft rim,
 *  steel that mirrors you as well as the sky, and the shadow the gun throws on your hands. The shadow has a small picture of its own, a good arm's length wide. */
const put = (s: string, was: string, more: string, before = false) => { if (!s.includes(was)) { console.warn('three.js changed, plain light on the hands:', was); return s; } return s.replace(was, before ? more + was : was + more); };
/** Your head and chest stand behind the gun: they take away light and mirror pictures from there. */
const BODY = `
	{ float bk = geometryNormal.z, rz = reflect( - geometryViewDir, geometryNormal ).z; irradiance *= mix( 1.0, 0.66, smoothstep( -0.2, 1.0, bk ) ); radiance *= mix( 1.0, 0.30, smoothstep( -0.15, 0.85, rz ) ); radiance = mix( dot( radiance, vec3( 0.3, 0.59, 0.11 ) ) * vec3( 1.03, 1.0, 0.95 ), radiance, 0.34 ); irradiance = mix( dot( irradiance, vec3( 0.3, 0.59, 0.11 ) ) * vec3( 1.05, 1.0, 0.92 ), irradiance, 0.6 ); }`;
export function gunLight(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = (s) => { s.fragmentShader = put(s.fragmentShader, '#include <lights_fragment_maps>', BODY); }; m.customProgramCacheKey = () => 'gun in hand'; return m;
}
/** Blue in the third texture says how much of a spot is skin. */
export function armLight(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = (s) => {
    let f = s.fragmentShader; f = put(f, '#include <metalnessmap_fragment>', '\n\tfloat skin = metalnessFactor; metalnessFactor = 0.0;');
    f = f.replace('#include <normal_fragment_maps>', put(THREE.ShaderChunk.normal_fragment_maps, 'mapN.xy *= normalScale', ' * mix( 1.0, 0.55, skin )')); // pores, not sandpaper
    f = put(f, '#include <lights_fragment_begin>', `
	#if NUM_DIR_LIGHTS > 0
	{ float nl = dot( geometryNormal, directLight.direction ), ndv = saturate( dot( geometryNormal, geometryViewDir ) ); vec3 w = vec3( 0.30, 0.13, 0.09 ), soft = saturate( ( nl + w ) / ( 1.0 + w ) );
	  reflectedLight.directDiffuse += skin * 0.32 * max( pow( soft, vec3( 1.5 ) ) - max( nl, 0.0 ), 0.0 ) * directLight.color * BRDF_Lambert( material.diffuseColor );
	  reflectedLight.directDiffuse += ( 1.0 - skin ) * pow( 1.0 - ndv, 3.0 ) * saturate( nl * 0.6 + 0.4 ) * 0.35 * directLight.color * BRDF_Lambert( material.diffuseColor ); }
	#endif`);
    f = put(f, '#include <lights_fragment_maps>', BODY + `
	{ float ndv = saturate( dot( geometryNormal, geometryViewDir ) ); irradiance *= 1.0 + ( 1.0 - skin ) * 0.5 * pow( 1.0 - ndv, 3.0 ); irradiance = mix( irradiance, irradiance * vec3( 1.05, 1.0, 0.95 ), skin ); radiance *= mix( 0.35, 1.0, skin ); }`);
    s.fragmentShader = f;
  }; m.customProgramCacheKey = () => 'arm in view'; return m;
}
/** Where the small shadow picture looks: at the weapon, from the sun. */
const AT = new THREE.Vector3(0.02, -0.12, -0.38), aim = new THREE.Vector3();
export function handShadow(l: THREE.DirectionalLight) { const s = l.shadow, c = s.camera; s.mapSize.set(1024, 1024); c.left = c.bottom = -0.56; c.right = c.top = 0.56; c.near = 0.2; c.far = 2.6; c.updateProjectionMatrix(); s.bias = -0.0008; s.normalBias = 0.0012; s.radius = 2.2; }
export function pointAtHands(l: THREE.DirectionalLight, sun: THREE.Vector3, cam: THREE.Quaternion) { l.target.position.copy(aim.copy(AT).applyQuaternion(cam)); l.position.copy(aim).addScaledVector(sun, 1.4); l.updateMatrixWorld(); l.target.updateMatrixWorld(); }
