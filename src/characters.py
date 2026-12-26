"""Blocky jointed characters. Forward is local -Y, left is +X. Adult height ~2.15."""
import math, random
from core import *

L1, L2, HIP = .42, .48, .92
HC = .33           # head centre above neck joint
FY = -.262         # face plane


def arc(cx, cz, w, h, y, n=9):
    return [(cx + w * s, y, cz + h * (1 - s * s)) for s in [i / (n - 1) * 2 - 1 for i in range(n)]]


class Look:
    def __init__(s, **k):
        s.skin, s.top, s.bottom, s.shoe, s.hairc = '#f2c9a0', '#8ec9e8', '#5d6fa8', '#f4f1ea', '#5a3a2a'
        s.sleeve = 'short'; s.hair = 'short'; s.legs = 'long'; s.extra = (); s.mouth = 'smile'; s.eyes = 'open'
        s.accent = '#ffffff'; s.scale = 1.; s.head = 1.; s.stone = None; s.hero = False; s.moss = .6; s.keep = ()
        s.__dict__.update(k)


STONE_DARK = {'#5e1f2b': '#4a464c', '#2b2430': '#5a565e', '#6b3f22': '#5a565e', '#e8747c': '#8d888c'}


class Char:
    cache = {}

    def __init__(s, look, loc=(0, 0, 0), rz=0., key=None, scale=1.):
        s.look = look
        k = key or id(look)
        if k not in Char.cache: Char.cache[k] = build(look); look._keep = look
        M = Char.cache[k]
        s.scale = look.scale * scale
        s.root = empty(loc, (0, 0, rz), scale=s.scale)
        j = s.j = {}
        def add(n, p, l):
            j[n] = place(M[n], l, parent=p, name=n)
        add('hips', s.root, (0, 0, HIP)); add('torso', j['hips'], (0, 0, .07))
        add('head', j['torso'], (0, 0, .70)); j['head'].scale = (look.head,) * 3
        for d, x in (('L', 1), ('R', -1)):
            add('armU' + d, j['torso'], (x * .435, 0, .585)); add('armL' + d, j['armU' + d], (0, 0, -.30))
            add('legU' + d, j['hips'], (x * .163, 0, -.02)); add('legL' + d, j['legU' + d], (0, 0, -.42))
        for n in M:
            if n not in j:     # loose face pieces, props
                par, l = M[n].get('par', 'head'), tuple(M[n].get('loc', (0, 0, 0)))
                add(n, j[par], l)
        s.rest = {n: o.location.copy() for n, o in j.items()}

    # --- posing
    def r(s, n, x=0, y=0, z=0): s.j[n].rotation_euler = (x, y, z)

    def legs(s, tl, kl, tr, kr, hop=0., spread=0., fl=0, plant=True):
        s.r('legUL', tl, -spread); s.r('legLL', kl); s.r('legUR', tr, spread); s.r('legLR', kr)
        if plant:
            hx = s.j['hips'].rotation_euler.x
            def low(t, k):
                a, b = t + hx, t + k + hx
                foot = max(.46 * math.cos(b) + .16 * abs(math.sin(b)), .0)
                return .02 + L1 * math.cos(a) + max(foot, .13)
            s.j['hips'].location.z = max(low(tl, kl), low(tr, kr)) + .02 + hop

    def arms(s, al, el, ar, er, out=.08, twl=0, twr=0):
        s.r('armUL', al, -out, twl); s.r('armLL', el); s.r('armUR', ar, out, twr); s.r('armLR', er)

    def jog(s, p, a=1., lean=.08):
        sn, c = math.sin(p), math.cos(p)
        s.r('hips', lean * .5, 0, .10 * sn * a); s.r('torso', lean * .5, .03 * c, -.24 * sn * a); s.r('head', -.04, 0, .12 * sn * a)
        s.legs(-.25 * a - .6 * sn * a, .3 + 1.05 * max(0, c) * a, -.25 * a + .6 * sn * a, .3 + 1.05 * max(0, -c) * a, hop=.07 * a * abs(c))
        s.arms(.75 * sn * a, -1.5, -.75 * sn * a, -1.5, .12)

    def walk(s, p, a=1.):
        sn, c = math.sin(p), math.cos(p)
        s.r('hips', 0, .02 * c, .10 * sn * a); s.r('torso', .02, -.02 * c, -.16 * sn * a); s.r('head', 0, 0, .06 * sn * a)
        s.legs(-.06 - .46 * sn * a, .08 + .62 * max(0, c) * a, -.06 + .46 * sn * a, .08 + .62 * max(0, -c) * a)
        s.arms(.5 * sn * a, -.25 - .12 * sn, -.5 * sn * a, -.25 + .12 * sn, .07)

    def march(s, p):
        sn = math.sin(p)
        l, r = max(0, sn), max(0, -sn)
        s.r('hips', 0, .02 * sn, 0); s.r('torso', 0, .03 * sn, .06 * sn); s.r('head', 0, -.05 * sn, 0)
        s.legs(-1.25 * l, 1.35 * l, -1.25 * r, 1.35 * r, hop=.02 * abs(sn))
        s.arms(-.8 * r + .3 * l, -1.2, -.8 * l + .3 * r, -1.2, .10)

    def dance(s, p, kind=0):
        sn, c, s2 = math.sin(p), math.cos(p), math.sin(2 * p)
        if kind == 0:       # arms overhead, hip sway
            s.r('hips', 0, .13 * sn, .25 * sn); s.r('torso', 0, -.2 * sn, -.2 * sn); s.r('head', 0, .16 * sn, 0)
            s.legs(-.32 - .28 * sn, .55 + .5 * sn, -.32 + .28 * sn, .55 - .5 * sn, spread=.08)
            s.arms(-2.6 + .35 * sn, -.45, -2.6 - .35 * sn, -.45, .25)
        elif kind == 1:     # twist
            s.r('hips', 0, 0, .45 * sn); s.r('torso', .06, 0, -.75 * sn); s.r('head', 0, 0, .3 * sn)
            s.legs(-.4, .75 + .12 * s2, -.4, .75 - .12 * s2, spread=.10)
            s.arms(-.5 + .5 * sn, -1.7, -.5 - .5 * sn, -1.7, .3)
        else:               # kick-step with side arms
            s.r('hips', 0, .06 * sn, 0); s.r('torso', 0, -.12 * sn, .15 * c); s.r('head', 0, .1 * sn, 0)
            s.legs(-.75 * max(0, sn), .25, -.75 * max(0, -sn), .25, hop=.09 * abs(c), spread=.05)
            s.arms(-.2, -.6 - .4 * sn, -.2, -.6 + .4 * sn, 1.15 + .25 * s2)

    def idle(s, t, a=1.):
        b = math.sin(t * 2.2) * a
        s.r('hips'); s.r('torso', .01 * b); s.r('head')
        s.legs(0, 0, 0, 0); s.arms(.03 + .02 * b, -.12, .03 - .02 * b, -.12, .06)

    def kneel(s, tie=0., lift=0.):
        """Left foot planted, right knee down, hands on the left shoe."""
        s.r('hips', .22, 0, .06); hx = .22
        tl = -1.62 - hx; kl = -(tl + hx) + .0
        s.r('legUL', tl, -.05); s.r('legLL', kl); s.r('legUR', -hx + .12, .05); s.r('legLR', 1.32)
        s.j['hips'].location.z = .02 + L1 * math.cos(tl + hx) + .505
        s.r('torso', .62 - .5 * lift, 0, -.12); s.r('head', .10 - .5 * lift, 0, -.05)
        w = .10 * tie
        s.r('armUL', -1.02 + w + .1 * lift, .22 - .3 * lift); s.r('armLL', -.30 - w); s.r('armUR', -1.12 - w + .1 * lift, -.46 + .3 * lift); s.r('armLR', -.30 + w)

    def look_at(s, x, y, a=1.):
        """Twist torso and head towards a world point, on top of the current pose."""
        l = s.root.location; d = math.atan2(x - l.x, -(y - l.y)) - s.root.rotation_euler.z
        d = max(-2.3, min(2.3, (d + math.pi) % (2 * math.pi) - math.pi)) * a
        s.j['torso'].rotation_euler.z += d * .38; s.j['head'].rotation_euler.z += d * .62 - s.j['torso'].rotation_euler.z * .0
    def snap(s): return {n: (o.rotation_euler.copy(), o.location.copy()) for n, o in s.j.items()}

    def mix(s, a, b, t):
        for n, o in s.j.items():
            o.rotation_euler = [lerp(x, y, t) for x, y in zip(a[n][0], b[n][0])]
            o.location = a[n][1].lerp(b[n][1], t)


# ---------------------------------------------------------------- modelling
def build(L):
    def M(hexc, **k):
        if L.stone and hexc not in L.keep: return stone(STONE_DARK.get(hexc, '#d8d3cf' if hexc in (L.hairc, L.bottom) else L.stone), L.moss)
        k.setdefault('petrify', L.hero and not L.stone)
        return plastic(hexc, **k)
    skin = M(L.skin, rough=.42); top = M(L.top, tex='weave', rough=.5); bot = M(L.bottom, tex='weave', rough=.55)
    acc = M(L.accent); white = M('#f8f5ee'); dark = M('#2b2430', rough=.25)
    hair = M(L.hairc, rough=.45); shoe = M(L.shoe); sole = M('#ffffff' if L.shoe != '#f4f1ea' else '#e2dccf')
    ex = L.extra
    out = {}
    done = lambda n, g, **p: out.__setitem__(n, _tag(g.mesh(n), p))

    # hips
    g = Geo().box((.63, .35, .2), (0, 0, .01), bot, .05)
    if 'skirt' in ex:
        g.box((.74, .46, .30), (0, 0, -.10), bot, .07, taper=(.86, .78)); g.box((.76, .48, .035), (0, 0, -.235), acc, .017)
    elif 'apron' not in ex:
        g.box((.65, .37, .06), (0, 0, .07), M('#4a3730'), .02); g.box((.10, .03, .075), (0, -.185, .07), M('#e8c55a', metal=.6), .012)
    done('hips', g)

    # torso
    g = Geo().box((.66, .37, .66), (0, 0, .34), top, .065)
    if 'hoodie' in ex:
        g.box((.42, .05, .19), (0, -.185, .17), top, .025)                         # pouch pocket
        for x in (-1, 1): g.tube([(x * .205, -.212, .10), (x * .17, -.214, .24)], .007, acc)
        g.box((.665, .375, .07), (0, 0, .035), acc, .03)                            # rib hem
        g.box((.50, .24, .16), (0, .12, .68), top, .075, rot=(-.25, 0, 0))          # hood
        g.tube(arc(0, .70, .20, -.05, -.17), .035, top)
        for x in (-1, 1):
            g.tube([(x * .08, -.185, .645), (x * .085, -.205, .56), (x * .08, -.20, .46)], .011, white); g.cyl(.015, .04, (x * .08, -.20, .445), white)
        g.box((.665, .374, .09), (0, 0, .43), acc, .03)                             # chest stripe
    elif 'suit' in ex:
        g.prism([(-.10, .66), (.10, .66), (0, .32)], .02, (0, -.185, 0), white)
        for x in (-1, 1): g.box((.07, .025, .36), (x * .085, -.192, .49), top, .012, rot=(0, x * .27, 0))
        g.box((.05, .025, .27), (0, -.20, .47), acc, .012); g.box((.06, .035, .05), (0, -.2, .615), acc, .015)
        for z in (.26, .16): g.ball((.016, .01, .016), (0, -.19, z), dark)
    elif 'overalls' in ex:
        g.box((.46, .03, .34), (0, -.188, .24), bot, .014); g.box((.67, .38, .15), (0, 0, .06), bot, .05)
        for x in (-1, 1):
            g.box((.08, .03, .30), (x * .18, -.188, .53), bot, .012); g.box((.08, .40, .03), (x * .18, 0, .668), bot, .012)
            g.ball((.028, .015, .028), (x * .18, -.205, .385), M('#e8c55a'))
        g.box((.20, .02, .13), (0, -.206, .25), bot, .01)
    elif 'apron' in ex:
        g.box((.50, .03, .60), (0, -.19, .26), acc, .014); g.box((.30, .02, .15), (0, -.208, .16), acc, .01)
        for x in (-1, 1): g.box((.05, .39, .03), (x * .16, 0, .668), acc, .012); g.box((.05, .03, .14), (x * .16, -.19, .6), acc, .012)
        g.box((.672, .38, .05), (0, 0, .2), acc, .012)
        g.box((.13, .015, .07), (.13, -.208, .45), M('#f2a9b8'), .007)
    elif 'stripes' in ex:
        for z in (.12, .28, .44): g.box((.664, .374, .07), (0, 0, z), acc, .03)
    elif 'vest' in ex:
        for x in (-1, 1): g.box((.20, .39, .56), (x * .24, 0, .32), acc, .04)
        g.box((.67, .10, .56), (0, .15, .32), acc, .04)
    elif 'pajama' in ex:
        for x in (-.25, -.125, .125, .25): g.box((.02, .376, .6), (x, 0, .33), acc, .01)
        for z in (.15, .3, .45): g.ball((.018, .012, .018), (0, -.19, z), white)
        g.box((.14, .02, .13), (.17, -.19, .44), top, .01)
    else:
        for z in (.18, .32, .46): g.ball((.016, .01, .016), (0, -.187, z), white)
    if not {'hoodie', 'suit'} & set(ex):
        for x in (-1, 1): g.box((.17, .05, .07), (x * .085, -.17, .645), acc if 'collar' in ex else top, .022, rot=(0, x * .45, 0))
    if 'scarf' in ex:
        g.tube([(.17 * math.sin(a), -.165 * math.cos(a) , .69) for a in [i * math.pi / 8 for i in range(16)]], .055, acc, closed=True)
        g.box((.11, .05, .36), (.12, -.215, .48), acc, .02, rot=(0, .1, 0))
    if 'medal' in ex:
        g.tube([(-.12, -.19, .64), (0, -.21, .36), (.12, -.19, .64)], .012, M('#e86a6a')); g.cyl(.06, .02, (0, -.21, .33), M('#f2cc55', metal=.5), (math.pi / 2, 0, 0))
    if 'backpack' in ex:
        red, dred, zipm = M('#e0252a', rough=.38), M('#a81820', rough=.45), M('#e9dcc0', rough=.3)
        g.box((.56, .27, .64), (0, .315, .33), red, .10); g.box((.44, .12, .28), (0, .475, .20), red, .05)
        g.box((.57, .10, .035), (0, .37, .47), dred, .015); g.tube(arc(0, .30, .19, .035, .537), .011, zipm)
        g.box((.03, .02, .06), (.19, .545, .28), zipm, .009)
        g.tube([(-.09, .30, .63), (-.07, .30, .71), (.07, .30, .71), (.09, .30, .63)], .022, dred)
        for x in (-1, 1):
            g.box((.10, .10, .22), (x * .30, .33, .16), dred, .04)
            g.tube([(x * .20, .2, .60), (x * .205, .10, .695), (x * .21, -.10, .69), (x * .215, -.205, .58), (x * .235, -.212, .36), (x * .28, -.19, .20), (x * .335, 0, .13), (x * .30, .2, .10)], .038, red, seg=10)
            g.box((.10, .03, .05), (x * .222, -.243, .42), zipm, .012)
        g.ball(.04, (-.24, .50, .27), M('#ffd34d')); g.ball(.03, (-.24, .50, .33), M('#ffd34d'))
    done('torso', g)

    # head
    g = Geo().cyl(.12, .12, (0, 0, .02), skin)
    g.box((.56, .52, .54), (0, 0, HC), skin, (.15, .13, .15), k=5)
    for x in (-1, 1): g.box((.06, .12, .14), (x * .285, .0, HC - .01), skin, .03)
    g.box((.055, .05, .05), (0, FY - .005, HC - .035), skin, .022)
    ch = M(L.__dict__.get('cheek', '#f0a08c'), rough=.6)
    for x in (-1, 1): g.ball((.042, .008, .026), (x * .19, FY + .004, HC - .08), ch)
    eye(L, g, M, dark, hair, out)
    HAIR[L.hair](g, hair, M, L)
    if 'glasses' in ex:
        for x in (-1, 1): g.tube([(x * .12 + .085 * math.cos(a), FY - .04, HC + .035 + .085 * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]], .012, dark, closed=True)
        g.tube([(-.035, FY - .04, HC + .045), (.035, FY - .04, HC + .045)], .012, dark)
        for x in (-1, 1): g.tube([(x * .205, FY - .04, HC + .05), (x * .30, FY + .06, HC + .05), (x * .30, .02, HC + .03)], .011, dark)
    if 'beard' in ex:
        g.box((.50, .16, .19), (0, -.21, HC - .20), hair, .07); g.box((.22, .06, .06), (0, FY - .03, HC - .085), hair, .025)
    if 'phones' in ex:
        g.tube([(.31 * math.cos(a), 0, HC + .33 * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]], .022, acc)
        for x in (-1, 1): g.cyl(.095, .07, (x * .325, 0, HC), acc, (0, math.pi / 2, 0), b=.025)
    done('head', g)

    # limbs
    for d, x in (('L', 1), ('R', -1)):
        g = Geo().box((.21, .25, .37), (0, 0, -.115), top if L.sleeve != 'none' else skin, .06)
        if L.sleeve == 'short': g.box((.222, .262, .05), (0, 0, -.265), acc, .022)
        done('armU' + d, g)
        long = L.sleeve == 'long'
        g = Geo().box((.19, .225, .32), (0, 0, -.11), top if long else skin, .06)
        if long: g.box((.205, .24, .06), (0, 0, -.235), acc, .025)
        g.box((.175, .20, .16), (0, -.005, -.315), skin, .055)
        g.box((.06, .075, .12), (-x * .065, -.105, -.29), skin, .028, rot=(.35, 0, 0))   # thumb
        for i in (-1, 0, 1): g.box((.007, .012, .055), (i * .043, -.1015, -.350), M('#c98f6d' if L.skin != '#8a5a3c' else '#5f3b26'), .003)
        if 'watch' in ex and d == 'L': g.box((.20, .235, .045), (0, 0, -.215), dark, .02); g.box((.02, .09, .08), (.10, 0, -.215), M('#9fe3e0'), .01)
        done('armL' + d, g)
        lm = bot if L.legs != 'bare' else skin
        g = Geo().box((.29, .325, .50), (0, 0, -.19), lm, .07); done('legU' + d, g)
        long = L.legs == 'long'
        g = Geo().box((.265, .295, .40), (0, 0, -.14), bot if long else skin, .065)
        if long: g.box((.285, .315, .07), (0, 0, -.30), bot, .03)
        else: g.box((.272, .302, .09), (0, 0, -.31), white, .03)
        make_shoe(g, M, L, shoe, sole, acc, white)
        done('legL' + d, g)
    for n, f in (('prop', L.__dict__.get('prop')),):
        if f: g = Geo(); par, loc = f(g, M); done('prop', g, par=par, loc=loc)
    return out


def _tag(me, p):
    for k, v in p.items(): me[k] = v
    return me


def make_shoe(g, M, L, shoe, sole, acc, white):
    hero = L.hero
    g.box((.292, .47, .055), (0, -.065, -.4525), sole, .025)
    if hero:
        for i in range(9): g.box((.297, .012, .022), (0, -.24 + i * .045, -.455), M('#e02a2f' if i % 2 else '#e2dccf'), .004)
    g.box((.265, .30, .15), (0, .0, -.365), shoe, .055)
    g.box((.27, .27, .105), (0, -.155, -.385), shoe, (.07, .09, .05))
    g.box((.274, .14, .06), (0, -.232, -.41), sole if hero else shoe, (.06, .055, .028))   # toe cap
    g.box((.15, .05, .13), (0, -.150, -.300), white if hero else shoe, .022, rot=(.55, 0, 0))  # tongue
    lace = M('#e02a2f' if hero else '#ffffff')
    for i in range(3 + hero):
        y, z = -.215 + i * .034, -.330 + i * .017
        g.tube([(-.075, y, z - .012), (-.03, y - .008, z + .006), (.03, y + .012, z + .006), (.075, y + .02, z - .008)], .0105, lace)
    if hero:
        for sx in (-1, 1):
            g.ball(.019, (0, -.182, -.272), lace)
            g.tube([(0, -.182, -.272), (sx * .045, -.205, -.235), (sx * .10, -.215, -.232), (sx * .118, -.21, -.258), (sx * .09, -.20, -.283), (sx * .04, -.19, -.282), (0, -.182, -.272)], .0098, lace)
            g.tube([(0, -.185, -.275), (sx * .035, -.225, -.300), (sx * .08, -.25, -.335), (sx * .105, -.255, -.365)], .0092, lace)
            g.box((.012, .20, .05), (sx * .134, -.02, -.375), M('#ffc94d'), .006, rot=(.35, 0, 0))
        g.box((.10, .02, .09), (0, .15, -.36), M('#e02a2f'), .009)


def eye(L, g, M, dark, hair, out):
    white, glint = M('#fbfaf6', rough=.2), M('#ffffff', rough=.1)
    iris = M(L.__dict__.get('iris', '#2b2430'), rough=.15)
    e = L.hero
    rx, rz = (.078, .098) if e else (.062, .084)
    if L.eyes == 'closed':
        for x in (-1, 1): g.tube(arc(x * .125, HC + .03, .065, -.03, FY - .006), .013, dark)
    elif not e:
        for x in (-1, 1):
            g.ball((rx, .022, rz), (x * .125, FY, HC + .035), white)
            g.ball((.036, .014, .052), (x * .118, FY - .018, HC + .035), iris); g.ball((.012, .008, .015), (x * .118 + .014, FY - .031, HC + .057), glint)
    else:
        for d, x in (('L', 1), ('R', -1)):
            q = Geo().ball((rx, .024, rz), (0, 0, 0), white, seg=28, rings=18); out['eye' + d] = _tag(q.mesh('eye'), dict(loc=(x * .13, FY, HC + .045)))
            q = Geo()
            if L.stone:   # carved pupils
                q.ball((.040, .014, .052), (0, 0, 0), plastic('#1a171c', rough=.18)); q.ball((.011, .006, .013), (.013, -.012, .02), plastic('#ffffff', rough=.1, emit=1))
            else:
                q.ball((.048, .012, .062), (0, 0, 0), M('#6b3f22', rough=.15)); q.ball((.029, .012, .038), (0, -.004, 0), dark); q.ball((.013, .008, .016), (.017, -.011, .024), glint)
            out['pup' + d] = _tag(q.mesh('pup'), dict(par='eye' + d, loc=(0, -.019, 0)))
            q = Geo().box((.125, .035, .034), (0, 0, 0), M('#3a1f14'), .015); out['brow' + d] = _tag(q.mesh('brow'), dict(loc=(x * .13, FY - .072, HC + .178)))
    if not e:
        for x in (-1, 1): g.box((.10, .025, .024), (x * .125, FY - .008, HC + .15), hair, .011, rot=(0, x * .10, 0))
    red, tongue = M('#5e1f2b', rough=.4), M('#e8747c', rough=.4)
    def mouth(kind, q):
        z = HC - .135
        if kind == 'smile': q.tube(arc(0, z - .015, .10, -.05, FY - .004, 11), .0125, dark)
        elif kind == 'grin':
            q.ball((.105, .016, .055), (0, FY + .002, z - .005), red); q.box((.165, .02, .034), (0, FY - .01, z + .028), white, .012); q.ball((.05, .01, .022), (0, FY - .010, z - .035), tongue)
        elif kind == 'sleep': q.ball((.04, .014, .03), (0, FY, z - .02), red)
        elif kind == 'confused': q.tube([(-.07, FY - .003, z - .015), (-.035, FY - .005, z + .004), (0, FY - .005, z - .012), (.035, FY - .005, z + .008), (.07, FY - .003, z - .004)], .0125, dark)
        elif kind == 'flat': q.tube([(-.055, FY - .005, z), (.055, FY - .005, z)], .0125, dark)
        elif kind == 'shock':
            q.ball((.075, .02, .088), (0, FY + .003, z - .035), red, seg=28); q.ball((.05, .012, .03), (0, FY - .011, z - .085), tongue); q.box((.085, .02, .026), (0, FY - .010, z + .025), white, .01)
    if e:
        for kd in ('smile', 'confused', 'flat', 'shock'):
            q = Geo(); mouth(kd, q); out['m_' + kd] = _tag(q.mesh(kd), {})
    else: mouth(L.mouth, g)


# hair styles -------------------------------------------------------------
def h_cap(g, h, z=0, back=.44):
    g.box((.60, .57, .21), (0, .012, HC + .225 + z), h, (.13, .13, .10), k=5)
    g.box((.60, .20, back), (0, .19, HC + .10 - (back - .4) / 2), h, .08)
    for x in (-1, 1): g.box((.07, .30, .22), (x * .285, .10, HC + .12), h, .03)

def h_short(g, h, M, L):
    h_cap(g, h)
    for i, x in enumerate((-.19, -.07, .06, .18)): g.box((.15, .10, .12), (x, -.24, HC + .22 - .012 * (i % 2)), h, .04, rot=(0, .22, 0))

def h_messy(g, h, M, L):
    h_cap(g, h)
    for x, z, r, w in ((-.22, .20, .5, .15), (-.10, .185, .3, .16), (.03, .20, .12, .16), (.15, .19, -.3, .15), (.235, .215, -.55, .12)):
        g.box((w, .12, .155), (x, -.245, HC + z + .05), h, .045, rot=(-.12, r, 0), taper=(1.15, 1))
    for x, y, rx, ry in ((-.16, -.05, .3, -.45), (.02, -.1, .45, .1), (.18, 0, .1, .5), (-.05, .12, -.4, -.2), (.13, .17, -.5, .35), (-.2, .16, -.3, -.5)):
        g.box((.17, .17, .20), (x, y, HC + .33), h, .05, rot=(rx, ry, .3), taper=(.45, .45))
    for x in (-1, 1): g.box((.07, .12, .20), (x * .29, -.13, HC + .09), h, .03, rot=(.15, 0, 0))

def h_bob(g, h, M, L):
    h_cap(g, h, back=.62)
    for x in (-1, 1): g.box((.10, .40, .50), (x * .30, .06, HC + .0), h, .045)
    g.box((.50, .09, .13), (0, -.25, HC + .215), h, .04)

def h_bun(g, h, M, L):
    h_cap(g, h); g.box((.27, .27, .24), (0, .10, HC + .42), h, .10, k=5); g.tube([(.12 * math.cos(a), .10 + .12 * math.sin(a), HC + .33) for a in [i * math.pi / 8 for i in range(16)]], .025, M(L.accent), closed=True)
    g.box((.30, .09, .12), (-.13, -.245, HC + .21), h, .04, rot=(0, .25, 0)); g.box((.30, .09, .12), (.13, -.245, HC + .21), h, .04, rot=(0, -.25, 0))

def h_pony(g, h, M, L):
    h_cap(g, h); g.box((.17, .20, .52), (0, .38, HC + .02), h, .07, rot=(.25, 0, 0)); g.box((.13, .11, .11), (0, .30, HC + .24), M(L.accent), .04)
    g.box((.42, .09, .12), (-.06, -.25, HC + .21), h, .04, rot=(0, .16, 0)); g.box((.14, .09, .20), (.23, -.24, HC + .17), h, .04, rot=(0, -.2, 0))

def h_pigtails(g, h, M, L):
    h_cap(g, h); g.box((.50, .09, .12), (0, -.25, HC + .215), h, .04)
    for x in (-1, 1): g.box((.17, .19, .38), (x * .39, .06, HC + .02), h, .07, rot=(0, -x * .3, 0)); g.box((.09, .12, .12), (x * .33, .06, HC + .21), M(L.accent), .035)

def h_cappy(g, h, M, L):
    a = M(L.accent); h_cap(g, h, z=-.05)
    g.box((.62, .60, .20), (0, .01, HC + .245), a, (.16, .16, .12), k=5); g.box((.44, .30, .035), (0, -.38, HC + .175), a, (.12, .12, .016), k=4, rot=(.10, 0, 0)); g.ball(.03, (0, .01, HC + .35), a)

def h_visor(g, h, M, L):
    h_short(g, h, M, L); a = M(L.accent); g.box((.62, .59, .075), (0, .01, HC + .17), a, (.14, .14, .03), k=5); g.box((.46, .28, .03), (0, -.39, HC + .15), a, (.12, .12, .014), k=4, rot=(.12, 0, 0))

def h_bald(g, h, M, L):
    for x in (-1, 1): g.box((.05, .28, .16), (x * .29, .08, HC + .04), h, .022)
    g.box((.52, .06, .16), (0, .255, HC + .02), h, .027)

def h_night(g, h, M, L):
    a, w = M(L.accent), M('#fbf6ee'); h_cap(g, h, z=-.07)
    g.box((.63, .60, .09), (0, .01, HC + .185), w, .042); g.box((.58, .55, .26), (0, .02, HC + .31), a, .11, taper=(.6, .6), k=5)
    g.box((.30, .30, .26), (.10, .06, HC + .47), a, .09, rot=(0, .7, 0), taper=(.6, .6)); g.box((.17, .17, .28), (.25, .08, HC + .42), a, .06, rot=(0, 2.6, 0), taper=(.6, .6)); g.ball(.07, (.32, .08, HC + .27), w)

def h_curly(g, h, M, L):
    h_cap(g, h); rnd = random.Random(4)
    for i in range(26):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(.1, 1.25)
        p = (.31 * math.sin(b) * math.cos(a), .03 + .29 * math.sin(b) * math.sin(a), HC + .11 + .30 * math.cos(b))
        if p[1] < -.2 and p[2] < HC + .2: continue
        g.ball(rnd.uniform(.09, .12), p, h, seg=12, rings=8)

HAIR = dict(short=h_short, messy=h_messy, bob=h_bob, bun=h_bun, pony=h_pony, pigtails=h_pigtails, cap=h_cappy, visor=h_visor, bald=h_bald, night=h_night, curly=h_curly)


# props -------------------------------------------------------------------
def phone(g, M):
    g.box((.11, .02, .20), (0, 0, 0), M('#2b2430'), .009); g.box((.095, .006, .17), (0, -.012, 0), M('#9fd8ff'), .003); return 'armLR', (0, -.13, -.33)
def basket(g, M):
    b = M('#f08c7a'); g.box((.36, .26, .20), (0, 0, 0), b, .04, taper=(1.15, 1.15)); g.tube([(-.18, 0, .09), (-.15, 0, .26), (.15, 0, .26), (.18, 0, .09)], .016, M('#fff4e0'))
    g.box((.10, .08, .22), (.07, 0, .12), M('#ffffff'), .02); g.ball(.06, (-.08, .02, .12), M('#e8584f')); return 'armLL', (0, -.02, -.62)
def briefcase(g, M):
    g.box((.12, .46, .32), (0, 0, 0), M('#9a6844'), .03); g.box((.125, .47, .03), (0, 0, .04), M('#7a4e30'), .01); g.tube([(0, -.08, .16), (0, -.07, .22), (0, .07, .22), (0, .08, .16)], .014, M('#7a4e30')); return 'armLL', (0, 0, -.58)
def fork(g, M):
    s = M('#e4e6ee', metal=.8, rough=.2); g.box((.022, .015, .20), (0, 0, 0), s, .006); g.box((.065, .015, .03), (0, 0, .11), s, .006)
    for i in range(4): g.box((.01, .012, .07), (-.027 + i * .018, 0, .155), s, .004)
    return 'armLR', (0, -.14, -.30)


SK = ['#f7d3ae', '#eebb8e', '#c98a5e', '#8a5a3c', '#ffdcc2']
RES = [  # the townsfolk
    Look(skin=SK[0], top='#f7a8b8', bottom='#fff0d8', hairc='#8a4b2f', hair='bob', extra=('skirt', 'collar'), legs='bare', accent='#ffffff', shoe='#e8788a', scale=.96),
    Look(skin=SK[2], top='#8fd3c8', bottom='#4f6d8f', hairc='#2f2522', hair='short', accent='#fff3c9', extra=('stripes',)),
    Look(skin=SK[4], top='#b9a5e6', bottom='#6b5b95', hairc='#e6b25a', hair='pony', accent='#ffd1e0', sleeve='none', legs='short', shoe='#ffffff', mouth='grin', scale=.97),
    Look(skin=SK[1], top='#6f86b5', bottom='#4c5c85', hairc='#6a6470', hair='short', extra=('suit', 'glasses'), sleeve='long', accent='#f29a7e', shoe='#4a3a3a', prop=briefcase),
    Look(skin=SK[3], top='#ffd27a', bottom='#7ba8d9', hairc='#2a1d1a', hair='curly', extra=('overalls',), shoe='#e8885a', mouth='grin'),
    Look(skin=SK[0], top='#a8d99a', bottom='#c79b72', hairc='#d9d4cf', hair='bald', extra=('vest', 'beard', 'glasses'), sleeve='long', accent='#d98e73', shoe='#6b4a3a', scale=.95),
    Look(skin=SK[2], top='#ff9f7f', bottom='#f3e2ff', hairc='#3b2420', hair='bun', extra=('skirt',), legs='bare', accent='#ffe08a', scale=.97),
    Look(skin=SK[4], top='#7fc4ef', bottom='#f2f2f2', hairc='#c9683a', hair='cap', legs='short', accent='#ef7f8f', shoe='#ef7f8f', extra=('medal',)),
    Look(skin=SK[1], top='#fff1cf', bottom='#e59ab5', hairc='#bdb6c4', hair='bun', extra=('skirt', 'glasses', 'scarf'), legs='bare', sleeve='long', accent='#9fb8e8', scale=.90),
    Look(skin=SK[3], top='#ef9fc0', bottom='#5a6fa0', hairc='#241a1c', hair='short', accent='#ffffff', extra=('phones', 'watch'), sleeve='none', legs='short'),
    Look(skin=SK[0], top='#ffcf6b', bottom='#7a9fd0', hairc='#a8552f', hair='pigtails', accent='#ff8fa8', extra=('overalls',), scale=.68, head=1.22, mouth='grin'),
    Look(skin=SK[2], top='#8fc7a0', bottom='#c9805e', hairc='#2f211d', hair='cap', accent='#fff0b0', extra=('stripes',), legs='short', scale=.70, head=1.2, mouth='grin'),
]

HERO = dict(skin='#f6cda6', top='#ffc94d', bottom='#4d7fc4', shoe='#fbfaf5', hairc='#5b3420', hair='messy', extra=('hoodie', 'backpack'), sleeve='long',
            accent='#ffffff', scale=.80, head=1.16, hero=True)


class Hero(Char):
    def __init__(s, **k):
        lk = Look(**{**HERO, **k}); super().__init__(lk, key='hero' + str(k)); s.face('flat')

    def face(s, mouth, gaze=(0, 0), wide=1., pupil=1., brow=0., tilt=0., blink=0.):
        for m in ('smile', 'confused', 'flat', 'shock'): s.j['m_' + m].hide_render = m != mouth
        for d, x in (('L', 1), ('R', -1)):
            s.j['eye' + d].scale = (1 + (wide - 1) * .5, 1, max(.06, wide * (1 - blink)))
            p = s.j['pup' + d]; p.scale = (pupil,) * 3; p.location = (gaze[0] * .034, -.019 + .004 * abs(gaze[0]), gaze[1] * .038)
            b = s.j['brow' + d]; b.location.z = s.rest['brow' + d].z + brow * .022; b.rotation_euler = (0, -x * tilt, 0)
