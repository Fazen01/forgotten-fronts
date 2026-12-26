// Load the map afresh and take a row of pictures in one go: (await import('/tools/look/again.js')).ready() after a reload.
export const ready = async () => { for (let i = 0; i < 100 && !document.body.classList.contains('ready'); i++) await new Promise((r) => setTimeout(r, 250)); await (await import('/tools/look/wood.js')).start(); return 1; };
