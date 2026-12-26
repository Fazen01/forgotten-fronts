/** Try another wall while the game runs: await NEWWALL() reads tools/look/wall.glsl again. */
import { skyGlsl } from '/src/render/Atmosphere.ts';
window.NEWWALL = async () => { const t = await (await fetch('/tools/look/wall.glsl?' + Date.now())).text(), m = ff.haze.group.children[0].material, [x, z] = ff.ghibli.dir, G = await import('/src/battle/Ghibli.ts'); m.fragmentShader = t.replace('AIR', () => skyGlsl(ff.stage.air)).replaceAll('TALL', G.TALL.toFixed(1)).replaceAll('WX', x.toFixed(5)).replaceAll('WZ', z.toFixed(5)); m.needsUpdate = true; };
