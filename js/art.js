// Generic side-on body shapes. They show a vehicle's type, not an exact model.
const SHAPES = {
  suv: {w:[90,308],r:25,b:'M18 114 L17 76 Q19 62 32 57 L58 30 Q66 21 86 20 L206 19 Q230 20 248 33 L284 58 L350 67 Q376 71 380 90 L383 114 Z',
    g:['M64 56 L84 33 Q88 29 97 29 L136 29 L136 56 Z','M145 56 L145 29 L204 28 Q222 29 236 40 L258 57 Z'],d:'M140 30 L140 108 M214 57 L218 108'},
  sedan: {w:[88,306],r:23,b:'M15 112 L17 82 Q21 69 44 65 L80 60 L120 36 Q136 28 160 28 L204 28 Q226 29 244 41 L278 62 L346 72 Q374 78 380 94 L383 112 Z',
    g:['M96 60 L125 42 Q137 36 152 36 L170 36 L170 60 Z','M179 60 L179 36 L203 36 Q220 37 233 46 L254 61 Z'],d:'M174 38 L174 106 M228 61 L230 106'},
  van: {w:[86,314],r:24,b:'M13 114 L15 60 Q18 35 40 25 Q50 20 70 19 L208 19 Q240 20 262 35 L304 61 L358 73 Q380 79 384 96 L385 114 Z',
    g:['M34 56 L42 36 Q46 29 58 29 L104 29 L104 56 Z','M113 56 L113 29 L172 29 L172 56 Z','M181 56 L181 29 L207 29 Q236 30 254 42 L276 58 Z'],d:'M108 30 L108 108 M176 30 L176 108 M236 57 L240 108 M30 68 L170 68'},
  coupe: {w:[84,312],r:25,b:'M11 110 L13 80 Q17 67 40 64 L78 60 L140 37 Q156 31 180 31 L200 31 Q222 32 242 45 L266 60 L362 69 Q383 73 387 90 L388 110 Z',
    g:['M108 59 L148 43 Q160 39 176 39 L176 59 Z','M185 59 L185 39 L200 39 Q218 40 232 49 L245 60 Z'],d:'M180 40 L176 104 M250 61 L252 104'},
  truck: {w:[82,318],r:28,b:'M9 108 L9 60 L148 60 L150 27 Q152 18 163 18 L226 18 Q244 19 254 31 L276 57 L364 63 Q387 67 389 84 L391 108 Z',
    g:['M160 55 L161 28 L200 28 L200 55 Z','M209 55 L209 28 L225 28 Q238 29 245 38 L258 56 Z'],d:'M148 60 L148 104 M204 30 L204 104 M262 58 L264 104 M12 70 L144 70'}
};
let artId = 0;
function carGroup(type, color) {
  const s = SHAPES[type], id = 'c' + (artId++);
  const wheel = x => `<circle cx="${x}" cy="114" r="${s.r + 5}" fill="#1a2022"/><circle cx="${x}" cy="116" r="${s.r}" fill="#0f1314"/><circle cx="${x}" cy="116" r="${s.r * .62}" fill="#c9d1d2"/><g stroke="#7b8688" stroke-width="3">${[0,36,72,108,144].map(a => `<path d="M${x - s.r * .58} 116H${x + s.r * .58}" transform="rotate(${a} ${x} 116)"/>`).join('')}</g><circle cx="${x}" cy="116" r="4.5" fill="#1a2022"/>`;
  return `<ellipse cx="200" cy="141" rx="196" ry="6" fill="#000" opacity=".28"/><clipPath id="${id}"><path d="${s.b}"/></clipPath><path d="${s.b}" fill="${color}"/><g clip-path="url(#${id})"><rect y="88" width="400" height="40" fill="#000" opacity=".2"/><rect y="106" width="400" height="20" fill="#14191b" opacity=".75"/><path d="M0 72 Q200 60 400 80" stroke="#fff" stroke-width="3" fill="none" opacity=".45"/><path d="M344 74 L392 80 L392 90 L356 86 Z" fill="#fff8dc"/><path d="M0 72 H26 L22 86 H0 Z" fill="#d8202f"/></g>${s.g.map(g => `<path d="${g}" fill="#1d2b30"/>`).join('')}<path d="${s.d}" stroke="#000" stroke-width="1.6" opacity=".35" fill="none"/>${s.w.map(wheel).join('')}`;
}
const carSVG = (type, color) => `<svg viewBox="-14 -14 428 172" aria-hidden="true">${carGroup(type, color)}</svg>`;
