"""The town: houses, shops, clock tower, square, bus, plants, street furniture."""
from core import *
import random
P = plastic
W, TRIM, GLASS = '#fff6ea', '#fffaf2', '#ffd58a'


def window(g, x, y, z, w=.9, h=1.2, lit=True, shutters=None, box=True):
    """Window on a wall whose outside faces -Y at depth y."""
    tr = P(TRIM)
    g.box((w, .06, h), (x, y - .0, z), glow('#ffc878', 1.7) if lit else P('#8fa9cf', rough=.08), .01, k=1)
    for s in (-1, 1): g.box((.09, .14, h + .16), (x + s * w / 2, y - .04, z), tr, .025, k=2)
    g.box((w + .2, .16, .10), (x, y - .05, z + h / 2 + .04), tr, .03, k=2); g.box((w + .3, .24, .09), (x, y - .08, z - h / 2 - .04), tr, .03, k=2)
    g.box((.045, .09, h), (x, y - .03, z), tr, .012, k=1); g.box((w, .09, .045), (x, y - .03, z + h * .12), tr, .012, k=1)
    if lit:   # curtains
        c = P('#f6c3cf', rough=.7)
        for s in (-1, 1): g.box((.17, .07, h), (x + s * (w / 2 - .11), y - .012, z), c, .02, k=1)
    if shutters:
        m = P(shutters)
        for s in (-1, 1):
            g.box((.34, .07, h + .1), (x + s * (w / 2 + .24), y - .035, z), m, .02, k=2)
            for i in range(5): g.box((.25, .05, .05), (x + s * (w / 2 + .24), y - .07, z - h * .36 + i * h * .18), m, .015, k=1, rot=(.4, 0, 0))
    if box:
        g.box((w + .16, .26, .20), (x, y - .20, z - h / 2 - .19), P('#c98a68'), .04, k=2)
        r = random.Random(int(x * 37 + z * 91))
        for i in range(6):
            q = x - w / 2 + .05 + i * w / 5.4
            g.box((.15, .17, .15), (q, y - .21, z - h / 2 - .05), P('#86c08a'), .05, k=2)
            g.ball(.062, (q + .03, y - .27, z - h / 2 + .04 + r.random() * .05), P(r.choice(['#ff8fa8', '#ffe07a', '#ffffff', '#c79bf0'])), seg=8, rings=6)


def door(g, x, y, col, h=2.35):
    tr, d = P(TRIM), P(col)
    g.box((1.15, .10, h), (x, y, h / 2 + .3), d, .03, k=2)
    for s in (-1, 1):
        g.box((.13, .2, h + .1), (x + s * .62, y - .04, h / 2 + .32), tr, .03, k=2)
        for z in (.75, 1.55): g.box((.36, .05, .62), (x + s * .25, y - .05, z), d, .025, k=2)
    g.box((1.5, .24, .16), (x, y - .06, h + .38), tr, .04, k=2); g.box((.8, .06, .26), (x, y - .035, h + .06), glow('#ffd08a', 1.6), .02, k=1)
    g.ball(.055, (x + .43, y - .11, 1.32), P('#f0c95a', metal=.7), seg=12, rings=8)
    g.box((1.9, .7, .16), (x, y - .4, .22), P('#e6d9da'), .04, k=2); g.box((1.9, .5, .15), (x, y - .85, .08), P('#e6d9da'), .04, k=2)
    g.box((.95, .5, .03), (x, y - .42, .315), P('#d98a72', rough=.9), .012, k=1)


def gable_roof(g, w, d, z, h, col, over=.45):
    """Ridge along X; shingled rows on both slopes."""
    a = math.atan2(h, d / 2); L = math.hypot(h, d / 2) + over; n = 8; m = P(col, rough=.5)
    for s in (-1, 1):
        for i in range(n):
            t = (i + .5) / n * L
            y, zz = s * (d / 2 + over * math.cos(a) - t * math.cos(a)), z - over * math.sin(a) + t * math.sin(a)
            for k in range(3):
                ww = (w + 2 * over) / 3
                g.box((ww - .02, L / n * 1.3, .10), ((k - 1) * ww, y, zz + .07), m, .035, k=1, rot=(-s * a + s * .10, 0, 0))
        for e in (-1, 1): g.box((.10, L, .22), (e * (w / 2 + over), s * (d / 4 + over * math.cos(a) / 2), z + h / 2 - over * math.sin(a) / 2 - .02), P(TRIM), .03, k=1, rot=(-s * a, 0, 0))
    g.box((w + 2 * over + .1, .28, .16), (0, 0, z + h + .13), P(col, rough=.5), .06, k=2)


def house(col, roof, dcol, shut, two=True, seed=0):
    r = random.Random(seed); g = Geo(); wl = P(col, tex='siding', rough=.5)
    w, d, h = 6.4 + r.random() * .8, 6.2, 5.6 if two else 3.3
    g.box((w + .25, d + .25, .4), (0, 0, .1), P('#d9cdd6', tex='brick'), .04, k=1); g.box((w, d, h), (0, 0, .3 + h / 2), wl, .05, k=2)
    for a in (-1, 1):
        for b in (-1, 1): g.box((.22, .22, h), (a * w / 2, b * d / 2, .3 + h / 2), P(TRIM), .03, k=1)
    rh = 2.3; g.prism([(-d / 2, 0), (d / 2, 0), (0, rh)], w - .05, (0, 0, h + .3), wl, (0, 0, math.pi / 2))
    gable_roof(g, w, d, h + .3, rh, roof)
    y = -d / 2; dx = r.choice((-1.6, 0, 1.6)); door(g, dx, y, dcol)
    xs = [x for x in (-2.0, 0, 2.0) if abs(x - dx) > 1.3]
    for x in xs: window(g, x, y, 1.95, shutters=shut if len(xs) < 3 else None, lit=r.random() < .8)
    if two:
        for x in (-2.0, 0, 2.0): window(g, x, y, 4.55, .85, 1.15, shutters=shut if x else None, lit=r.random() < .6, box=x != 0)
        g.box((w + .1, .12, .16), (0, y, 3.3), P(TRIM), .03, k=1)
    # sides
    for s in (-1, 1):
        q = Geo(); window(q, 0, 0, 1.95, lit=r.random() < .5, box=False)
        if two: window(q, 0, 0, 4.55, lit=r.random() < .5, box=False)
        for v, n in zip(q.v, q.n):
            pass
        R = rotm((0, 0, s * math.pi / 2)); c0 = g.c
        for m in q.mats:
            if m not in g.mats: g.mats.append(m)
        for v, n in zip(q.v, q.n): g.v.append(v @ R.T + np.array([s * w / 2, 0, 0])); g.n.append(n @ R.T)
        g.f += [[i + c0 for i in f] for f in q.f]; g.m += [g.mats.index(q.mats[i]) for i in q.m]; g.c += q.c
    # chimney, porch awning, lamp
    cx = -1.9 if dx > 0 else 1.9
    g.box((.75, .75, 2.0), (cx, .9, h + 2.2), P('#e3a08c', tex='brick'), .03, k=1); g.box((.95, .95, .18), (cx, .9, h + 3.2), P(TRIM), .04, k=1); g.cyl(.16, .3, (cx, .9, h + 3.4), P('#c97b62'), seg=12)
    g.box((2.1, 1.25, .12), (dx, y - .55, 3.02), P(roof, rough=.5), .04, k=2, rot=(.22, 0, 0))
    for s in (-1, 1): g.box((.12, .12, 2.75), (dx + s * .9, y - 1.0, 1.4), P(TRIM), .03, k=1)
    g.ball(.09, (dx + .85, y - .16, 2.2), glow('#ffdf9e', 5), seg=10, rings=8)
    return g.mesh('house')


def shop(col, stripe, icon, seed=0):
    g = Geo(); w, d, h = 6.8, 6.2, 5.0; y = -d / 2
    g.box((w, d, h), (0, 0, h / 2), P(col, tex='brick', rough=.55), .05, k=2)
    g.box((w + .35, d + .35, .35), (0, 0, h + .05), P(TRIM), .08, k=2); g.box((w + .1, d + .1, .5), (0, 0, h + .4), P(col, rough=.5), .06, k=2)
    for i in range(9): g.box((.3, .2, .22), (-w / 2 + .4 + i * (w - .8) / 8, y - .15, h - .22), P(TRIM), .04, k=1)
    g.box((4.0, .1, 2.1), (-.9, y, 1.55), glow('#ffd79a', 1.4), .02, k=1)
    for x in (-2.95, -.9, 1.15): g.box((.12, .2, 2.3), (x, y - .03, 1.55), P(TRIM), .03, k=1)
    for z in (.45, 2.65): g.box((4.3, .24, .16), (-.9, y - .04, z), P(TRIM), .04, k=1)
    g.box((4.3, .16, .4), (-.9, y - .02, .2), P(stripe), .03, k=1)
    r = random.Random(seed)
    for i in range(9): g.box((.3, .14, .25 + r.random() * .5), (-2.6 + i * .43, y - .035, .72), P(r.choice(['#ff9fae', '#8fd3c8', '#ffe08a', '#b9a5e6', '#f08c7a'])), .04, k=2)
    door(g, 2.35, y, stripe, 2.2)
    n = 12
    for i in range(n):
        m = P(stripe if i % 2 else '#fffaf2', rough=.6); x = -w / 2 + .25 + (i + .5) * (w - .5) / n
        g.box(((w - .5) / n, 1.5, .07), (x, y - .7, 3.0), m, .02, k=1, rot=(.42, 0, 0)); g.cyl((w - .5) / n / 2, .06, (x, y - 1.38, 2.70), m, (math.pi / 2, 0, 0), seg=14)
    for x in (-2, 2): window(g, x * 1.0, y, 4.15, .9, .95, lit=x < 0, box=False)
    # hanging picture sign, no lettering
    g.box((.08, 1.2, .08), (-3.1, y - .6, 3.75), P('#4a3f55'), .02, k=1); g.cyl(.52, .12, (-3.1, y - .85, 3.12), P(TRIM), (0, math.pi / 2, 0)); g.cyl(.45, .15, (-3.1, y - .85, 3.12), P(stripe), (0, math.pi / 2, 0))
    c = (-3.1, y - .85, 3.12)
    if icon == 'donut': g.tube([(0, .2 * math.cos(a), .2 * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]], .10, P('#ff9fc0'), closed=True, loc=c)
    elif icon == 'cup': g.cyl(.17, .34, c, P('#fffaf2')); g.tube([(0, .16, .08), (0, .28, .06), (0, .27, -.08), (0, .15, -.1)], .03, P('#fffaf2'), loc=c)
    else: g.box((.26, .3, .4), c, P('#ffd27a'), .08)
    return g.mesh('shop')


def town_hall():
    g = Geo(); a, t = P('#f3d6e2', tex='siding', rough=.5), P(TRIM)
    g.box((13, 8, 6.5), (0, 0, 3.25), a, .06, k=2); g.box((13.5, 8.5, .4), (0, 0, 6.6), t, .1, k=2)
    gable_roof(g, 13, 8, 6.7, 2.6, '#8c86c9')
    g.box((4.4, 3.0, 12.5), (0, -3.6, 6.25), P('#ffeede', tex='siding', rough=.5), .06, k=2)
    for z in (6.7, 12.5): g.box((4.9, 3.5, .4), (0, -3.6, z), t, .1, k=2)
    g.lathe([(3.4, 12.7), (2.3, 14.2), (.9, 17.0), (.08, 19.6), (0, 19.7)], (0, -3.6, 0), P('#8c86c9', rough=.5), (0, 0, 0), seg=4, sy=.75)
    g.ball(.28, (0, -3.6, 19.8), P('#f0c95a', metal=.6))
    c = (0, -5.12, 10.0); rx = (math.pi / 2, 0, 0)
    g.cyl(1.55, .22, c, P('#f0c95a', metal=.4), rx, seg=48); g.cyl(1.36, .30, c, glow('#fff0cc', 1.25), rx, seg=48)
    dk = P('#3a3044')
    for i in range(12):
        q = i * math.pi / 6; g.box((.09, .05, .24), (1.12 * math.sin(q), -5.29, 10 + 1.12 * math.cos(q)), dk, .02, k=1, rot=(0, q, 0))
    for q, l in ((-1.0, .72), (.35, 1.0)): g.box((.10, .05, l), (l / 2 * math.sin(q), -5.31, 10 + l / 2 * math.cos(q)), dk, .02, k=1, rot=(0, q, 0))
    g.ball(.12, (0, -5.32, 10), dk)
    for x in (-4.9, -3.1, 3.1, 4.9):
        for z in (2.0, 4.8): window(g, x, -4.0, z, .95, 1.5, box=False)
    door(g, 0, -5.1, '#c9717f', 2.9); window(g, 0, -5.1, 5.2, 1.1, 1.5, box=False)
    return g.mesh('hall')


def tree(leaf, seed=0, h=1.):
    r = random.Random(seed); g = Geo(); t = P('#a9785c', rough=.7)
    g.lathe([(.34, 0), (.22, .35), (.17, 1.2), (.15, 2.4 * h)], (0, 0, 0), t, seg=10)
    g.tube([(0, 0, 1.6 * h), (.45, .1, 2.2 * h), (.7, .15, 2.7 * h)], .08, t); g.tube([(0, 0, 1.7 * h), (-.4, -.15, 2.3 * h), (-.55, -.2, 2.7 * h)], .07, t)
    m, m2 = P(leaf, rough=.6), P(leaf, rough=.61)
    for x, y, z, s in ((0, 0, 3.4, 2.1), (.75, .2, 2.95, 1.35), (-.7, -.25, 3.0, 1.4), (.1, -.75, 2.9, 1.2), (-.1, .8, 3.0, 1.25), (.2, .1, 4.35, 1.25), (-.55, .3, 3.95, 1.0)):
        s *= .9 + r.random() * .2; g.box((s, s, s * .82), (x, y, z * h), r.choice((m, m2)), s * .24, rot=(r.uniform(-.15, .15), r.uniform(-.15, .15), r.uniform(0, 1.5)))
    for i in range(16):
        a, b = r.uniform(0, 6.28), r.uniform(-.2, 1.3); q = 1.22
        g.box((.42,) * 3, (q * math.cos(a) * math.cos(b), q * math.sin(a) * math.cos(b), (3.4 + 1.05 * math.sin(b)) * h), m, .13, k=2, rot=(a, b, a))
    return g.mesh('tree')


def lamp():
    g = Geo(); d = P('#5b5675', rough=.4)
    g.lathe([(.24, 0), (.24, .12), (.15, .2), (.12, .5), (.065, .62), (.055, 3.2), (.10, 3.28), (.10, 3.36), (0, 3.36)], (0, 0, 0), d, seg=14)
    g.lathe([(.13, 3.34), (.24, 3.75), (0, 3.75)], (0, 0, 0), glow('#ffe2a6', 6), seg=6); g.lathe([(.32, 3.74), (.30, 3.82), (.10, 4.0), (.03, 4.12), (0, 4.12)], (0, 0, 0), d, seg=6)
    for i in range(6): a = i * math.pi / 3; g.tube([(.135 * math.cos(a), .135 * math.sin(a), 3.34), (.25 * math.cos(a), .25 * math.sin(a), 3.76)], .014, d, seg=5)
    g.tube([(-.42, 0, 3.0), (.42, 0, 3.0)], .022, d)
    return g.mesh('lamp')


def bench():
    g = Geo(); w, i = P('#d79a72', rough=.55), P('#5b5675')
    for k in range(4): g.box((1.9, .12, .06), (0, -.2 + k * .14, .5), w, .02, k=2)
    for k in range(3): g.box((1.9, .05, .13), (0, .30 + k * .035, .68 + k * .17), w, .02, k=2, rot=(-.2, 0, 0))
    for s in (-1, 1):
        g.tube([(s * .8, -.25, 0), (s * .8, -.24, .46), (s * .8, .26, .46), (s * .8, .40, 1.1)], .035, i); g.tube([(s * .8, .3, 0), (s * .8, .26, .46)], .035, i); g.tube([(s * .8, -.24, .46), (s * .8, -.22, .72), (s * .8, .3, .74)], .03, i)
    return g.mesh('bench')


def fence(n=6, gate=False):
    g = Geo(); w = P(TRIM)
    for i in range(n): g.box((.15, .05, .72), (i * .27, 0, .44), w, .02, k=1); g.box((.106, .05, .106), (i * .27, 0, .80), w, .015, k=1, rot=(0, math.pi / 4, 0))
    for z in (.28, .62): g.box((n * .27, .05, .08), ((n - 1) * .135, .04, z), w, .015, k=1)
    return g.mesh('fence')


def hedge(w):
    g = Geo(); r = random.Random(3); m = P('#8cc79a', rough=.65)
    g.box((w, .6, .62), (0, 0, .33), m, .12)
    for i in range(int(w * 7)): g.box((.26,) * 3, (r.uniform(-w / 2 + .1, w / 2 - .1), r.uniform(-.24, .24), .58 + r.random() * .08), m, .08, k=2, rot=(r.random(), r.random(), r.random()))
    for i in range(int(w * 3)): g.ball(.06, (r.uniform(-w / 2, w / 2), r.choice((-.31, .31)), r.uniform(.25, .7)), P(r.choice(['#ffb3c7', '#fff2c0'])), seg=8, rings=6)
    return g.mesh('hedge')


def hydrant():
    g = Geo(); m = P('#f08c7a'); g.lathe([(.2, 0), (.2, .08), (.14, .1), (.14, .55), (.18, .57), (.18, .62), (.13, .72), (.05, .8), (.05, .86), (0, .86)], (0, 0, 0), m, seg=16)
    g.cyl(.07, .44, (0, 0, .42), m, (0, math.pi / 2, 0)); g.cyl(.09, .2, (0, -.12, .42), P('#ffe08a'), (math.pi / 2, 0, 0)); return g.mesh('hydrant')


def mailbox(c):
    g = Geo(); g.box((.10, .10, 1.0), (0, 0, .5), P(TRIM), .02, k=1); g.box((.28, .50, .28), (0, 0, 1.12), P(c), .10); g.box((.03, .05, .22), (.16, .05, 1.28), P('#f06a6a'), .01, k=1); return g.mesh('mail')


def bus():
    """Local: forward +Y, door on the +X side. Origin on the ground at centre."""
    g = Geo(); a, c, tr = P('#ffcf70', rough=.3), P('#fff4de', rough=.3), P('#6f86b5', rough=.35)
    L = 8.2; X = 1.25; gl = P('#7b93bd', rough=.06); dk = P('#383246', rough=.6)
    for s in (-1, 1):
        # side shell is split so the doorway is truly open
        spans = [(-L / 2, L / 2)] if s < 0 else [(-L / 2, 1.75), (3.0, L / 2)]
        for y0, y1 in spans:
            g.box((.14, y1 - y0, 1.15), (s * X, (y0 + y1) / 2, .98), a, .05); g.box((.16, y1 - y0, .10), (s * X, (y0 + y1) / 2, 1.18), tr, .03, k=2)
            g.box((.14, y1 - y0, .22), (s * X, (y0 + y1) / 2, 2.62), c, .05)
        for i in range(8):
            y = -L / 2 + .12 + i * (L - .24) / 7
            if s > 0 and 1.8 < y < 2.95: continue
            g.box((.13, .14, 1.1), (s * X, y, 2.05), c, .04, k=2)
        for i in range(5 if s > 0 else 7):
            y = -L / 2 + .12 + (i + .5) * (L - .24) / 7; g.box((.03, 1.05, 1.02), (s * (X - .02), y, 2.03), glow('#ffd9a0', .75) if i % 3 else gl, .01, k=1)
        for y in (-2.5, 2.35 + .0 if s < 0 else 3.52):
            g.cyl(.50, .34, (s * (X - .10), y if s < 0 or y < 0 else 3.5, .50), dk, (0, math.pi / 2, 0), b=.07, seg=32); g.cyl(.28, .36, (s * (X - .09), y if s < 0 or y < 0 else 3.5, .5), c, (0, math.pi / 2, 0), b=.04)
            for k in range(6): q = k * math.pi / 3; g.ball(.035, (s * (X + .09), (y if s < 0 or y < 0 else 3.5) + .18 * math.cos(q), .5 + .18 * math.sin(q)), tr, seg=8, rings=6)
            if y < 0 or s > 0: g.tube([(s * (X + .05), (y if y < 0 else 3.5) + .6 * math.cos(q), .5 + .6 * math.sin(q)) for q in [i * math.pi / 12 for i in range(13)]], .055, tr)
    g.box((2.64, L + .1, .34), (0, 0, 2.86), c, .15); g.box((1.6, 2.4, .2), (0, -1, 3.07), c, .08); g.box((2.4, L - .1, .12), (0, 0, .56), dk, .02, k=1)
    for s in (-1, 1):
        g.box((2.6, .16, 1.15), (0, s * L / 2, .98), a, .06); g.box((2.6, .14, .3), (0, s * L / 2, 2.6), c, .06); g.box((2.3, .05, 1.05), (0, s * (L / 2 - .01), 2.0), gl, .02, k=1)
        for x in (-1.2, 1.2): g.box((.16, .15, 1.1), (x, s * L / 2, 2.05), c, .05)
        g.box((2.7, .2, .2), (0, s * (L / 2 + .07), .52), tr, .07)
        for x in (-.92, .92): g.cyl(.17, .1, (x, s * (L / 2 + .08), .95), glow('#fff0c0', 4) if s > 0 else glow('#ff6a5a', 2.2), (math.pi / 2, 0, 0)); g.cyl(.21, .08, (x, s * (L / 2 + .06), .95), c, (math.pi / 2, 0, 0))
    g.box((1.4, .1, .3), (0, L / 2 + .09, .9), tr, .05); g.box((1.5, .08, .3), (0, L / 2 + .06, 2.62), glow('#ffb765', 1.5), .04, k=2)
    # doorway: frame, folded leaves, steps, warm interior
    for y in (1.78, 2.97): g.box((.2, .10, 2.15), (X, y, 1.55), tr, .03, k=2)
    for y, r in ((1.92, .5), (2.83, -.5)): g.box((.30, .05, 1.95), (X + .13, y, 1.5), tr, .02, k=2, rot=(0, 0, r)); g.box((.2, .06, 1.5), (X + .13, y, 1.6), gl, .02, k=1, rot=(0, 0, r))
    for i in range(3): g.box((.40, 1.16, .16), (X - .16 - i * .32, 2.38, .40 + i * .17), P('#8d86a8'), .03, k=2); g.box((.05, 1.14, .02), (X + .02 - i * .32, 2.38, .485 + i * .17), P('#ffe08a'), .008, k=1)
    g.box((.05, 1.3, 2.0), (-.35, 2.38, 1.8), P('#f5dcb8'), .01, k=1)
    for i in range(4):
        for x in (-.75, .55): g.box((.75, .16, .7), (x, -3.2 + i * 1.15, 1.35), P('#e8788a'), .06)
    g.box((.05, .22, .34), (X + .28, 4.0, 2.0), tr, .02); g.tube([(X, 3.95, 2.3), (X + .28, 4.0, 2.2)], .02, dk)
    return g.mesh('bus')


def bus_stop():
    g = Geo(); d = P('#5b5675'); g.cyl(.05, 2.9, (0, 0, 1.45), d); g.cyl(.2, .08, (0, 0, .04), d); g.box((.08, .75, .75), (0, 0, 2.6), P('#6fb3e0'), .1, k=3)
    g.box((.10, .5, .3), (0, 0, 2.62), P(TRIM), .06); g.box((.115, .4, .10), (0, 0, 2.67), P('#6fb3e0'), .02, k=1)
    for y in (-.14, .14): g.cyl(.06, .12, (0, y, 2.46), P(TRIM), (0, math.pi / 2, 0), seg=14)
    return g.mesh('stop')


def pedestal(w=1.25, h=.62, moss=.7):
    g = Geo(); s = stone('#e8e0dc', moss)
    g.box((w + .3, w + .3, .16), (0, 0, .08), s, .03, k=2); g.box((w, w, h - .26), (0, 0, h / 2 + .02), s, .03, k=2); g.box((w + .16, w + .16, .14), (0, 0, h - .07), s, .035, k=2)
    g.box((.5, .03, .18), (0, -w / 2 - .01, h / 2 + .03), P('#b08d4a', metal=.7, rough=.4), .01, k=1)
    return g.mesh('ped')


def fountainless_flowerbed(r=1.6):
    g = Geo(); R = random.Random(8); g.lathe([(r, 0), (r, .34), (r - .22, .36), (r - .22, .26), (0, .3)], (0, 0, 0), P('#e6d9da', rough=.6), seg=28)
    for i in range(60):
        a, q = R.uniform(0, 6.28), (r - .35) * math.sqrt(R.random()); p = (q * math.cos(a), q * math.sin(a))
        g.box((.24, .24, .2), (*p, .36), P('#86c08a'), .07, k=2, rot=(0, 0, a)); g.ball(.075, (*p, .5 + .1 * R.random()), P(R.choice(['#ff8fa8', '#ffe07a', '#ffffff', '#c79bf0'])), seg=8, rings=6)
    return g.mesh('bed')


def bunting(x0, x1, z, sag, seed=0):
    g = Geo(); n = 15; cs = ['#ff9fae', '#ffe08a', '#8fd3c8', '#b9a5e6', '#ffb98a']
    pt = lambda t: (x0 + (x1 - x0) * t, 0, z - sag * (1 - (2 * t - 1) ** 2)); g.tube([pt(i / 24) for i in range(25)], .015, P(TRIM), seg=5)
    for i in range(n): x, _, zz = pt((i + .5) / n); g.prism([(-.2, 0), (.2, 0), (0, -.45)], .02, (x, 0, zz), P(cs[i % 5], rough=.6))
    return g.mesh('bunt')


PAL = [('#ffc9d2', '#c9798f', '#8fb8e0', '#fff6ea'), ('#c5e8dc', '#7fa3b8', '#f29a7e', '#6fae9f'), ('#fff0c4', '#e09a7a', '#8fc7b0', '#e8a88a'),
       ('#d5cdf2', '#8b82bd', '#ffd27a', '#8b82bd'), ('#c4e0f7', '#7b8fc4', '#f08c9a', '#fff6ea'), ('#ffd9bd', '#c98573', '#7fb5b0', '#7fb5b0')]
KERB = .14


def build_town(detail=1., plaza_far=True, y0=-52, y1=66):
    """Street runs along Y (x -4..4), pavements to |x|=7. The square is x 7.4..27, y 7..33."""
    P_ = place
    Geo().box((400, 400, .2), (0, 60, -.12), P('#a5d6a0', tex='studs', rough=.6), .01, k=1).obj('grass')
    g = Geo(); g.box((8, 150, .1), (0, 10, -.045), P('#8d86a3', tex='asphalt', rough=.75), .01, k=1)
    for i in range(38): g.box((.16, 1.7, .012), (0, -60 + i * 3.6, .008), P('#fff3d6'), .004, k=1)
    for s in (-1, 1):
        g.box((3.0, 150, .30), (s * 5.65, 10, -.016), P('#ecdde2', tex='tiles', rough=.6), .02, k=1); g.box((.26, 150, .32), (s * 4.13, 10, -.005), P('#fff6f0'), .05, k=2)
    for i in range(6): g.box((.55, 2.6, .014), (-2.75 + i * 1.1, 3.6, .009), P('#fff8ea'), .004, k=1)
    g.obj('road')
    houses = [house(*PAL[i], two=i != 2, seed=i) for i in range(6)]
    shops = [shop('#ffd6c9', '#f08c9a', 'donut', 1), shop('#cfe9f2', '#6fb3c9', 'cup', 2), shop('#e6dcf7', '#a48bd9', 'box', 3)]
    leaves = ['#9ed3a0', '#b7dd9c', '#ffb9cb', '#8fcbb0', '#ffcfa6']; trees = [tree(c, i, .9 + .1 * (i % 3)) for i, c in enumerate(leaves)]
    lp, bn, fn, hg = lamp(), bench(), fence(), hedge(2.6)
    r = random.Random(5); lamps = []
    ys = [y0 + 8.6 * i for i in range(int((y1 - y0) / 8.6) + 1)]
    for i, y in enumerate(ys):
        for s in (-1, 1):
            if s > 0 and 3 < y < 37: continue
            shp = (i + (s > 0)) % 3 == 1
            P_(shops[(i // 2) % 3] if shp else houses[(i * 2 + (s > 0) * 3) % 6], (s * (10.4 if shp else 11.6), y, 0), (0, 0, s * -math.pi / 2 if s < 0 else -math.pi / 2))
            if s < 0: bpy.context.scene.collection.objects[-1].rotation_euler.z = math.pi / 2
            if not shp:
                for k in (-1, 1): P_(fn, (s * 7.35, y + (1.75 if k > 0 else -3.2), 0), (0, 0, math.pi / 2))
                P_(hg, (s * 8.0, y + 2.6, 0), (0, 0, math.pi / 2)); P_(mailbox(PAL[i % 6][2]), (s * 6.95, y - .9, KERB), (0, 0, s * math.pi / 2)) if i % 2 else None
            P_(trees[r.randrange(5)], (s * 9.2, y + 4.3, 0), (0, 0, r.uniform(0, 6)), scale=r.uniform(.8, 1.05))
    for i, y in enumerate(range(y0 + 4, y1, 11)):
        for s in (-1, 1): P_(lp, (s * 4.75, y + (5 if s > 0 else 0), KERB)); lamps.append((s * 4.75, y + (5 if s > 0 else 0), 3.6))
        if i % 2 == 0: P_(bn, (-6.6, y + 3, KERB), (0, 0, math.pi / 2)); 
    for i, y in enumerate((-30, -8, 16, 40)): P_(bunting(-7.2, 7.2, 6.3, 1.2, i), (0, y, 0))
    P_(town_hall(), (0, 74, 0)); P_(hydrant(), (4.9, 1.0, KERB)); P_(hydrant(), (-4.9, -21, KERB))
    # the square
    g = Geo(); g.box((20.2, 26, .30), (17.2, 20, -.01), P('#e3d3dd', tex='tiles', rough=.6), .02, k=1)
    for (cx, cy, w, d) in ((17.2, 33, 20.2, .3), (27.3, 20, .3, 26), (17.2, 7, 20.2, .3)): g.box((w, d, .45), (cx, cy, .1), P('#fff2ea'), .06, k=2)
    g.obj('square')
    P_(fountainless_flowerbed(1.7), (17, 20, KERB))
    for i in range(7): P_(houses[(i * 5 + 1) % 6], (33.5, 1 + i * 8.2, 0), (0, 0, -math.pi / 2)); P_(trees[(i * 3) % 5], (29.4, 4.6 + i * 6.2, 0), (0, 0, i), scale=.95)
    for i in range(4): P_(trees[(i + 2) % 5], (10 + i * 5.2, 35.2, 0), (0, 0, i * 2)); P_(trees[(i + 1) % 5], (10.5 + i * 5.2, 5.2, 0), (0, 0, i * 3), scale=.8)
    for x, y, rz in ((13.2, 32.2, 0), (21, 32.2, 0), (26.3, 14, -math.pi / 2), (26.3, 26, -math.pi / 2)): P_(bn, (x, y, KERB), (0, 0, rz))
    for x, y in ((9, 8.4), (9, 31.6), (25.6, 8.4), (25.6, 31.6), (17, 24.5)): P_(lp, (x, y, KERB)); lamps.append((x, y, 3.6))
    # distance: hills, clouds
    g = Geo()
    for x, y, a, h, c in ((-70, 130, 60, 15, '#b8d8b0'), (40, 160, 80, 17, '#c4cfe0'), (95, 110, 55, 24, '#b9d6b6'), (-120, 60, 55, 20, '#c0dab4'), (120, 20, 50, 20, '#c0dab4'), (-20, 190, 90, 19, '#cdc6e0'), (85, -40, 40, 15, '#b9d6b6'), (-85, -50, 40, 15, '#b9d6b6')):
        g.ball((a, a * .7, h), (x, y, -2), P(c, rough=.8), seg=48, rings=24)
    g.obj('hills')
    rr = random.Random(2)
    for i in range(12):
        g = Geo(); m = glow_cloud()
        for k in range(7): s = rr.uniform(5, 11); g.box((s * 1.5, s, s * .6), ((k - 3) * 5.0, rr.uniform(-2, 2), rr.uniform(-1, 1) + 2.4 - abs(k - 3) * .8), m, s * .25)
        a = -1.6 + i * .29; g.obj('cloud', (230 * math.sin(a), 230 * math.cos(a), rr.uniform(38, 105)), (0, 0, -a), scale=rr.uniform(.7, 1.3))
    return lamps


def glow_cloud():
    return P('#ffe6e0', rough=.95, coat=0, emit=.18)


def statue_square(skip=()):
    """Residents who stopped. Frozen mid-gesture, on plinths."""
    from characters import Char, Look, RES, phone
    ped = pedestal(); out = []
    poses = [lambda c: c.jog(1.1), lambda c: c.dance(.9, 0), lambda c: c.kneel(.3), lambda c: c.walk(1.3), lambda c: c.dance(1.2, 2), lambda c: c.march(1.5),
             lambda c: (c.idle(0), c.arms(-1.0, -1.25, .05, -.2, .05), c.r('head', .3, 0, .1)), lambda c: (c.idle(0), c.arms(-2.7, -.3, -.3, -1.6, .15), c.r('head', -.25, 0, .3)), lambda c: c.dance(2.2, 1), lambda c: c.jog(4.2)]
    spots = [(9.6, 11.6), (9.7, 14.3), (9.6, 9.0), (9.6, 17.0), (9.6, 24.2), (9.8, 27.0), (9.6, 29.8), (13.2, 10.2), (13.4, 14.2), (13.0, 26.6), (13.5, 30.4), (18.4, 11.2), (18.6, 28.4), (22.4, 13.4), (22.6, 26.0), (22.8, 19.8), (13.6, 22.6)]
    for i, (x, y) in enumerate(spots):
        if i in skip: continue
        b = RES[(i * 5 + 2) % len(RES)]
        L = Look(**{**{k: v for k, v in b.__dict__.items() if k[0] != '_'}, 'stone': ('#ffffff', '#efe9e4', '#e4e6ea')[i % 3], 'moss': .9})
        rz = -math.pi / 2 + (.35, -.3, .1, -.5, .4)[i % 5]
        place(ped, (x, y, KERB), (0, 0, rz))
        c = Char(L, (x, y, KERB + .62), rz, key=f'st{i}'); poses[i % len(poses)](c); out.append(c)
    return out
