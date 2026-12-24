// Makes a robotic timing guide with espeak-ng (optional). Use it to time your own recording, not to publish.
import { COPY, VO_WIN } from './src/copy.js'; import { spawnSync } from 'node:child_process'; import { mkdirSync } from 'node:fs';
let bad = 0; for (const [lang, c] of Object.entries(COPY)) { mkdirSync(`vo-guide/${lang}`, { recursive: true });
  const L = { A: c.hooks.A.vo, B: c.hooks.B.vo, C: c.hooks.C.vo, b1: c.vo[0], b2: c.vo[1], b3: c.vo[2], b4: c.vo[3] };
  for (const [k, txt] of Object.entries(L)) { const [s, e] = VO_WIN[k] || VO_WIN.hook, f = `vo-guide/${lang}/${k}.wav`; let d, wpm = 165;
    for (;; wpm += 5) { const r = spawnSync('espeak-ng', ['-v', { ro: 'ro', ru: 'ru', en: 'en-us' }[lang], '-s', wpm, '-w', f + '.tmp.wav', txt]); if (r.error || r.status) throw new Error('espeak-ng failed or is not installed');
      spawnSync('ffmpeg', ['-y', '-i', f + '.tmp.wav', '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', '48000', f]);
      d = +spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' }).stdout; if (d <= e - s || wpm > 230) break; }
    spawnSync('rm', [f + '.tmp.wav']); const ok = d <= e - s; bad += !ok; console.log(lang, k.padEnd(3), `${d.toFixed(2)}s of ${(e - s).toFixed(2)}s`, `${wpm} wpm`, ok ? 'ok' : 'TOO LONG'); } } process.exit(bad ? 1 : 0);
