// Bundles src + fonts + three.js into one offline file: ad.html
import { build } from 'esbuild'; import { writeFileSync } from 'node:fs';
const r = await build({ entryPoints: ['src/ad.js'], bundle: true, minify: true, format: 'iife', write: false, loader: { '.woff2': 'dataurl' }, legalComments: 'inline', charset: 'utf8' });
const js = r.outputFiles[0].text.replaceAll('</script', '<\\/script');
const sel = (id, name, o) => `<label>${name} <select id="${id}">${o.map(([v, n]) => `<option value="${v}">${n}</option>`).join('')}</select></label>`;
writeFileSync('ad.html', `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Inbox Overflow ad</title><style>
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#14131A;color:#fff;font:600 15px/1.4 system-ui,sans-serif}body{display:flex;flex-direction:column}
nav{display:flex;flex-wrap:wrap;gap:16px;padding:12px 16px}select{font:inherit;color:#fff;background:#2C2A36;border:1px solid #6E6A7C;border-radius:8px;padding:6px 8px}
#stage{flex:1;min-height:0;display:grid;place-items:center;padding:0 16px 16px}canvas{max-width:100%;max-height:100%;min-height:0}.render nav{display:none}</style></head><body><nav>
${sel('hook', 'Hook', [['A', 'A: Unwinnable game'], ['B', 'B: Ringing phone'], ['C', 'C: Final boss']])}${sel('lang', 'Language', [['ro', 'Română'], ['ru', 'Русский'], ['en', 'English']])}${sel('ratio', 'Ratio', [['9x16', '9:16'], ['1x1', '1:1'], ['16x9', '16:9']])}
</nav><div id="stage"></div><script>${js}</script></body></html>`);
console.log('ad.html built,', Math.round(js.length / 1024), 'KB');
