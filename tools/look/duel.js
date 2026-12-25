// Compares the speed of two versions that run side by side in tools/look/side.html.
window.D2 = {
  /** For every place: middle of the old, of the new, and of the difference between neighbours in time. js = processor, all = until painted, run = in a stream of pictures as in the game. */
  compare(o, w) { const mid = window.A.mid, res = {}; for (const k in o) { if (k.endsWith('#')) continue; res[k] = ['js', 'all', 'run'].map((q, j) => { const d = o[k].map((v, i) => w[k][i][j] - v[j]); return `${q} ${mid(o[k].map((v) => v[j])).toFixed(1)} > ${mid(w[k].map((v) => v[j])).toFixed(1)} (${mid(d).toFixed(2)})`; }).join(' | ') + ` | calls ${o[k + '#'][0]} > ${w[k + '#'][0]}, Mtris ${o[k + '#'][1]} > ${w[k + '#'][1]}, wide ${o[k + '#'][2]} > ${w[k + '#'][2]}`; } return res; },
};
