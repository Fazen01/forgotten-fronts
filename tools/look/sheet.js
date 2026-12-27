// Small pictures of several spots on one sheet: await (await import('/tools/look/sheet.js')).sheet(['edge', [x, z, tx, tz, up, ty], ...]) after /tools/look/jungle.js has started
export const sheet = async (list, cols = 2) => {
  const W = 1280 / cols, H = 800 / cols, cv = document.createElement('canvas'), info = [], src = ff.stage.gl.domElement; cv.width = W * cols; cv.height = H * Math.ceil(list.length / cols); const c = cv.getContext('2d');
  for (let i = 0; i < list.length; i++) { const n = list[i], r = typeof n === 'string' ? go(n) : at(...n); info.push([typeof n === 'string' ? n : i, r.tris, r.calls]); ff.loop.advance(1 / 60); c.drawImage(src, (i % cols) * W, Math.floor(i / cols) * H, W, H); }
  cv.id = 'sheet'; cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;z-index:99999;visibility:visible!important'; document.getElementById('sheet')?.remove(); document.body.append(cv); return info;
};
export const ready = async () => { Object.defineProperty(window, 'devicePixelRatio', { get: () => 1.5, configurable: true }); await (await import('/tools/look/jungle.js')).start(); ff.stage.pipe.q = { ...ff.stage.pipe.q, dots: 1 }; ff.stage.pipe.scale = -1; ff.stage.pipe.setScale(1); window.sheet = sheet; };
