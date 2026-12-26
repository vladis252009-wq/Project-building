"""Shot list. Each function builds its set and returns (frames, update(t))."""
from interiors import *
from characters import *

FPS = 24; TAU = 2 * math.pi
GLOWDIR = (.10, .97, .13)
KEY = (-.80, -.10, .42)


def dusk(fill=1.0, dens=.0055, key=KEY, sun=4.6, glow_dir=GLOWDIR, start=9, low=1.6):
    sky('#5b6fc0', '#d58cc4', '#ffb48c', '#ff8a4a', glow_dir, sun, '#ffa869', key=key, ambient=1.05 * fill, angle=1.6)
    fog('#eaa3a8', dens, start, low)


def rate(c, kind, w):  # metres/second matching a gait of angular rate w
    return (1.62 if kind == 'walk' else 2.35) * c.scale * w / TAU


class Mover:
    """A resident with an endless routine."""
    def __init__(s, look, x, y, rz, kind, ph, w=None, go=0., z=KERB, scale=1.):
        s.c = Char(look, (x, y, z), rz, scale=scale); s.kind, s.ph, s.go, s.x, s.y, s.rz = kind, ph, go, x, y, rz
        s.w = w or {'walk': 6.2, 'jog': 11.5, 'march': 9.0}.get(kind, 7.0)

    def __call__(s, t):
        p = s.ph + s.w * t; c = s.c
        if s.kind == 'walk': c.walk(p)
        elif s.kind == 'jog': c.jog(p)
        elif s.kind == 'march': c.march(p)
        else: c.dance(p, int(s.kind[-1]))
        if s.go:
            v = rate(c, s.kind, s.w) * s.go * t
            c.root.location.x = s.x + math.sin(s.rz) * v; c.root.location.y = s.y - math.cos(s.rz) * v


def crowd(spec):
    return [Mover(RES[i % len(RES)], x, y, rz, k, ph=(i * 2.399) % TAU, go=go, z=0. if abs(x) < 4 else KERB) for i, (x, y, rz, k, go) in enumerate(spec)]


def s1():
    dusk(start=22, dens=.0042); build_town(); statue_square(skip=(20,)); cam = Cam(); r = random.Random(12)
    spec = []; kinds = ['jog', 'dance0', 'walk', 'dance2', 'jog', 'dance1', 'walk', 'march']
    for i in range(34):
        y = -33 + i * 2.05 + r.uniform(-.4, .4); x = [-2.6, 5.9, .9, -5.7, 2.7, -.9][i % 6] + r.uniform(-.35, .35); k = kinds[(i * 3) % 8]
        spec.append((x, y, r.uniform(-.45, .45), k, 1. if k == 'walk' else 0.))
    for i in range(10): spec.append((r.choice((-5.6, 5.6)), -30 + i * 6.3, 0 if i % 2 else math.pi, 'jog', 1.))
    ms = crowd(spec); b = place(bus(), (2.6, 58, 0))
    def up(t):
        for m in ms: m(t)
        u = ease(t, -1.2, 4.6)
        cam.look((lerp(-3.4, .6, u), lerp(-55, -38.5, u), lerp(13.5, 3.6, u)), (lerp(1., .0, u), lerp(-12, -14, u), lerp(0.2, 2.3, u)), 56, roll=.02 * math.sin(t))
    return 96, up


def interior(col, amt):
    sky(col, col, col, col, (0, -1, .3), 0., '#ffffff', glow_amt=0, ambient=amt, disc=False, clouds=0); fog(col, 0.)


def s2a():
    interior('#ffdcd0', .55); store(); cam = Cam()
    light('AREA', (1.5, -3.5, 4.4), 260, '#ffe0bd', 3, (-.3, 0, 1)); light('AREA', (-4, -2, 3), 90, '#ffb0a0', 2, (0, 0, 1)); light('POINT', (-1.6, .4, 3.0), 45, '#ffdca8', .15); light('POINT', (1.4, .4, 3.0), 45, '#ffdca8', .15)
    L = Look(skin=SK[1], top='#fff3da', bottom='#6b7fb0', hairc='#7a3f28', hair='visor', extra=('apron', 'collar'), accent='#5fb8a5', shoe='#ffffff', mouth='grin')
    c = Char(L, (.05, .3, 0), -.75); cu = Mover(RES[8], -2.75, .9, 1.0, 'jog', .4, z=0); cu.c.look
    k = Mover(RES[10], 1.75, 1.35, -.35, 'dance2', 1., z=0)
    def up(t):
        c.march(.6 + 10.5 * t); c.r('head', 0, -.05 * math.sin(.6 + 10.5 * t), .30); cu(t); k(t)
        u = t / 1.7; cam.look((1.15 - .35 * u, -5.6 + .5 * u, 1.75), (-.38, .2, 1.22), 46, fstop=2.8)
    return 40, up


def s2b():
    interior('#ffd2b8', .5); dining(); cam = Cam()
    light('AREA', (0, -4.2, 5.2), 330, '#ffdcb4', 3, (0, 0, .8)); light('POINT', (0, 0, 2.95), 110, '#ffcf90', .2)
    fam = [Look(skin=SK[0], top='#8fb8e0', bottom='#7a6a8f', hairc='#6b4028', hair='short', extra=('vest', 'glasses'), sleeve='long', accent='#f4d9a0', prop=fork),
           Look(skin=SK[0], top='#ff9fae', bottom='#fff0d8', hairc='#a8552f', hair='bob', extra=('skirt', 'collar'), legs='bare', scale=.96, prop=fork, mouth='grin'), RES[10], RES[8]]
    cs = [Char(l, scale=.92) for l in fam]
    def up(t):
        for i, c in enumerate(cs):
            a = i * math.pi / 2 + .55 + 1.15 * t; c.root.location = (1.42 * math.cos(a), 1.42 * math.sin(a), .03); c.root.rotation_euler.z = math.atan2(-math.sin(a), -math.cos(a))
            p = i * 1.9 + 11.5 * t; c.jog(p, .9)
            if i < 2: c.arms(.75 * math.sin(p), -1.5, -1.35 + .12 * math.sin(p), -1.25)
            c.j['head'].rotation_euler.z += .55
        u = t / 1.6; cam.look((-.7 + 1.3 * u, -6.2 + .3 * u, 4.1 - .25 * u), (0, .1, .95), 53)
    return 38, up


def s2c():
    interior('#8c9be8', .30); belt = bedroom(); cam = Cam()
    light('AREA', (2.6, 1.6, 4.0), 130, '#9db4ff', 1.6, (0, 0, 1)); light('AREA', (-2.6, -4.0, 3.2), 105, '#c9b8ff', 2.5, (0, 0, 1.2)); light('POINT', (-.95, 2.6, 1.3), 38, '#ffb060', .2); light('AREA', (1.8, -3, 1.2), 28, '#ffb890', 1.5, (0, 0, 1.4))
    L = Look(skin=SK[4], top='#a9d3f2', bottom='#a9d3f2', hairc='#8a5a3c', hair='night', extra=('pajama',), sleeve='long', accent='#7f9fe0', shoe='#ef9fc0', eyes='closed', mouth='sleep')
    c = Char(L, (0, .22, .235), 0)
    Geo().box((.92, .26, .62), (0, 0, 0), P('#fffaf2', rough=.85), .125, k=5).obj('pillow', (0, .38, HC + .02), parent=c.j['head'])
    Geo().box((.90, .10, 1.15), (0, 0, 0), P('#8fa5e0', rough=.85), .045).box((.92, .11, .12), (0, 0, -.40), P('#ffd9a0', rough=.85), .04).box((.92, .13, .12), (0, 0, .52), P('#fffaf2', rough=.85), .05).obj('cape', (0, .26, .08), (.16, 0, 0), parent=c.j['torso'])
    m = P('#cfeaff', rough=.03, coat=1.); bub = Geo().ball(.13, (0, 0, 0), m, seg=28, rings=18).obj('snore', (.05, FY - .03, HC - .06), parent=c.j['head'])
    def up(t):
        c.walk(6.6 * t + .5, .85); sw = math.sin(3.3 * t + .2)
        c.r('torso', .16, .05 * sw, -.08 * math.sin(6.6 * t + .5)); c.r('head', .20 + .05 * math.sin(6.6 * t), .24 + .06 * sw, 0); c.arms(-.10 + .10 * sw, -.10, -.10 - .10 * sw, -.10, .05)
        belt.location.y = -.8 + (1.55 * t) % .27; q = .55 + .5 * (.5 - .5 * math.cos(3.3 * t)); bub.scale = (q,) * 3; bub.location.y = FY - .03 - .11 * q
        u = t / 1.7; cam.look((1.75 - .25 * u, -5.0 + .55 * u, 1.75), (.0, .1, 1.34), 41, fstop=2.8)
    return 42, up


BUSY = 2.62      # bus centre; its door opens at y = 5.0


def s3a():
    dusk(1.15, dens=.007); build_town(); place(bus(), (2.55, BUSY, 0)); place(bus_stop(), (4.75, 2.9, KERB), (0, 0, math.pi / 2)); cam = Cam()
    light('AREA', (9.5, 9.5, 3.6), 210, '#ffc9a8', 2.5, (4.8, 5, 1)); light('POINT', (3.1, 5, 2.4), 28, '#ffd9a0', .2)
    h = Hero(); ms = crowd([(-5.6, 1.5, 1.4, 'jog', 0), (-5.4, -1.5, 1.7, 'dance0', 0), (-2.2, 9.6, -2.9, 'jog', 0.), (6.4, .6, 2.6, 'dance1', 0), (-5.7, 6.0, 1.3, 'dance2', 0)])
    path = [(0, 3.25, .74), (.42, 3.62, .56), (.80, 4.0, .40), (1.18, 4.62, KERB), (9, 4.75, KERB)]
    def up(t):
        for m in ms: m(t)
        for a, b in zip(path, path[1:]):
            if a[0] <= t <= b[0]: u = ease(t, a[0], b[0]) if b[0] < 9 else ease(t, 1.18, 1.4); x, z = lerp(a[1], b[1], u), lerp(a[2], b[2], u) + .05 * math.sin(math.pi * u) * (b[0] < 9)
        a = 1 - ease(t, 1.0, 1.35); h.root.location = (x, 5.0, z); h.walk(1.2 + 7.9 * t, a)
        turn = ease(t, .9, 1.5); h.root.rotation_euler.z = math.pi / 2 + .62 * turn
        look = .75 * ease(t, .25, .6) - 1.35 * ease(t, .95, 1.35) + .95 * ease(t, 1.55, 1.95)
        h.r('head', .02, .20 * ease(t, 1.5, 1.8), look); h.face('confused', (.6 * look, .1), 1.08, 1, .7, -.16, blink=max(0, 1 - abs(t - 1.38) / .09))
        if t > 1.2: h.arms(.03, -.15, lerp(.03, -.5, ease(t, 1.4, 1.8)), lerp(-.15, -1.0, ease(t, 1.4, 1.8)), .08)
        u = t / 2; cam.look((8.9 - .7 * u, 9.6 - .7 * u, 1.75 - .15 * u), (4.45, 5.0, 1.18), 40 - 2 * u, focus=5.6, fstop=2.0)
    return 48, up


def square(fill=1., **k):
    dusk(fill, **k); build_town(); statue_square(); place(bus(), (2.55, -26, 0))


HX, HY = 7.75, 19.6      # where he stops


def s3b():
    square(1.1, dens=.009, start=7); cam = Cam(); h = Hero(); h.root.rotation_euler.z = math.pi
    ms = crowd([(5.8, 4.6, 2.9, 'jog', 0), (2.2, 6.6, 2.7, 'dance0', 0), (-1.5, 3, 3., 'jog', 0), (5.3, 1.5, 3., 'march', 0)])
    light('AREA', (4.4, 17.5, 3.4), 170, '#ffc6a4', 2.4, (8.2, 12.5, 1.))
    w = 6.4; v = rate(h, 'walk', w)
    def up(t):
        for m in ms: m(t)
        y = 9.9 + v * t; h.root.location = (HX, y, KERB); h.walk(w * t); g = ease(t, .25, .9)
        nod = -.34 * g + .16 * ease(t, 2.4, 2.9); h.j['head'].rotation_euler = (-.12 * g, 0, nod); h.j['torso'].rotation_euler.z -= .15 * g
        h.face('confused', (-.85 * g, .35 * g), 1.1, 1, .6, -.12, blink=max(0, 1 - abs(t - 2.3) / .09))
        cam.look((5.95 + .15 * t, y + 4.15 - .12 * t, 1.42), (8.42, y - .7, 1.28), 45, focus=4.4, fstop=2.2)
    return 96, up


def s4a():
    square(1.1, dens=.009, start=7); cam = Cam(); h = Hero(); h.root.location = (HX, HY, KERB); h.root.rotation_euler.z = math.pi
    light('AREA', (5.2, 23.4, 3.2), 150, '#ffc6a4', 2.2, (HX, HY, .6)); ms = crowd([(5.9, 12.2, 2.8, 'jog', 0), (4.9, 8, 3., 'dance0', 0), (2.6, 10.4, 2.6, 'jog', 0)])
    h.kneel(0); K = h.snap()
    def up(t):
        for m in ms: m(t)
        h.idle(t); h.r('head', .5 * ease(t, 0, .25), 0, -.1); I = h.snap(); h.kneel(math.sin(t * 13) * ease(t, .8, .95)); K = h.snap(); h.mix(I, K, ease(t, .18, .85))
        h.face('flat', (.1, -.7), .92, 1, .1)
        cam.look((6.15 + .1 * t, HY + 3.35 - .2 * t, 1.05 - .16 * t), (HX + .12, HY + .05, lerp(.92, .62, ease(t, .2, 1.))), 41, fstop=2.2)
    return 48, up


def s4b():
    square(1.0, dens=.010, start=6); cam = Cam(); h = Hero(); h.root.location = (HX, HY, KERB); h.root.rotation_euler.z = math.pi; h.kneel(0); h.face('flat')
    light('AREA', (9.5, 17.0, 5.0), 420, '#ffc0a0', 2.5, (1, 20, 1.2)); r = random.Random(3)
    spec = [(4.9, 21.3, -.5), (4.6, 18.0, 2.4), (2.5, 19.9, .2), (2.2, 22.2, 3.0), (1.9, 17.3, -2.6), (.1, 18.7, -.4), (-.2, 21.3, .5), (-.4, 24.0, 2.7), (-2.4, 17.0, 3.), (-2.6, 19.9, -2.7), (-2.3, 22.8, .3), (-5.2, 18.4, 0.), (-5.4, 21.4, 3.), (-5.3, 24.6, .2), (-5.3, 15.6, .2), (.0, 15.2, .2)]
    ms = crowd([(x, y, rz, 'jog', 0) for x, y, rz in spec])
    def up(t):
        for i, m in enumerate(ms):
            m(t); m.c.look_at(HX, HY, ease(t, .42 + (i * .37 % .16), .72 + (i * .37 % .16)))
        cam.look((11.0 - .35 * t, 18.75 + .1 * t, 1.78 - .05 * t), (2.0, 20.55, 1.14), 48, focus=7.2 + .3 * t, fstop=2.0)
    return 48, up


def s4c():
    square(1.1, dens=.009, start=7); cam = Cam(); h = Hero(); h.root.location = (HX, HY, KERB); h.root.rotation_euler.z = math.pi; h.kneel(0)
    bpy.context.view_layer.update(); f = h.j['legLL'].matrix_world @ Vector((0, -.13, -.40))
    light('AREA', f + Vector((-1.2, 1.5, 1.3)), 24, '#ffd2b4', .8, f); lv = G['level'].outputs[0]
    chips = [(Geo().box((.022, .018, .014), (0, 0, 0), stone('#ffffff', 0.), .004, k=1).obj('chip'), random.Random(i)) for i in range(26)]
    data = [(r.uniform(.35, 1.75), f + Vector((r.uniform(-.11, .11), r.uniform(-.05, .19), r.uniform(.0, .12))), Vector((r.uniform(-.5, .5), r.uniform(0, .5), r.uniform(.2, .9)))) for _, r in chips]
    def up(t):
        lift = ease(t, .9, 1.25); h.kneel(math.sin(t * 13) * (1 - ease(t, .35, .5)), lift)
        if lift: a = h.j['armLL'].rotation_euler; a.x -= .5 * lift; a = h.j['armLR'].rotation_euler; a.x -= .5 * lift
        lv.default_value = KERB + lerp(-.09, .30, min(1, max(0, (t - .3) / 1.65)) ** .9)
        for (o, r), (t0, p, v) in zip(chips, data):
            q = t - t0; o.hide_render = q < 0
            if q >= 0: z = p.z + v.z * q - 4.9 * q * q; o.location = (p.x + v.x * min(q, .4), p.y + v.y * min(q, .4), max(z, KERB + .008)); o.rotation_euler = (min(q, .4) * 9, min(q, .4) * 7, 0)
        cam.look(f + Vector((-.62 + .10 * t, .98 - .09 * t, .36 - .03 * t)), f + Vector((0, .02, .045)), 31, fstop=4.0)
    return 48, up


def stuck(h, t, a=1.):
    """Upper body fights; legs are locked in stone."""
    p = 13 * t; sn = math.sin(p)
    h.legs(-.52, .40, .42, .22, spread=.05); h.r('hips', 0, 0, 0)
    h.r('torso', .20 + .10 * math.sin(p * .5), .05 * sn, -.26 * sn * a)


def s5a():
    square(1.1, dens=.010, start=6); cam = Cam(); h = Hero(); h.root.location = (HX, HY, KERB); h.root.rotation_euler.z = math.pi; lv = G['level'].outputs[0]
    light('AREA', (5.6, 23.6, 3.2), 170, '#ffc6a4', 2.2, (HX, HY, 1)); ms = crowd([(6.2, 14.9, 0, 'jog', 0), (4.9, 16.6, 2., 'jog', 0), (7.6, 12.2, 0, 'jog', 0), (4.6, 12.4, 0, 'jog', 0), (6.1, 9.6, 0, 'jog', 0), (2.9, 14.0, 1., 'jog', 0), (7.9, 8.6, 0, 'jog', 0)])
    def up(t):
        for m in ms: m(t); m.c.look_at(HX, HY)
        h.kneel(0); K = h.snap(); stuck(h, t); sn = math.sin(13 * t); reach = ease(t, 1.45, 1.95)
        h.arms(lerp(.85 * sn, -1.65 + .06 * sn, reach), lerp(-1.4, -.25, reach), lerp(-.85 * sn, .35, reach), lerp(-1.4, -1.0, reach), .14)
        down = ease(t, .75, .95) * (1 - ease(t, 1.35, 1.55)); h.r('head', .55 * down - .12, 0, .1 * sn * (1 - down)); h.mix(K, h.snap(), ease(t, .0, .34))
        h.face('shock', (.1 * sn, -.75 * down), 1.16, .85, 1., -.28); lv.default_value = KERB + lerp(.26, .86, ease(t, .25, 2.35))
        cam.look((6.55 + .12 * t, HY + 4.1 - .35 * t, 1.12 + .08 * t), (HX - .05, HY, 1.04), 42, fstop=2.4)
    return 60, up


def s5b():
    square(1.1, dens=.010, start=5); cam = Cam(); h = Hero(); h.root.location = (HX, HY, KERB); h.root.rotation_euler.z = math.pi; G['level'].outputs[0].default_value = KERB + .86
    light('AREA', (6.4, 22.4, 2.7), 70, '#ffc6a4', 1.4, (HX, HY, 1.5)); ms = crowd([(6.6, 14.9, 0, 'jog', 0), (8.0, 12.8, 0, 'jog', 0), (5.2, 13.6, 0, 'jog', 0)])
    def up(t):
        for m in ms: m(t); m.c.look_at(HX, HY)
        tr = .012 * math.sin(61 * t) + .008 * math.sin(43 * t); stuck(h, 0); h.r('torso', .10, tr, 0); h.r('head', -.10, tr, .02 + tr); h.arms(-.7, -1.7, -.7, -1.7, .2)
        h.face('shock', (.12 * math.sin(37 * t) * .4, .05), 1.16 + .12 * ease(t, .3, 1.2), .85 - .22 * ease(t, .3, 1.4), 1.15, -.32)
        bpy.context.view_layer.update(); f = h.j['head'].matrix_world @ Vector((0, FY, HC)); u = ease(t, -.3, 2.2)
        cam.look((lerp(f.x - .7, f.x - .06, u), f.y + lerp(2.5, .98, u), f.z + lerp(-.12, .02, u)), (HX, f.y, f.z + .0), 40, focus=lerp(2.6, .98, u), fstop=2.8)
    return 50, up


def s6():
    sky('#8fb4e8', '#cfdcf4', '#ffe6cf', '#fff0c8', (.35, .9, .30), 3.6, '#ffe3bd', key=(-.72, -.30, .52), ambient=1.1, angle=3., clouds=.7, glow_amt=.6); fog('#e6e4ea', .013, 5, 2.2)
    build_town(); statue_square(); cam = Cam(); X, Y = 9.6, 20.5
    place(pedestal(moss=.15), (X, Y, KERB), (0, 0, -math.pi / 2))
    h = Hero(stone='#ffffff', keep=('#e0252a', '#a81820', '#e9dcc0', '#ffd34d'), moss=.12); h.root.location = (X, Y, KERB + .62); h.root.rotation_euler.z = -math.pi / 2 + 1.35
    light('AREA', (5.5, 17.5, 4.), 120, '#fff0dc', 2.5, (X, Y, 1.7)); ms = crowd([(15.5, 24.4, -2., 'jog', 0), (13.4, 18.7, -1.6, 'jog', 0), (19.5, 22.6, -1.4, 'dance0', 0), (24.4, 20.6, -1.6, 'march', 0)])
    stuck(h, 0); h.r('torso', .16, 0, -.10); h.arms(.55, -1.1, -1.25, -.45, .12); h.r('head', -.04, .03, -1.0)
    def up(t):
        for m in ms: m(t)
        g = ease(t, 2.05, 2.75); h.face('shock', (lerp(.95, -.30, g), lerp(.25, -.32, g)), 1.14, .92, 1., -.3)
        u = ease(t, -.6, 4.6); bpy.context.view_layer.update(); f = h.j['head'].matrix_world @ Vector((0, FY, HC))
        cam.look((lerp(4.55, 7.78, u), lerp(19.2, 19.95, u), lerp(1.55, 1.95, u)), (lerp(X - .05, f.x, u), lerp(Y + .05, f.y, u), lerp(1.50, f.z - .02, u)), 40, focus=None, fstop=3.2)
    return 96, up


# (name, first frame in the 720-frame film)
SHOTS = [('s1', s1, 0), ('s2a', s2a, 96), ('s2b', s2b, 136), ('s2c', s2c, 174), ('s3a', s3a, 216), ('s3b', s3b, 264), ('s4a', s4a, 360), ('s4b', s4b, 408),
         ('s4c', s4c, 456), ('s5a', s5a, 504), ('s5b', s5b, 564), ('s6', s6, 624)]
