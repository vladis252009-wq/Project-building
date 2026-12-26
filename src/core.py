"""Modelling toolkit: numpy geometry with exact normals, plus node materials."""
import bpy, math
import numpy as np
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------- geometry
def rotm(r):
    return np.array(Euler(r, 'XYZ').to_matrix())


class Geo:
    """Accumulates bevelled parts (each with its own material) into one mesh."""

    def __init__(self):
        self.v, self.n, self.f, self.m, self.mats, self.c = [], [], [], [], [], 0

    def add(self, v, n, faces, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
        v, n = np.asarray(v, float), np.asarray(n, float)
        if any(rot):
            R = rotm(rot)
            v, n = v @ R.T, n @ R.T
        v = v + np.asarray(loc, float)
        # make every face wind outwards, following its vertex normals
        out = []
        for f in faces:
            a, b, c = v[f[0]], v[f[1]], v[f[2]]
            fn = np.cross(b - a, c - a)
            if len(f) == 4:
                fn = fn + np.cross(c - a, v[f[3]] - a)
            if fn @ sum(n[i] for i in f) < 0:
                f = f[::-1]
            out.append([i + self.c for i in f])
        if mat not in self.mats:
            self.mats.append(mat)
        self.v.append(v); self.n.append(n); self.f += out
        self.m += [self.mats.index(mat)] * len(out)
        self.c += len(v)
        return self

    def box(self, size, loc, mat, r=.03, rot=(0, 0, 0), k=3, taper=None):
        """Rounded box. r may be a scalar or per-axis radii. taper=(x,y) scales the top."""
        h = np.asarray(size, float) / 2
        r = np.minimum(np.broadcast_to(np.asarray(r, float), 3), h * .999)
        r = np.maximum(r, 1e-4)
        o = np.concatenate([-np.tan(np.linspace(1, 0, k + 1) * math.pi / 4),
                            np.tan(np.linspace(0, 1, k + 1) * math.pi / 4)])
        s = np.array([-1.] * (k + 1) + [1.] * (k + 1))
        N = len(o)
        V, NN, F = [], [], []
        for ax in range(3):
            for sg in (-1, 1):
                base = len(V)
                b, c = (ax + 1) % 3, (ax + 2) % 3
                for i in range(N):
                    for j in range(N):
                        d, q = np.zeros(3), np.zeros(3)
                        d[ax], d[b], d[c] = sg, o[i], o[j]
                        q[ax], q[b], q[c] = sg, s[i], s[j]
                        d /= np.linalg.norm(d)
                        V.append(q * (h - r) + r * d)
                        w = d / r
                        NN.append(w / np.linalg.norm(w))
                F += [[base + i * N + j, base + (i + 1) * N + j, base + (i + 1) * N + j + 1, base + i * N + j + 1]
                      for i in range(N - 1) for j in range(N - 1)]
        V = np.array(V)
        if taper:
            u = (V[:, 2] / h[2] + 1) / 2
            V[:, 0] *= 1 + (taper[0] - 1) * u
            V[:, 1] *= 1 + (taper[1] - 1) * u
        return self.add(V, NN, F, mat, loc, rot)

    def ball(self, rad, loc, mat, rot=(0, 0, 0), seg=20, rings=12):
        rad = np.broadcast_to(np.asarray(rad, float), 3)
        th = np.linspace(0, math.pi, rings + 1)
        ph = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        d = np.array([[math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)] for t in th for p in ph])
        n = d / rad
        n /= np.linalg.norm(n, axis=1)[:, None]
        F = [[i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg]
             for i in range(rings) for j in range(seg)]
        return self.add(d * rad, n, F, mat, loc, rot)

    def lathe(self, prof, loc, mat, rot=(0, 0, 0), seg=24, sx=1, sy=1):
        """Revolve [(radius, z), ...] around z; hard corners stay hard."""
        P = np.array(prof, float)
        d = np.diff(P, axis=0)
        sn = np.stack([d[:, 1], -d[:, 0]], 1)
        sn /= np.maximum(np.linalg.norm(sn, axis=1), 1e-9)[:, None]
        V, NN, F = [], [], []
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        for i in range(len(d)):
            ends = []
            for e, nb in ((i, i - 1), (i + 1, i + 1)):
                nn = sn[i]
                if 0 <= nb < len(d) and sn[nb] @ sn[i] > .6:
                    nn = sn[nb] + sn[i]; nn = nn / np.linalg.norm(nn)
                ends.append((P[e], nn))
            b = len(V)
            for (p, nn) in ends:
                for t in a:
                    V.append([p[0] * math.cos(t) * sx, p[0] * math.sin(t) * sy, p[1]])
                    NN.append([nn[0] * math.cos(t) / sx, nn[0] * math.sin(t) / sy, nn[1]])
            F += [[b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j] for j in range(seg)]
        return self.add(V, NN, F, mat, loc, rot)

    def cyl(self, r, h, loc, mat, rot=(0, 0, 0), b=.01, seg=24, r2=None):
        r2 = r if r2 is None else r2
        b = min(b, h / 2.01, r * .9, r2 * .9)
        p = [(0, -h / 2)]
        p += [(r - b + b * math.sin(t), -h / 2 + b - b * math.cos(t)) for t in np.linspace(0, math.pi / 2, 4)]
        p += [(r2 - b + b * math.cos(t), h / 2 - b + b * math.sin(t)) for t in np.linspace(0, math.pi / 2, 4)]
        return self.lathe(p + [(0, h / 2)], loc, mat, rot, seg)

    def tube(self, pts, r, mat, seg=8, closed=False, loc=(0, 0, 0), rot=(0, 0, 0)):
        P = np.array(pts, float)
        n = len(P)
        V, NN = [], []
        up = np.array([.13, .31, .94])
        for i in range(n):
            t = (P[(i + 1) % n] - P[i - 1]) if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
            t = t / np.linalg.norm(t)
            u = np.cross(t, up); u /= np.linalg.norm(u)
            w = np.cross(t, u)
            for j in range(seg):
                a = 2 * math.pi * j / seg
                q = u * math.cos(a) + w * math.sin(a)
                V.append(P[i] + r * q); NN.append(q)
        F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j]
             for i in range(n if closed else n - 1) for j in range(seg)]
        self.add(V, NN, F, mat, loc, rot)
        if not closed:
            R = rotm(rot)
            for e in (P[0], P[-1]):
                self.ball(r, R @ e + np.asarray(loc, float), mat, seg=8, rings=6)
        return self

    def prism(self, poly, depth, loc, mat, rot=(0, 0, 0)):
        """Convex polygon in local XZ extruded along Y by depth (centred)."""
        q = np.array(poly, float); n = len(q); c = q.mean(0)
        for y, s in ((-depth / 2, -1), (depth / 2, 1)):
            V = [[p[0], y, p[1]] for p in q] + [[c[0], y, c[1]]]
            self.add(V, [[0, s, 0]] * (n + 1), [[i, (i + 1) % n, n] for i in range(n)], mat, loc, rot)
        for i in range(n):
            a, b = q[i], q[(i + 1) % n]
            nn = np.array([b[1] - a[1], 0, -(b[0] - a[0])])
            if nn @ np.array([(a + b)[0] / 2 - c[0], 0, (a + b)[1] / 2 - c[1]]) < 0: nn = -nn
            nn /= np.linalg.norm(nn)
            self.add([[a[0], -depth / 2, a[1]], [b[0], -depth / 2, b[1]], [b[0], depth / 2, b[1]], [a[0], depth / 2, a[1]]],
                     [nn] * 4, [[0, 1, 2, 3]], mat, loc, rot)
        return self

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        V, N = np.concatenate(self.v), np.concatenate(self.n)
        ok = [i for i, f in enumerate(self.f)]
        me.from_pydata(V.tolist(), [], [self.f[i] for i in ok])
        for m in self.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', self.m)
        me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        me.normals_split_custom_set_from_vertices(N.tolist())
        me.update()
        return me

    def obj(self, name='o', loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1):
        return place(self.mesh(name), loc, rot, parent, scale, name)


def place(me, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1, name=None):
    o = bpy.data.objects.new(name or (me.name if me else 'e'), me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if np.isscalar(scale) else scale
    if parent: o.parent = parent
    return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1):
    return place(None, loc, rot, parent, scale)


# ---------------------------------------------------------------- materials
def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


class NT:
    """Terse node-tree helper."""

    def __init__(self, tree): self.t = tree

    def n(self, kind, props=None, **ins):
        x = self.t.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(x, k, v)
        for k, v in ins.items():
            self.set(x.inputs[int(k[1:]) if k[0] == 'i' and k[1:].isdigit() else k.replace('_', ' ')], v)
        return x

    def set(self, s, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, s)
        else: s.default_value = v

    def m(self, op, a, b=0., c=None):
        x = self.t.nodes.new('ShaderNodeMath'); x.operation = op
        self.set(x.inputs[0], a); self.set(x.inputs[1], b)
        if c is not None: self.set(x.inputs[2], c)
        return x.outputs[0]

    def smooth(self, v, a, b):
        x = self.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'})
        for i, q in enumerate((v, a, b, 0., 1.)): self.set(x.inputs[i], q)
        return x.outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        x = self.n('MixRGB', {'blend_type': mode}, i0=f, i1=a, i2=b)
        return x.outputs[0]

    def xyz(self, v):
        return self.n('SeparateXYZ', i0=v).outputs


G = {}          # shared, per-shot adjustable value nodes


def _group(name, ins, outs):
    g = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    for n, t in ins: g.interface.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t)
    for n, t in outs: g.interface.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    k = NT(g)
    return g, k, k.t.nodes.new('NodeGroupInput').outputs, k.t.nodes.new('NodeGroupOutput').inputs


def init_groups():
    # distance + ground fog, camera rays only
    g, k, i, o = _group('Fog', [('S', 'Shader')], [('S', 'Shader')])
    dist = k.n('CameraData').outputs['View Distance']
    z = k.xyz(k.n('NewGeometry').outputs['Position'])[2]
    dens = k.n('Value'); start = k.n('Value'); low = k.n('Value'); col = k.n('RGB')
    hz = k.m('ADD', 1., k.m('MULTIPLY', low.outputs[0], k.m('EXPONENT', k.m('MULTIPLY', z, -.45))))
    d = k.m('MULTIPLY', k.m('MAXIMUM', k.m('SUBTRACT', dist, start.outputs[0]), 0.), k.m('MULTIPLY', dens.outputs[0], hz))
    fac = k.m('SUBTRACT', 1., k.m('EXPONENT', k.m('MULTIPLY', d, -1.)))
    fac = k.m('MULTIPLY', fac, k.n('LightPath').outputs['Is Camera Ray'])
    e = k.n('Emission', i0=col.outputs[0], i1=1.)
    k.set(o[0], k.n('MixShader', i0=fac, i1=i[0], i2=e.outputs[0]).outputs[0])
    G.update(fog=g, fog_d=dens, fog_s=start, fog_low=low, fog_c=col)

    # weathered stone surface
    g, k, i, o = _group('Stone', [('Tint', 'Color'), ('Moss', 'Float')], [('S', 'Shader')])
    p = k.n('NewGeometry').outputs['Position']
    big = k.n('TexNoise', Vector=p, Scale=3.2, Detail=5., Roughness=.62).outputs[0]
    fine = k.n('TexNoise', Vector=p, Scale=42., Detail=4., Roughness=.7).outputs[0]
    wob = k.n('VectorMath', {'operation': 'ADD'}, i0=p,
              i1=k.n('VectorMath', {'operation': 'SCALE'}, i0=k.n('TexNoise', Vector=p, Scale=6.).outputs[1], Scale=.22).outputs[0]).outputs[0]
    vor = k.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=wob, Scale=2.6).outputs[0]
    crack = k.m('SUBTRACT', 1., k.smooth(vor, .0, .022))
    crack = k.m('MULTIPLY', crack, k.smooth(big, .44, .56))
    c = k.mix(k.smooth(big, .3, .72), lin('#6d6b70'), lin('#b1aca6'))
    c = k.mix(k.m('MULTIPLY', k.smooth(fine, .5, .75), .45), c, lin('#d9d4cb'))
    c = k.mix(k.m('MULTIPLY', k.smooth(fine, .5, .28), .5), c, lin('#4b4a50'))
    c = k.mix(k.m('MULTIPLY', crack, .85), c, lin('#2a282c'))
    nz = k.xyz(k.n('NewGeometry').outputs['Normal'])[2]
    moss = k.m('MULTIPLY', k.smooth(k.m('ADD', k.m('MULTIPLY', nz, .28), big), .56, .8), i['Moss'])
    c = k.mix(moss, c, lin('#7d9168'))
    c = k.mix(1., c, i['Tint'], 'MULTIPLY')
    h = k.m('ADD', k.m('MULTIPLY', fine, .35), k.m('SUBTRACT', k.m('MULTIPLY', big, .8), crack))
    b = k.n('Bump', Strength=.55, Distance=.02, Height=h)
    k.set(o[0], k.n('BsdfPrincipled', Base_Color=c, Roughness=.88, Normal=b.outputs[0]).outputs[0])
    G['stone'] = g

    # world-height mask for the petrification front
    g, k, i, o = _group('StoneMask', [], [('Fac', 'Float'), ('Edge', 'Float')])
    lvl = k.n('Value')
    p = k.n('NewGeometry').outputs['Position']
    n1 = k.n('TexNoise', Vector=p, Scale=9., Detail=4.).outputs[0]
    n2 = k.n('TexVoronoi', Vector=p, Scale=26.).outputs[0]
    zz = k.m('ADD', k.xyz(p)[2], k.m('ADD', k.m('MULTIPLY', k.m('SUBTRACT', n1, .5), .22), k.m('MULTIPLY', n2, .035)))
    q = k.m('SUBTRACT', lvl.outputs[0], zz)
    k.set(o[0], k.smooth(q, 0., .008))
    k.set(o[1], k.m('MULTIPLY', k.smooth(q, -.035, 0.), k.m('SUBTRACT', 1., k.smooth(q, .0, .02))))
    lvl.outputs[0].default_value = -5
    G.update(mask=g, level=lvl)


CACHE = {}


def grp(k, name, **ins):
    x = k.t.nodes.new('ShaderNodeGroup'); x.node_tree = G[name]
    for a, v in ins.items(): k.set(x.inputs[a], v)
    return x.outputs


def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes.clear()
    m.cycles.emission_sampling = 'NONE'
    return m, NT(m.node_tree)


def finish(k, shader):
    k.set(k.n('OutputMaterial').inputs[0], grp(k, 'fog', S=shader)[0])


def plastic(hexc, rough=.36, tex=None, petrify=False, coat=.25, emit=0, metal=0, var=.0):
    """Toy plastic. tex: studs | siding | brick | weave | plank | asphalt | tiles"""
    key = (hexc, rough, tex, petrify, coat, emit, metal)
    if key in CACHE: return CACHE[key]
    m, k = new_mat(f'pl_{hexc}_{tex}')
    col = lin(hexc)
    geo = k.n('NewGeometry')
    p = geo.outputs['Position']
    ins = dict(Roughness=rough, Coat_Weight=coat, Coat_Roughness=.18, Metallic=metal, Specular_IOR_Level=.45)
    height, strength, dist = None, .5, .02
    x, y, z = k.xyz(p)
    if tex == 'studs':
        def cell(a): return k.m('SUBTRACT', k.m('FRACT', k.m('MULTIPLY', a, 3.2)), .5)
        cx, cy = cell(x), cell(y)
        d = k.m('SQRT', k.m('ADD', k.m('MULTIPLY', cx, cx), k.m('MULTIPLY', cy, cy)))
        height = k.m('SUBTRACT', 1., k.smooth(d, .26, .33)); strength, dist = .8, .035
        nz = k.n('TexNoise', Vector=p, Scale=.35, Detail=3.).outputs[0]
        col = k.mix(k.m('MULTIPLY', k.smooth(nz, .35, .7), .35), col, k.mix(1., col, lin('#cfe3a8'), 'MULTIPLY'))
        col = k.mix(k.m('MULTIPLY', height, .16), col, (1, 1, 1, 1))
    elif tex == 'siding':
        f = k.m('FRACT', k.m('MULTIPLY', z, 3.6)); height = k.m('SUBTRACT', 1., f); strength, dist = .55, .035
        col = k.mix(k.m('MULTIPLY', k.smooth(f, .9, 1.), .35), col, k.mix(1., col, lin('#8d7f95'), 'MULTIPLY'))
    elif tex in ('brick', 'tiles'):
        sc, rh, bw = (1.9, .28, .62) if tex == 'brick' else (.8, .7, .7)
        vec = k.n('CombineXYZ', i0=k.m('ADD', x, y) if tex == 'brick' else x, i1=z if tex == 'brick' else y).outputs[0]
        b = k.n('TexBrick', {'offset': .5 if tex == 'brick' else 0.}, Vector=vec, Scale=sc, Color1=col,
                Color2=tuple(c * .8 for c in col[:3]) + (1,), Mortar=tuple(c * .5 for c in col[:3]) + (1,),
                Mortar_Size=.018, Mortar_Smooth=.4, Brick_Width=bw, Row_Height=rh)
        col = b.outputs[0]; height = k.m('SUBTRACT', 1., b.outputs[1]); strength, dist = .5, .02
    elif tex == 'plank':
        f = k.m('FRACT', k.m('MULTIPLY', x, 3.))
        height = k.m('MULTIPLY', k.smooth(f, 0., .05), k.m('SUBTRACT', 1., k.smooth(f, .95, 1.)))
        sv = k.n('CombineXYZ', i0=k.m('MULTIPLY', x, 14.), i1=y, i2=k.m('MULTIPLY', z, 1.)).outputs[0]
        g = k.n('TexNoise', Vector=sv, Scale=1.6, Detail=4.).outputs[0]
        col = k.mix(k.m('MULTIPLY', k.smooth(g, .35, .7), .3), col, tuple(c * .55 for c in col[:3]) + (1,))
        col = k.mix(k.m('MULTIPLY', k.m('SUBTRACT', 1., height), .6), col, tuple(c * .3 for c in lin(hexc)[:3]) + (1,))
    elif tex == 'asphalt':
        g = k.n('TexNoise', Vector=p, Scale=60., Detail=2.).outputs[0]
        b = k.n('TexNoise', Vector=p, Scale=.5, Detail=4.).outputs[0]
        height = g; strength, dist = .35, .012
        col = k.mix(k.m('MULTIPLY', b, .5), col, tuple(c * .7 for c in col[:3]) + (1,))
    elif tex == 'weave':
        tc = k.n('TexCoord').outputs['Object']
        g = k.n('TexNoise', Vector=tc, Scale=120., Detail=2.).outputs[0]
        height = g; strength, dist = .25, .004
    if height is not None:
        ins['Normal'] = k.n('Bump', Strength=strength, Distance=dist, Height=height).outputs[0]
    if petrify:
        fac, edge = grp(k, 'mask')[:]
        col = k.mix(edge, col, tuple(c * .18 for c in lin(hexc)[:3]) + (1,))
    if emit:
        ins.update(Emission_Color=lin(hexc), Emission_Strength=float(emit))
    sh = k.n('BsdfPrincipled', Base_Color=col, **ins).outputs[0]
    if petrify:
        sh = k.n('MixShader', i0=fac, i1=sh, i2=grp(k, 'stone', Tint=(1, 1, 1, 1), Moss=0.)[0]).outputs[0]
    finish(k, sh)
    CACHE[key] = m
    return m


def stone(tint='#ffffff', moss=.6):
    key = ('stone', tint, moss)
    if key not in CACHE:
        m, k = new_mat('stone' + tint)
        finish(k, grp(k, 'stone', Tint=lin(tint), Moss=moss)[0]); CACHE[key] = m
    return CACHE[key]


def glow(hexc, s):
    key = ('glow', hexc, s)
    if key not in CACHE:
        m, k = new_mat('glow' + hexc)
        finish(k, k.n('Emission', i0=lin(hexc), i1=float(s)).outputs[0]); CACHE[key] = m
    return CACHE[key]


# ---------------------------------------------------------------- scene
def sky(zenith, mid, horizon, glow_c, sun_dir, sun_strength, sun_col, glow_amt=1., ambient=1., disc=True, angle=2.5, clouds=.5, key=None):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes.clear(); k = NT(w.node_tree)
    v = k.n('TexCoord').outputs['Generated']
    z = k.xyz(v)[2]
    c = k.mix(k.smooth(z, -.02, .22), lin(horizon), lin(mid))
    c = k.mix(k.smooth(z, .15, .75), c, lin(zenith))
    s = Vector(sun_dir).normalized()
    # soft streaky clouds
    st = k.n('Mapping', Vector=v, Scale=(2.2, 2.2, 9.)).outputs[0]
    n = k.n('TexNoise', Vector=st, Scale=1.6, Detail=5., Roughness=.55).outputs[0]
    c = k.mix(k.m('MULTIPLY', k.m('MULTIPLY', k.smooth(n, .5, .72), clouds), k.smooth(z, .02, .15)), c, lin('#ffe3d6'))
    dot = k.n('VectorMath', {'operation': 'DOT_PRODUCT'}, i0=v, i1=tuple(s)).outputs['Value']
    dot = k.m('MAXIMUM', dot, 0.)
    g = k.m('ADD', k.m('MULTIPLY', k.m('POWER', dot, 7.), .45 * glow_amt), k.m('MULTIPLY', k.m('POWER', dot, 90.), .9 * glow_amt))
    if disc: g = k.m('ADD', g, k.m('MULTIPLY', k.smooth(dot, .9972, .9978), 3.5))
    c = k.mix(g, c, lin(glow_c), 'ADD')
    lp = k.n('LightPath').outputs['Is Camera Ray']
    st = k.m('ADD', k.m('MULTIPLY', lp, 1.), k.m('MULTIPLY', k.m('SUBTRACT', 1., lp), ambient))
    k.set(k.n('OutputWorld').inputs[0], k.n('Background', i0=c, i1=st).outputs[0])
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun_strength; l.color = lin(sun_col)[:3]; l.angle = math.radians(angle)
    o = place(l, rot=Vector(key or sun_dir).to_track_quat('Z', 'Y').to_euler())
    return o


def fog(hexc, dens, start=6, low=1.5):
    G['fog_c'].outputs[0].default_value = lin(hexc)
    for a, b in (('fog_d', dens), ('fog_s', start), ('fog_low', low)): G[a].outputs[0].default_value = b


def light(kind, loc, power, col, size=1, target=None, parent=None):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = lin(col)[:3]
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = place(l, loc, parent=parent)
    o.visible_camera = False
    if target is not None:
        o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat('Z', 'Y').to_euler()
    return o


class Cam:
    def __init__(self):
        c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.clip_end = 2000; c.clip_start = .02
        self.c, self.o = c, place(c); bpy.context.scene.camera = self.o

    def look(self, pos, tgt, fov=50, focus=None, fstop=None, roll=0):
        pos, tgt = Vector(pos), Vector(tgt)
        q = (pos - tgt).to_track_quat('Z', 'Y')
        self.o.location = pos
        self.o.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler()
        self.c.sensor_height = 24; self.c.lens = 12 / math.tan(math.radians(fov) / 2)
        self.c.dof.use_dof = fstop is not None
        if fstop is not None:
            self.c.dof.focus_distance = focus if focus else (pos - tgt).length
            self.c.dof.aperture_fstop = fstop


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    CACHE.clear(); G.clear(); init_groups()


def ease(t, a=0., b=1.):
    t = min(1, max(0, (t - a) / (b - a))) if b != a else float(t >= a)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    if np.isscalar(a): return a + (b - a) * t
    return tuple(x + (y - x) * t for x, y in zip(a, b))
