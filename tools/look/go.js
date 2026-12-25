// Waits until the game is completely loaded, then gets it ready to look at: await (await import('/tools/look/go.js')).go()
const ready = () => window.ff && window.ff.loop.systems.length > 10 && document.body.classList.contains('ready');
export const go = async (max = 9) => { for (let i = 0; i < max * 4 && !ready(); i++) await new Promise((r) => setTimeout(r, 250)); if (!ready()) return 'still loading'; await import('/tools/look/look.js'); await window.G.begin(); await import('/tools/look/speed.js'); return `${window.ff.bots.length} men, ${window.ff.loop.systems.length} systems`; };
