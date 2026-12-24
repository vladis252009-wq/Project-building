// Synthesises music + SFX from the ad's own cue list, so sound cannot drift from picture. No samples used.
import { writeFileSync } from 'node:fs';
const SR = 48000, TAU = Math.PI * 2;
export function writeWav(file, L, R) {
  const n = L.length, b = Buffer.alloc(44 + n * 4); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 4, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) { b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i])) * 32767), 44 + i * 4); b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i])) * 32767), 46 + i * 4); }
  writeFileSync(file, b);
}
export function synth(cues, dur, { music = true, layer = 'full' } = {}) {
  const N = Math.round(dur * SR), L = new Float32Array(N), R = new Float32Array(N); let seed = 9; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 1073741823.5) - 1;
  const put = (t0, len, fn, g = 1, pan = 0) => { const s = Math.round(t0 * SR), n = Math.round(len * SR), l = g * Math.min(1, 1 - pan), r = g * Math.min(1, 1 + pan); for (let i = 0; i < n; i++) { const k = s + i; if (k < 0 || k >= N) continue; const v = fn(i / SR, i / n) * Math.min(1, i / 48) * Math.min(1, (n - i) / 240); L[k] += v * l; R[k] += v * r; } };
  const sq = p => Math.tanh(Math.sin(p) * 3), sweep = (f0, f1, len, t) => TAU * (f0 * t + (f1 - f0) * t * t / (2 * len));
  const lp = a => { let y = 0; return x => (y += a * (x - y)); }; const tone = (t0, f, len, g, pan = 0) => put(t0, len, (t, k) => sq(TAU * f * t) * (1 - k) ** 1.6, g, pan);
  const S = {
    thud: (t, g) => { put(t, .16, (u, k) => Math.sin(sweep(170, 60, .16, u)) * (1 - k) ** 2, .5 * g); const f = lp(.35); put(t, .03, (u, k) => f(rnd()) * (1 - k), .35 * g); },
    stomp: (t, g) => { put(t, .4, (u, k) => Math.tanh(Math.sin(sweep(110, 34, .4, u)) * 2) * (1 - k) ** 1.6, .7 * g); },
    impact: (t, g) => { put(t, .9, (u, k) => Math.tanh(Math.sin(sweep(130, 28, .9, u)) * 2.4) * (1 - k) ** 1.8, .8 * g); const f = lp(.2); put(t, .5, (u, k) => f(rnd()) * (1 - k) ** 3, .8 * g); },
    glitch: (t, g) => { for (let i = 0; i < 7; i++) put(t + i * .038, .03, u => sq(TAU * (300 + 1500 * Math.abs(rnd())) * 1 * u), .13 * g, i % 2 ? .6 : -.6); },
    ring: (t, g) => { for (let i = 0; i < 10; i++) put(t + i * .06, .056, (u, k) => (Math.sin(TAU * (i % 2 ? 1320 : 1050) * u) + .3 * Math.sin(TAU * 2640 * u)) * (1 - k * .5), .22 * g, .15); put(t, .6, u => sq(TAU * 155 * u) * .5, .08 * g); },
    snip: (t, g) => { let p = 0; put(t, .06, (u, k) => { const n = rnd(), v = n - p; p = n; return v * (1 - k) ** 2; }, .24 * g, .4); put(t + .07, .03, (u, k) => Math.sin(TAU * 4200 * u) * (1 - k) ** 2, .14 * g, .4); },
    whoosh: (t, g) => { let y = 0; put(t, .32, (u, k) => { const a = .03 + .3 * Math.sin(Math.PI * k); y += a * (rnd() - y); return y * Math.sin(Math.PI * k); }, .7 * g); },
    riser: (t, g) => { put(t, 1.18, (u, k) => sq(sweep(180, 900, 1.18, u)) * k * k * .5, .22 * g); let y = 0; put(t, 1.18, (u, k) => { y += (.05 + .4 * k) * (rnd() - y); return y * k * k; }, .35 * g); },
    gameover: (t, g) => [392, 370, 349, 262].forEach((f, i) => tone(t + i * .15, f, i === 3 ? .4 : .15, .18 * g)),
    switch: (t, g) => { put(t, .05, (u, k) => rnd() * (1 - k) ** 3, .6 * g); put(t + .04, .12, (u, k) => Math.sin(TAU * 240 * u) * (1 - k) ** 2, .6 * g); },
    powerup: (t, g) => [523, 659, 784, 1047, 1319, 1568].forEach((f, i) => tone(t + i * .055, f, .2, .15 * g, (i - 2.5) / 6)),
    pop: (t, g) => put(t, .07, (u, k) => Math.sin(sweep(500, 1100, .07, u)) * (1 - k), .3 * g),
    tap: (t, g) => { put(t, .035, (u, k) => Math.sin(TAU * 1500 * u) * (1 - k) ** 2, .4 * g); },
    confirm: (t, g) => [[0, 880], [.1, 1319]].forEach(([d, f]) => put(t + d, .5, (u, k) => (Math.sin(TAU * f * u) + .25 * Math.sin(TAU * 2 * f * u)) * (1 - k) ** 3, .34 * g)),
  };
  for (const c of cues) { if (!S[c.type]) throw new Error('No sound for cue ' + c.type); S[c.type](c.t, c.gain); }
  if (music && layer !== 'impact') { // 120 BPM: every scene cut lands on a beat
    const kick = t => put(t, .16, (u, k) => Math.sin(sweep(140, 45, .16, u)) * (1 - k) ** 2, .42), hat = t => { let p = 0; put(t, .035, (u, k) => { const n = rnd(), v = n - p; p = n; return v * (1 - k) ** 2; }, .07, .2); }, clap = t => { const f = lp(.5); put(t, .11, (u, k) => f(rnd()) * (1 - k) ** 2, .28); };
    const mid = f => 440 * 2 ** ((f - 69) / 12), loop = layer === 'loop', stop = loop ? 4.7 : 6.5, res = loop ? 99 : 8.5;
    for (let i = 0; i * .125 < dur; i++) { const t = i * .125, a = t < stop, b = t >= res; if (!a && !b) continue; const s = i % 16;
      if (s % 4 === 0) kick(t); if (s % 8 === 4) clap(t); if (s % 2 === 0) hat(t);
      if (a) { const r = [33, 33, 32, 31][Math.floor(i / 16) % 4]; if (s % 2 === 0) tone(t, mid(r + (s % 4 ? 12 : 0)), .12, .12); if (t > 3) tone(t, mid(r + 36 + [0, 3, 7, 10][i % 4]), .09, .035, i % 2 ? .5 : -.5); }
      if (b && t < dur - .4) { const ch = [[36, 0, 4, 7], [43, 0, 4, 7], [45, 0, 3, 7], [41, 0, 4, 7]][Math.floor((t - 8.5) / 2 + 4) % 4]; if (s % 4 !== 2) tone(t, mid(ch[0]), .12, .11); tone(t, mid(ch[0] + 24 + ch[1 + i % 3] + (i % 6 > 2 ? 12 : 0)), .11, .05, i % 2 ? .4 : -.4); } }
  }
  for (let i = 0; i < N; i++) { const f = Math.min(1, (N - i) / (SR * .06)); L[i] = Math.tanh(L[i] * .9) * f; R[i] = Math.tanh(R[i] * .9) * f; }
  return [L, R];
}
