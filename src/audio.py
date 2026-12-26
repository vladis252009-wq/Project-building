"""Synthesises music box, foley and ambience and mixes the narration. python audio.py VO_DIR OUT.wav"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
SR = 48000; N = 30 * SR; R = np.random.default_rng(7)
vo, out = sys.argv[1:3]
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
bus = {k: np.zeros((N, 2)) for k in ('music', 'fx', 'amb', 'vo')}
def put(b, t, x, g=1., pan=0.):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0: bus[b][i:i + n, 0] += x[:n] * g * np.cos((pan + 1) * np.pi / 4) * 1.414; bus[b][i:i + n, 1] += x[:n] * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def tine(midi, det=0., L=2.6):
    f = 440 * 2 ** ((midi - 69 + det) / 12); t = T(L)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.1) + .32 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 4) + .20 * np.sin(2 * np.pi * f * 5.41 * t) * np.exp(-t * 14) + .06 * np.sin(2 * np.pi * f * 8.9 * t) * np.exp(-t * 30)
    x[:200] += R.normal(0, .10, 200) * np.linspace(1, 0, 200); return x * np.minimum(1, t / .0015)
# original waltz in A minor: (bass, [melody eighth-notes])
BARS = [(57, [76, 0, 81, 0, 84, 83]), (53, [81, 0, 77, 0, 76, 0]), (52, [74, 0, 76, 77, 76, 0]), (57, [72, 0, 76, 0, 81, 0]),
        (50, [77, 0, 81, 0, 86, 84]), (57, [83, 0, 81, 0, 76, 0]), (52, [80, 0, 83, 0, 80, 76]), (57, [81, 0, 0, 76, 72, 0])]
def play(t0, t1, e, det=0., drift=0., g=1.):
    t, i = t0, 0
    while t < t1:
        b, m = BARS[i % 8]; step = e * (1 + drift * i)
        for j, n in enumerate(m):
            q = t + j * step + R.uniform(-.006, .006)
            if q < t1 and n: put('music', max(q, 0), tine(n, det * R.uniform(-1, 1)), .16 * g, R.uniform(-.25, .25))
            if q < t1 and j in (0, 2, 4): put('music', max(q, 0), tine(b + (0 if j == 0 else 12 if j == 2 else 19), det * R.uniform(-1, 1)), (.13 if j == 0 else .06) * g, -.2)
        t += 6 * step; i += 1
play(.0, 14.95, .29, .05); play(26.15, 29.2, .37, .22, .06, .9)
def step(lo=90, hi=700):
    t = T(.12); return (bp(R.normal(0, 1, len(t)), lo, hi) * np.exp(-t * 45) + .5 * np.sin(2 * np.pi * 85 * t) * np.exp(-t * 50))
def patter(a, b, rate, voices, g):
    for v in range(voices):
        t = a + R.random() / rate; r = rate * R.uniform(.93, 1.07); p = R.uniform(-.8, .8); gg = g * R.uniform(.4, 1)
        while t < b: put('fx', t, step(), gg * R.uniform(.8, 1.1), p); t += 1 / r
patter(0, 3.98, 3.6, 12, .10)                                    # a whole town of feet
patter(4, 5.66, 3.3, 1, .5); patter(5.67, 7.24, 3.6, 4, .22); patter(7.25, 9, 2.1, 1, .30)
patter(9, 14.98, 3.6, 4, .05); 
for k in range(9): put('fx', 11.1 + k * np.pi / 6.4, step(150, 1800), .32, .1)     # his own steps
for t in (9.42, 9.8, 10.18): put('fx', t, step(120, 1500), .5, -.1)
for t, f in ((4.35, 1900), (4.47, 2500)): x = T(.5); put('fx', t, np.sin(2 * np.pi * f * x) * np.exp(-x * 11), .06, -.3)   # till bell
t = T(1.75); put('fx', 7.25, lp(np.sign(np.sin(2 * np.pi * 52 * t)) + R.normal(0, .5, len(t)), 240), .05)                # treadmill motor
for a in (7.4, 8.25): t = T(.7); w = np.sin(np.pi * t / .7) ** 2; put('fx', a, lp(R.normal(0, 1, len(t)) * (1 + np.sin(2 * np.pi * 27 * t)), 520) * w, .32)   # snore
t = T(1.1); put('fx', 9.0, bp(R.normal(0, 1, len(t)), 1800, 8000) * np.exp(-t * 4), .13, -.3)                             # bus door
t = T(2.2); put('fx', 9.0, lp(np.sign(np.sin(2 * np.pi * 38 * t + .4 * np.sin(2 * np.pi * 9 * t))), 160) * np.exp(-t * .8), .09, -.4)
def wind(a, b, g):
    t = T(b - a); x = lp(R.normal(0, 1, len(t)), 420); x *= .6 + .4 * np.sin(2 * np.pi * .17 * t + 1); f = np.minimum(1, np.minimum(t / .25, 1)); put('amb', a, x * f, g)
wind(0, 4, .20); wind(9, 14.97, .24); wind(26, 30, .16)
# petrification: clusters of dry cracks over a grinding bed
def crackle(a, b, n, g):
    for q in np.sort(R.uniform(a, b, n)):
        t = T(.09); f = R.uniform(700, 4200); put('fx', q, bp(R.normal(0, 1, len(t)), f * .6, f * 1.6) * np.exp(-t * R.uniform(50, 160)), g * R.uniform(.2, 1) ** 2, R.uniform(-.5, .5))
    t = T(b - a); x = lp(bp(R.normal(0, 1, len(t)), 60, 900) * (.4 + .6 * np.abs(lp(R.normal(0, 1, len(t)), 9)) * 25).clip(0, 2), 700); put('fx', a, x * np.minimum(1, t / .5) * np.minimum(1, (b - a - t) / .02), g * .22)
crackle(19.3, 21, 70, .8); crackle(21, 25.58, 230, .85)
t = T(4.58); u = t / 4.58; dr = sum(np.sin(2 * np.pi * f * t * (1 + .010 * u) + p) for f, p in ((55, 0), (58.3, 1), (82.5, 2), (110.7, .5))) + .5 * u * np.sin(2 * np.pi * (220 * t + 60 * t * u)) 
put('amb', 21, lp(dr, 600) * (.15 + .85 * u ** 1.6), .15)
q = 21.1
while q < 25.4:
    t = T(.3)
    for d, g in ((0, 1.), (.17, .7)): put('fx', q + d, np.sin(2 * np.pi * (48 * t + 14 * np.exp(-t * 30) / 30 * -1)) * np.exp(-t * 14) * np.minimum(1, t / .004), .75 * g)
    q += .80 - .07 * (q - 21.1)
patter(21.2, 23.4, 6.5, 1, .22)
t = T(.42); put('fx', 25.58, (np.sin(2 * np.pi * 41 * t) + .5 * lp(R.normal(0, 1, len(t)), 300)) * np.exp(-t * 11), .9)     # slam to black
for a, f, p in ((26.3, 3300, -.6), (26.52, 3700, -.6), (27.5, 2900, .6), (27.66, 3300, .6), (27.8, 3000, .6)): t = T(.11); put('amb', a, np.sin(2 * np.pi * (f * t + 2600 * t * t)) * np.sin(np.pi * t / .11) ** 2, .035, p)
t = T(.7); put('fx', 28.05, lp(bp(R.normal(0, 1, len(t)), 90, 800), 600) * np.sin(np.pi * t / .7) ** 2, .7)                 # stone eyes grinding
# reverb
def verb(x, L, w, damp):
    t = T(L); o = x.copy()
    for c in (0, 1): ir = lp(R.normal(0, 1, len(t)) * np.exp(-t * 6.9 / L), damp); ir /= np.sqrt((ir ** 2).sum()); o[:, c] += w * fftconvolve(x[:, c], ir)[:N]
    return o
for n, t in (('n1', .10), ('n2', 4.45), ('n3', 6.62), ('n4', 11.55), ('n5', 26.12), ('n6', 28.02)):
    a, sr = sf.read(f'{vo}/{n}.wav'); a = resample_poly(a, 2, 1); a = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), a); a = a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .135; put('vo', t, a); print(n, t, round(t + len(a) / SR, 2))
env = np.abs(bus['vo'][:, 0]); k = int(.25 * SR); env = fftconvolve(env, np.ones(k) / k)[k // 2:][:N]; duck = 1 - .42 * np.clip(env / .05, 0, 1)
bus['music'] = verb(bus['music'], 2.2, .40, 5000); bus['fx'] = verb(bus['fx'], .9, .16, 3500); bus['vo'] = verb(bus['vo'], .8, .05, 4000)
m = (bus['music'] + bus['fx'] + bus['amb']) * duck[:, None] + bus['vo']
g = np.ones(N); f = int(.03 * SR)
for a, b in ((15.0, 19.25), (25.98, 26.0)): i, j = int(a * SR), int(b * SR); g[i:j] = 0; g[i - f:i] = np.linspace(1, 0, f)      # every sound cuts out
g[-int(.15 * SR):] = np.linspace(1, 0, int(.15 * SR)); m *= g[:, None]
m = np.tanh(m * 1.15); m *= .89 / np.abs(m).max(); sf.write(out, m, SR, subtype='PCM_16')
for a in range(0, 30, 2): print(a, round(20 * np.log10(np.sqrt((m[a * SR:(a + 2) * SR] ** 2).mean()) + 1e-6), 1), end=' | ')
