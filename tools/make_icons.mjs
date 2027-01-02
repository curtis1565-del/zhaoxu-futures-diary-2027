// 深海軍藍＋香檳金 App 圖示：node tools/make_icons.mjs   （用瀏覽器畫，輸出到 icons/；舊的日出版是 make_icons.py）
import { writeFileSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), { launch } = await import(pathToFileURL(join(here, '..', '原始檔（改版用）', 'cdp.mjs')));
const ell = (cx, rx, ry, m) => Array.from({ length: m }, (_, i) => `<ellipse cx="${cx}" rx="${rx}" ry="${ry}" transform="rotate(${360 / m * i})"/>`).join('');
/* k＝內容縮放（圓角遮罩版要留邊）、r＝圓角 */
const art = (k, r, tiny) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b5078"/><stop offset=".5" stop-color="#193350"/><stop offset="1" stop-color="#0d1e33"/></linearGradient>
<linearGradient id="au" gradientUnits="userSpaceOnUse" x1="0" y1="120" x2="0" y2="400"><stop offset="0" stop-color="#fff6df"/><stop offset=".5" stop-color="#ecd29a"/><stop offset="1" stop-color="#cda766"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2=".4" y2="1"><stop offset="0" stop-color="#f8e9c5"/><stop offset=".4" stop-color="#d9b878"/><stop offset=".7" stop-color="#c29a55"/><stop offset="1" stop-color="#f3dfb2"/></linearGradient><clipPath id="c"><rect width="512" height="512" rx="${r}"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="512" height="512" fill="url(#bg)"/><g transform="translate(256 226) scale(${1.5 * k})" fill="none" stroke="#e3c68c" stroke-width=".8" stroke-opacity="${tiny ? 0 : .5}">${ell(74, 118, 46, 36)}</g><circle cx="256" cy="226" r="${142 * k}" fill="#10233b" fill-opacity="${tiny ? 0 : .82}"/>
<g transform="translate(256 256) scale(${k}) translate(-256 ${tiny ? -222 : -256})"><circle cx="256" cy="226" r="142" fill="none" stroke="url(#rim)" stroke-width="5"/><circle cx="256" cy="226" r="131" fill="none" stroke="#e3c68c" stroke-opacity=".4" stroke-width="1.5"/>
<g fill="url(#au)"><rect x="176" y="238" width="34" height="58" rx="5"/><rect x="190" y="218" width="6" height="98" rx="3"/><rect x="239" y="196" width="34" height="84" rx="5"/><rect x="253" y="172" width="6" height="130" rx="3"/><rect x="302" y="152" width="34" height="88" rx="5"/><rect x="316" y="128" width="6" height="136" rx="3"/></g>
${tiny ? '' : `<text x="256" y="462" text-anchor="middle" font-family="'Times New Roman', Georgia, serif" font-weight="700" font-size="100" letter-spacing="8" fill="url(#au2)" style="fill:#f1dbab">2027</text>`}</g>${r ? `<rect x="3" y="3" width="506" height="506" rx="${r - 3}" fill="none" stroke="url(#rim)" stroke-width="6"/>` : ''}</g></svg>`;
const B = await launch(), P = await B.page({ w: 512, h: 512, scale: 1 });
for (const [n, px, k, r] of [['icon-512', 512, .94, 112], ['icon-192', 192, .94, 112], ['favicon-64', 64, 1.62, 112], ['icon-maskable-512', 512, .74, 0], ['apple-touch-icon', 180, .9, 0]]) {
  const b64 = await P.ev(`(async () => { const i = new Image(); i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(${JSON.stringify(art(k, r, px < 100))}); await i.decode(); const c = document.createElement('canvas'); c.width = c.height = ${px}; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, ${px}, ${px}); return c.toDataURL('image/png').split(',')[1]; })()`);
  writeFileSync(join(here, '..', 'icons', n + '.png'), Buffer.from(b64, 'base64')); console.log(n, px);
}
await B.close();
