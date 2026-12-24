// node render.mjs --hook A|B|C|all --lang ro|ru|en --ratio 9x16|1x1|16x9 --layer full|loop|type|hud|impact
//   [--key "#FF00FF"] chroma-key MP4 instead of alpha MOV   [--brand "NAME"]   [--vo folder]   [--workers 4]   [--out renders]
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process';
import { copyFileSync, mkdtempSync, writeFileSync, rmSync, mkdirSync, existsSync } from 'node:fs'; import { tmpdir, cpus } from 'node:os'; import { join, resolve } from 'node:path'; import { pathToFileURL } from 'node:url';
import { synth, writeWav } from './audio.mjs';
const A = { hook: 'A', lang: 'ro', ratio: '9x16', layer: 'full', key: '', brand: '', vo: '', workers: String(Math.max(1, Math.min(4, Math.floor(cpus().length / 2)))), out: 'renders' };
const v = process.argv.slice(2); for (let i = 0; i < v.length; i += 2) { const k = v[i].replace(/^--/, ''); if (!(k in A) || v[i + 1] === undefined) { console.error('Unknown or empty option:', v[i]); process.exit(1); } A[k] = v[i + 1]; }
const run = (cmd, a) => { const r = spawnSync(cmd, a, { encoding: 'utf8', maxBuffer: 1e8 }); if (r.error) throw new Error(`${cmd} not found. Install FFmpeg and add it to PATH.`); if (r.status) throw new Error(`${cmd} failed:\n${r.stderr.slice(-1500)}`); return r; };
const sec = f => +run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout;
if (!existsSync('ad.html')) throw new Error('ad.html missing. Run: npm run build'); run('ffmpeg', ['-version']); mkdirSync(A.out, { recursive: true });
const b = await chromium.launch({ args: ['--use-angle=default', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const cache = mkdtempSync(join(tmpdir(), 'ad-body-')); // frames from 3.0s on are the same for every hook
async function render(hook) {
  const t0 = Date.now(), alpha = ['type', 'hud', 'impact'].includes(A.layer) && !A.key, dir = mkdtempSync(join(tmpdir(), 'ad-'));
  try {
    const q = new URLSearchParams({ render: 1, hook, lang: A.lang, ratio: A.ratio, layer: A.layer, key: A.key, brand: A.brand }), ext = alpha ? 'png' : 'jpg'; let info, next = 0;
    await Promise.all(Array.from({ length: +A.workers }, async () => {
      const p = await b.newPage(); p.setDefaultTimeout(120000); let err; p.on('pageerror', e => { err = e; }); await p.goto(pathToFileURL(resolve('ad.html')) + '?' + q); if (err) throw err; await p.evaluate(() => AD.ready);
      info ??= await p.evaluate(() => ({ n: AD.frames, dur: AD.DUR, cues: AD.cues(), vo: AD.vo }));
      while (next < info.n) { const f = next++, name = String(f).padStart(5, '0') + '.' + ext, share = A.hook === 'all' && A.layer === 'full' && f >= 90; if (share && existsSync(join(cache, name))) { copyFileSync(join(cache, name), join(dir, name)); continue; } const d = await p.evaluate(([f, e]) => { const c = AD.draw(f); return e === 'png' ? c.toDataURL('image/png') : c.toDataURL('image/jpeg', .96); }, [f, ext]); writeFileSync(join(dir, name), Buffer.from(d.slice(d.indexOf(',') + 1), 'base64')); if (share) copyFileSync(join(dir, name), join(cache, name)); }
      await p.close(); }));
    const base = join(A.out, ['booking', A.layer, ...(A.layer === 'full' || A.layer === 'type' ? ['hook' + hook] : []), A.lang, A.ratio, ...(A.key ? ['key'] : []), ...(A.vo ? ['vo'] : [])].join('_'));
    const inp = ['-framerate', '30', '-i', join(dir, '%05d.' + ext)], sound = A.layer === 'full' || A.layer === 'loop'; let file;
    if (alpha) { file = base + '.mov'; run('ffmpeg', ['-y', ...inp, '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', '-vendor', 'apl0', '-vf', 'scale=out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', file]); }
    else {
      const au = []; if (sound) {
        const w = join(dir, 'a.wav'), m = join(dir, 'm.wav'); writeWav(w, ...synth(info.cues, info.dur, { layer: A.layer })); let ins = ['-i', w], fc = '[0:a]anull[x]';
        if (A.vo && A.layer === 'full') { // optional recorded voiceover: <vo>/<lang>/{A,B,C,b1,b2,b3,b4}.wav
          const L = Object.entries(info.vo.win).map(([k, [s, e]]) => { const f = join(A.vo, A.lang, (k === 'hook' ? hook : k) + '.wav'); if (!existsSync(f)) throw new Error('Missing voice file ' + f); const d = sec(f); if (s + d > e) throw new Error(`${f} is ${d.toFixed(2)}s, but the slot is ${(e - s).toFixed(2)}s. Record it faster.`); return [f, s]; });
          ins = ins.concat(...L.map(([f]) => ['-i', f])); fc = L.map(([, s], i) => `[${i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,adelay=${Math.round(s * 1000)}:all=1[v${i}]`).join(';') + `;${L.map((_, i) => `[v${i}]`).join('')}amix=inputs=${L.length}:normalize=0:duration=longest,apad=whole_dur=${info.dur},asplit[va][vb];[0:a]volume=0.55[bed];[bed][va]sidechaincompress=threshold=0.04:ratio=6:attack=8:release=220[d];[d][vb]amix=inputs=2:normalize=0:duration=first[x]`; }
        run('ffmpeg', ['-y', ...ins, '-filter_complex', fc, '-map', '[x]', '-t', String(info.dur), m]);
        const ln = 'loudnorm=I=-14:TP=-1.5:LRA=11', j = JSON.parse(run('ffmpeg', ['-i', m, '-af', ln + ':print_format=json', '-f', 'null', '-']).stderr.match(/\{[^{}]*\}/g).pop());
        const m2 = join(dir, 'n.wav'); run('ffmpeg', ['-y', '-i', m, '-af', `volume=${(-14 - j.input_i).toFixed(2)}dB,aresample=192000,alimiter=limit=0.8:attack=2:release=40:level=0,aresample=48000`, m2]); au.push('-i', m2); }
      file = base + '.mp4'; run('ffmpeg', ['-y', ...inp, ...au, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', ...(sound ? ['-c:a', 'aac', '-b:a', '256k'] : []), '-t', String(info.dur), '-movflags', '+faststart', file]);
    }
    console.log(file, `${info.n} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  } finally { rmSync(dir, { recursive: true, force: true }); }
}
try { for (const h of A.hook === 'all' ? ['A', 'B', 'C'] : [A.hook]) await render(h); } finally { await b.close(); rmSync(cache, { recursive: true, force: true }); }
