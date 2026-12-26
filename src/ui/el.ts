type Tag = keyof HTMLElementTagNameMap;
/** A small helper: el('div', 'name', child, 'text'). A name that starts with # is an id. */
export function el<K extends Tag>(tag: K, name = '', ...inside: (Node | string)[]): HTMLElementTagNameMap[K] { const e = document.createElement(tag); if (name[0] === '#') e.id = name.slice(1); else if (name) e.className = name; e.append(...inside); return e; }
/** The same for a button that does something. */
export const button = (name: string, act: () => void, ...inside: (Node | string)[]) => { const b = el('button', name, ...inside); b.type = 'button'; b.addEventListener('click', act); return b; };
/** A drawing written as SVG text, made only from our own strings. */
export const svg = (code: string) => { const t = document.createElement('template'); t.innerHTML = code.trim(); return t.content.firstElementChild as SVGElement; };
