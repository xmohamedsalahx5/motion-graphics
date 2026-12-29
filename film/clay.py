"""clay.py stills 0.5,1.4 [percent] | part A B | mux -> the opening 4.92 s as a playdough stop-motion set: 12 poses a second, each pose modelled and photographed on its own (no motion blur).
Look studied from style 595 of petergpt/cpp-3d-styles (MIT): thumbed balls, thick rolls, pinched discs, short fingerprint whorls. Everything here is rebuilt in Blender."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ARG = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import film as F; from world import *; import world as WD, bmesh
from type_ar import Word
os.chdir(os.path.join(HERE, '..')); PF = 12; END = 59; CUTS = (26, 47); Q = F.Q; kf = F.kf; U = 219.6
SER, BOLD, MED = 'fonts/private/ThmanyahSerifDisplay-Black.otf', FB, 'fonts/private/GraphikArabic-Medium.otf'
if not os.path.exists(SER): SER = FT
if not os.path.exists(MED): MED = FB
C = dict(yell='FFB400', teal='1CA6B8', aqua='6FD3DA', cream='FFF0D6', navy='1F2C6B', red='F0452F', purple='5A3FB0', lilac='8468D8', pink='FF6E9C', coral='FF7F6B', blush='FFB39F', ink='221A1E', green='35B56A', white='FFF8EC', orange='FF8A1E')
P0 = lambda px, py, y=0.: (lambda x, z: (x * (17 + y) / 17, y, 3.2 + (z - 3.2) * (17 + y) / 17))((px - 540) / U, (960 - py) / U + 2.5)   # screen pixel -> the point at depth y that the camera sees there
WALL = 2.6; WK = (17 + WALL) / 17
_k = 0
def rnd(*s): return random.Random(hash(s))
def clay(col, big=1.):   # one lump of dough: soft colour drift, fine grain, scattered thumbprints. Everything shifts a hair from pose to pose, as handled clay does
    n = 'c_%s_%.2f' % (col, big)
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = mat(n, C[col], .56, 0, 0); N, L = m.node_tree.nodes, m.node_tree.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value = .38; b.inputs['Subsurface Weight'].default_value = 0; b.inputs['Subsurface Radius'].default_value = (.12, .07, .05); b.inputs['Subsurface Scale'].default_value = .5
    def nd(k, **v):
        o = N.new(k)
        for a, x in v.items(): setattr(o, a, x)
        return o
    def M_(op, a, b_=None, c_=None):
        o = nd('ShaderNodeMath', operation=op)
        for i, x in enumerate((a, b_, c_)):
            if x is None: continue
            if isinstance(x, (int, float)): o.inputs[i].default_value = x
            else: L.new(x, o.inputs[i])
        return o.outputs[0]
    tc = nd('ShaderNodeTexCoord').outputs['Object']; j = rnd(n, _k // 2); mp = nd('ShaderNodeMapping'); L.new(tc, mp.inputs[0]); mp.inputs[1].default_value = [3.1 + j.uniform(-.012, .012) for _ in 'xyz']; v = mp.outputs[0]
    vo = nd('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.25 / big; L.new(v, vo.inputs['Vector']); ds = nd('ShaderNodeVectorMath', operation='SUBTRACT'); L.new(v, ds.inputs[0]); L.new(vo.outputs['Position'], ds.inputs[1]); sc = nd('ShaderNodeMapping'); L.new(ds.outputs[0], sc.inputs[0]); sc.inputs[3].default_value = (1.25, 1, .85); ln = nd('ShaderNodeVectorMath', operation='LENGTH'); L.new(sc.outputs[0], ln.inputs[0]); r = ln.outputs['Value']
    wn = nd('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.2 / big; L.new(v, wn.inputs['Vector']); ring_ = M_('SINE', M_('MULTIPLY_ADD', M_('MULTIPLY_ADD', wn.outputs[0], .16 * big, r), 2 * math.pi / (.043 * big), 0.)); fade = M_('SMOOTH_MIN', M_('MAXIMUM', M_('MULTIPLY_ADD', r, -4.5 / big, 1.45), 0.), 1., .2)
    pick = nd('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], pick.inputs[0]); on = M_('GREATER_THAN', pick.outputs[0], .42); wh = M_('MULTIPLY', M_('MULTIPLY', ring_, fade), on); press = M_('MULTIPLY', M_('MULTIPLY', fade, on), -2.2)
    g = nd('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 26 / big; g.inputs['Detail'].default_value = 2; L.new(v, g.inputs['Vector']); lump = nd('ShaderNodeTexNoise'); lump.inputs['Scale'].default_value = 2.1 / big; lump.inputs['Detail'].default_value = 0; L.new(v, lump.inputs['Vector'])
    h = M_('ADD', M_('MULTIPLY', wh, .0045 * big), M_('ADD', M_('MULTIPLY', press, .010 * big), M_('ADD', M_('MULTIPLY', g.outputs[0], .009 * big), M_('MULTIPLY', lump.outputs[0], .09 * big)))); bp_ = nd('ShaderNodeBump'); bp_.inputs['Strength'].default_value = .85; bp_.inputs['Distance'].default_value = 1; L.new(h, bp_.inputs['Height']); L.new(bp_.outputs[0], b.inputs['Normal'])
    mx = nd('ShaderNodeMix', data_type='RGBA'); f = M_('MULTIPLY_ADD', lump.outputs[0], .5, -.1); L.new(f, mx.inputs[0]); a = lin(C[col]); mx.inputs[6].default_value = [min(1, x * 1.06) for x in a[:3]] + [1]; mx.inputs[7].default_value = [x * .78 for x in a[:3]] + [1]; L.new(mx.outputs[2], b.inputs['Base Color']); return m
def dough(o, col, vox=0, sm=6, amp=.03, size=.55, big=1., seed=0):   # turns clean geometry into handled geometry
    if o.type != 'MESH':
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new(o.name, me); S_().collection.objects.link(q); q.matrix_local = o.matrix_local; q.parent = o.parent; bpy.data.objects.remove(o); o = q
    o.data.materials.clear(); o.data.materials.append(clay(col, big))
    if vox: r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True
    if vox and sm: s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = sm
    if amp:
        t = bpy.data.textures.new('t', 'CLOUDS'); t.noise_scale = size; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = amp * 2; d.mid_level = .5; j = rnd(o.name, seed, _k // 2); e = empty('te'); e.location = [seed * 1.7 + j.uniform(-.03, .03) for _ in 'xyz']; d.texture_coords = 'OBJECT'; d.texture_coords_object = e
    smooth(o); return o
S_ = lambda: WD.S
def ico(r, col, par=None, loc=(0, 0, 0), sub=5, **k):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r); o = bpy.context.object; o.parent = par; o.location = loc; return dough(o, col, **k)
def roll(p, q, r, col, par=None, seed=0):   # a thick rolled sausage between two points
    p, q = Vector(p), Vector(q); d = q - p; o = lathe('roll', capsule(r, max(.001, d.length / 2 - r), -90, 90, 20), M['white'], 40, par=par); o.location = (p + q) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return dough(o, col, amp=.018, size=.3, big=.6, seed=seed)
def slab(polys, col, loc, ext=.1, bev=.08, par=None, rot=0, vox=.035, big=1., amp=.02, seed=0, sm=5): o = plate('slab', polys, M['white'], ext, bev, par); o.location = loc; o.rotation_euler = (R(90), R(rot), 0) if not rot else (R(90), 0, 0); p = o; p = dough(p, col, vox, sm, amp, .5, big, seed); (p.rotation_euler.rotate_axis('Z', R(-rot)) if rot else None); return p
def studio(wall, disc_, dk, dx=600, dy=1130, dr=600):   # a sheet of dough bent into floor and wall, one big pinched disc on it
    pr = [(-6.7, 0), (WALL - 1.4, 0)] + [(WALL - 1.4 + 1.4 * math.sin(a), 1.4 - 1.4 * math.cos(a)) for a in (math.pi / 2 * i / 12 for i in range(1, 13))] + [(WALL, 14)]; pts = []
    for (a, b), (c_, d) in zip(pr, pr[1:]): n = max(1, int(math.hypot(c_ - a, d - b) / .16)); pts += [(a + (c_ - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    X_ = [-8 + .16 * i for i in range(101)]; v = [(x, y, z) for y, z in pts for x in X_]; n = len(X_); f = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(pts) - 1) for k in range(n - 1)]; me = bpy.data.meshes.new('set'); me.from_pydata(v, [], f); o = bpy.data.objects.new('set', me); S_().collection.objects.link(o); dough(o, wall, amp=.07, size=1.3, big=1.7)
    if dk > .02: r = dr / U * WK * dk; q = lathe('disc', rbox(r, -.05, .16, .10, 6), M['white'], 128); q.location = P0(dx, dy, WALL - .04); q.rotation_euler = (R(90), 0, 0); dough(q, disc_, amp=.035, size=.8, big=1.5)
def hero(x, y, rpx, look=(0, 0), sq=1., rot=0, blink=0., wide=1., dy=0., sx=None):   # same contract as in film.py: pixels, and he squashes onto his own floor
    r = rpx / U; X_, Y_, Z_ = P0(x, y + rpx * (1 - sq), dy); a = 1 / sq ** .5 if sx is None else sx; p = empty('hero', (X_, Y_, Z_)); p.scale = (a, 1 / sq ** .5, sq); t = empty('tilt', par=p); t.rotation_euler = (0, R(rot), 0); e = empty('look', par=t); e.rotation_euler = (R(-look[1]), 0, R(look[0])); ico(r, 'yell', e, sub=6, amp=.045 * r, size=.6, big=max(.55, r / 1.25))
    for s in (-1, 1):
        az, el = R(17), R(9); d = Vector((s * math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        if blink > .5: o = tube('lid', [(d.x * r * 1.0 + r * .13 * math.cos(q), d.y * r * 1.01, d.z * r - r * .05 + r * .09 * math.sin(q)) for q in (R(20 + 140 * i / 12) for i in range(13))], r * .032, M['white'], e); dough(o, 'ink', amp=0, big=.4); continue
        o = ico(1, 'ink', e, d * r * .975, 4, amp=.012, size=.8, big=.5); o.scale = (r * .115, r * .07, r * .205 * wide); o.rotation_euler = (0, 0, R(s * 17)); g = ico(r * .04, 'white', e, d * r * 1.03 + Vector((r * .035, -r * .012, r * .09 * wide)), 3, amp=0, big=.4)
POP = ((1.22, .38), (.93, 1.14), (1.03, .97))
def word3d(text, font, size, col, right, base, t0, t, H, edge, fat, step, amp=.012, seed=0):   # one word pressed onto the wall: its outline is swollen into a soft relief. It arrives as a flat lump, stretches, settles
    k = round(t * PF) - int(t0 * PF + .35)
    if k < 0: return
    import skia, cv2, numpy as np; sx, sy = POP[k] if k < 3 else (1, 1); W = Word(text, font, size, None); p = W.path(0); b = p.computeTightBounds(); m = 30; w, h = int(b.width()) + 2 * m, int(b.height()) + 2 * m; q = 2; sf = skia.Surface(w * q, h * q); c = sf.getCanvas(); c.clear(0xFF000000); c.scale(q, q); c.translate(m - b.left(), m - b.top()); c.drawPath(p, skia.Paint(Color=0xFFFFFFFF, AntiAlias=True)); a = sf.toarray()[..., 0]
    d = (cv2.distanceTransform((a > 127).astype('u1'), cv2.DIST_L2, 5) - cv2.distanceTransform((a <= 127).astype('u1'), cv2.DIST_L2, 5)) / q + fat; d = cv2.GaussianBlur(d, (0, 0), 1.6 * step * q / 2)[::step * q // 2 or 1, ::step * q // 2 or 1]; g = step / 2 if step * q // 2 else 1 / q; u_ = np.clip(d / edge, 0, 1); z = np.where(d > 0, H * np.sqrt(1 - (1 - u_) ** 2), d * .11); z = np.maximum(z, -.45); ok = d > -4.2
    ny, nx = d.shape; idx = -np.ones(d.shape, int); idx[ok] = np.arange(ok.sum()); r_, c_ = np.nonzero(ok); u = WK / U; X_ = (c_ * g - m - b.width() / 2) * u; Z_ = -(r_ * g - m + b.top()) * u; o4 = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; f = np.stack([idx[:-1, :-1][o4], idx[1:, :-1][o4], idx[1:, 1:][o4], idx[:-1, 1:][o4]], 1)
    me = bpy.data.meshes.new('w'); me.from_pydata(np.stack([X_, -z[ok], Z_], 1).tolist(), [], f.tolist()); o = bpy.data.objects.new('w_' + text, me); S_().collection.objects.link(o); j = rnd(text, _k // 3); left = right - W.w(0); ox = 0; o.location = P0(right - ox + b.left() + b.width() / 2, base, WALL - .20); o = dough(o, col, 0, 0, amp, .30, .7, seed); o.scale = (sx, 1, sy); o.rotation_euler = (0, R(j.uniform(-.5, .5)), 0)
def words(t, small, ts, big, tb, size, y, cb, cs):
    while True:
        W = [Word(a, SER, size) for a in big.split()]; tot = sum(q.w(0) for q in W) + size * .26 * (len(W) - 1)
        if tot <= 900: break
        size -= 4
    x = 540 + tot / 2; top = min(y + q.path(0).computeTightBounds().top() for q in W)
    for a, q, t0 in zip(big.split(), W, tb): word3d(a, SER, size, cb, x, y, t0, t, .27, 24, 4, 3); x -= q.w(0) + size * .26
    fs = [BOLD if '*' in a else MED for a in small.split()]; small = small.replace('*', '').split(); W = [Word(a, f, 104) for a, f in zip(small, fs)]; tot = sum(q.w(0) for q in W) + 27 * (len(W) - 1); x = 540 + tot / 2
    for a, f, q, t0 in zip(small, fs, W, ts): word3d(a, f, 104, cs, x, min(352, top - 66), t0, t, .12, 9, 1.2, 2, .004); x -= q.w(0) + 27
def blob(cx, cy, r, col, dy, seed, n=9, wob=.16):   # a thrown lump, seen from the front
    j = rnd('blob', seed); ph = [j.uniform(0, 6.3) for _ in range(4)]; P = [(r * (1 + wob * math.sin(n * a + ph[0]) + wob * .5 * math.sin((n // 2) * a + ph[1])) * math.cos(a), r * (1 + wob * math.sin(n * a + ph[0]) + wob * .5 * math.sin((n // 2) * a + ph[1])) * math.sin(a)) for a in (2 * math.pi * i / 200 for i in range(200))]; slab([P], col, P0(cx, cy, dy), .08, .12, vox=max(.028, r * .02), big=.8, amp=.025, seed=seed)
def crumbs(t, t0, x, y, cols, n, seed, spread=420, a0=200, a1=340):   # pinches of clay that jump off a hit and stay on the floor
    d = t - t0
    if d < 0: return
    for i in range(n):
        j = rnd(seed, i); a = R(j.uniform(a0, a1)); v = j.uniform(.55, 1) * spread * 2.2; u = min(d, .42); px = x + v * math.cos(a) * u; py = y + v * math.sin(a) * u + 2300 * u * u; r = j.uniform(9, 19); py = min(py, 1509 - r); ico(r / U, cols[i % len(cols)], None, P0(px, py, j.uniform(-.7, .2)), 3, amp=.02, size=.1, big=.4, seed=i)
E12 = lambda t, a, d=.25: kf(t, (a, 0), (a + d, 1, 'back'))
def s1(t):
    studio('teal', 'aqua', 1); x, y, q, r = F.hop(t, [(-.12, 540, -260, 0), (.40, 540, 1236, 1), (1.12, 540, 1236, 0), (1.42, 540, 1236, 210), (2.6, 540, 1236, 0)])
    if t < .40: y = lerp(-420, 1236, ((t + .12) / .52) ** 2); q = 1.12
    b = F.blinks(t, .47, 1.85); hero(x, y, 270, (kf(t, (.7, 0), (.95, -14), (1.2, 0)), kf(t, (.6, 4), (1.05, 24), (1.45, 7))), q, r, b, kf(t, (1.1, 1), (1.3, 1.22), (1.9, 1.08)))
    g = E12(t, 1.40, .2)
    if g > .05:
        for i in range(9): a = R(lerp(-198, 18, i / 8)); j = rnd('ray', i); w = 372 + 8 * j.uniform(-1, 1); l = (118 if i % 2 else 80) * g; i != 4 and roll(P0(540 + w * math.cos(a), 1236 + w * math.sin(a), WALL - .32), P0(540 + (w + l) * math.cos(a), 1236 + (w + l) * math.sin(a), WALL - .32), .105 * min(1.1, .5 + .5 * g), ('red', 'cream', 'orange')[i % 3], seed=i)
    crumbs(t, 1.42, 540, 1470, ('red', 'cream', 'orange', 'navy'), 12, 'a', 640, 188, 352); words(t, 'تخيّل إن *عندك*', Q[0], 'فكرة رهيبة', Q[0][3:], 250, 600, 'cream', 'navy')
    k = round(t * PF) - 23
    if k >= 0:   # the next set's dough is pushed up over the lens
        top = (1500, 760, -260)[min(k, 2)]; X_ = 4; P = [(-X_, -14), (X_, -14)] + [(X_ - 2 * X_ * i / 90, .10 * math.sin(i * .55 + k) + .06 * math.sin(i * .23 + 2 * k)) for i in range(91)]; slab([P], 'purple', P0(540, top, -7.2), .10, .13, vox=.045, big=.8, amp=.03, seed=5)
def lerp(a, b, u): return a + (b - a) * u
def s2(t):
    studio('purple', 'lilac', E12(t, 2.14, .22))
    for i in (3, 2, 1):
        h = 1.35 * i * E12(t, 2.16 + .085 * i, .26); X_ = 1.1 + .75 * i + .045 * F.ring_(t, 3.06, 6, .1) * (i == 1)
        if h > .06: o = WD.box(0, 0, 0, 3.4, 2.4, h, 'white', min(.16, h * .3)); o.location.x += X_; o.location.y += .15 * i; o.name = 'st%d' % i; dough(o, 'pink', .05, 5, .035, .7, 1.2, i)
    x, y, q, r = F.hop(t, [(2.0, 215, 1388, 0), (2.80, 235, 1388, 0), (3.06, 448, 1330, 190), (3.34, 285, 1388, 90), (3.50, 235, 1388, 26), (4.5, 235, 1388, 0)]); sx = None
    if 3.06 <= t < 3.34: r = -60 * (t - 3.06) / .28
    if t >= 3.34: r = kf(t, (3.34, -16), (3.55, 0))
    if 3.04 < t < 3.14: sx, q, x, r = .72, 1.16, 492, 0
    if t > 3.55: q = .93
    hero(x, y, 121, (kf(t, (2.2, 0), (2.4, 30), (3.1, 24), (3.45, 0), (3.6, 24)), kf(t, (2.2, 0), (2.4, 30), (3.35, 5), (3.6, 32))), q, r, F.blinks(t, 2.62, 3.12, 3.44), 1.08, sx=sx); crumbs(t, 3.06, 560, 1300, ('pink', 'yell'), 7, 'b', 300, 150, 300)
    words(t, 'بس ما تعرف *كيف*', Q[1], 'تنفّذها !', (Q[1][4], Q[1][4] + .16), 270, 600, 'cream', 'cream'); k = round(t * PF) - 44
    if k >= 0: blob(lerp(300, 540, k / 2), lerp(1300, 960, k / 2), (.45, 1.4, 3.7)[min(k, 2)], 'coral', -7.2, k, wob=(.10, .13, .10)[min(k, 2)])
NIB = [(0, -1.0), (.10, -.86), (.34, -.40), (.47, .02), (.43, .34), (.28, .62), (-.28, .62), (-.43, .34), (-.47, .02), (-.34, -.40), (-.10, -.86)]
def s3(t):
    studio('coral', 'blush', 1, 600, 1180, 590); op = kf(t, (3.92, 0), (4.35, 17, 'back')); n = E12(t, 3.93, .2)
    for i, k in enumerate(('navy', 'red', 'purple', 'aqua', 'green')): slab([[(a, b) for a, b in rrect(0, 1.02, .52, 2.3, .16)]], k, P0(330, 1330, .62 - .11 * i), .02, .045, rot=(i - 2.4) * op, vox=.03, big=.8, amp=.012, seed=i).scale = (max(n, .05),) * 3
    z = kf(t, (3.85, 200), (4.10, 1125, 'fall')); s = F.ring_(t, 4.10) if t > 4.1 else 0; L = letters('ع', FB, 1.85); L.sort(key=lambda c: -(max(p[0] for p in c) - min(p[0] for p in c))); o = plate('ain', L, M['white'], .24, .15); o.data.offset = 0; h = max(p[1] for p in L[0]); o.location = P0(X_px(.72), z, .1); o.rotation_euler = (R(90), 0, R(kf(t, (3.85, 60), (4.35, -14), (5.4, -20, 'linr')))); o = dough(o, 'cream', .035, 6, .035, .6, 1.1, 3); q = 1 - .14 * max(0, s); o.scale = (1 + .10 * max(0, s), q, 1); o.location.z -= h * (1 - q) ; o.location.z += (h - (1509 - 1125) / U)
    e = kf(t, (4.18, 0), (4.5, 1, 'out')); p = empty('pen', P0(lerp(1250, 905, e), lerp(420, 800, e) + 14 * math.sin(t * 9), -.55)); p.rotation_euler = (0, R(lerp(70, 34, e)), 0); p.scale = (.78,) * 3
    for polys, col, y, x in (([NIB], 'white', 0, .08), ([rrect(0, .74, .82, .34, .1)], 'green', -.02, .12)): slab(polys, col, (0, y, 0), x, .06, p, vox=.03, big=.7, amp=.015)
    ico(.12, 'ink', p, (0, -.17, .08), 4, amp=.01, big=.4).scale = (1, .45, 1); q_ = roll((0, -.15, -.02), (0, -.15, -.62), .028, 'ink', p); q_.name = 'slit'
    x, y, q, r = F.hop(t, [(3.8, -160, 1355, 0), (4.05, 90, 1355, 70), (4.27, 265, 1355, 90), (6, 265, 1355, 0)]); hero(x, y, 150, (kf(t, (4.2, 28), (4.5, 30), (4.75, 14)), kf(t, (4.2, 6), (4.45, 24))), q, r, F.blinks(t, 4.7), 1.12, -.5); crumbs(t, 4.10, 700, 1470, ('cream', 'navy', 'red'), 7, 'c', 260)
    words(t, 'تحتاج', Q[2], 'مصمّم ؟', (Q[2][1], Q[2][1] + .16), 270, 600, 'navy', 'navy')
X_px = lambda x: 540 + U * x
def pose(k):
    global _k; _k = k; t = k / PF + .035; reset(); S = WD.S; cam(); c = S.camera; j = rnd('cam', k); a = [i for i in (0, *CUTS) if i <= k][-1]; u = 1 - F.E['out'](min(1, (k - a) / 6)); c.data.lens = 70 * (1 + .05 * u) ; c.location.x += .02 * j.uniform(-1, 1); c.rotation_euler.rotate_axis('Z', R(j.uniform(-.06, .06)))
    c.data.dof.use_dof = True; c.data.dof.focus_distance = 16.4; c.data.dof.aperture_fstop = 2.5 if k in (23, 24, 25, 44, 45, 46) else .55
    sun(2.5, (46, 0, -40), 16); wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; b = next(x for x in wd.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = (1, .95, .92, 1); b.inputs[1].default_value = .62 * j.uniform(.985, 1.015)
    (s1 if k < CUTS[0] else s2 if k < CUTS[1] else s3)(t); S.render.engine = 'CYCLES'; Y = S.cycles; Y.samples = 14; Y.use_adaptive_sampling = True; Y.adaptive_threshold = .08; Y.use_denoising = True; Y.max_bounces = 2; Y.caustics_reflective = Y.caustics_refractive = False; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.threads_mode = 'FIXED'; S.render.threads = 2
def shoot(k, out, pct=100): pose(k); S = WD.S; S.render.resolution_percentage = pct; S.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    os.makedirs('build/clay', exist_ok=True)
    if ARG[0] == 'stills':
        for t in ARG[1].split(','): t0 = time.time(); shoot(round(float(t) * PF), 'build/clay/t_%s.png' % t, int(ARG[2]) if len(ARG) > 2 else 40); print('POSE', t, round(time.time() - t0, 1), flush=True)
    if ARG[0] == 'part':   # part FIRST STEP PERCENT
        d = 'build/clay/p%s' % ARG[3]; os.makedirs(d, exist_ok=True)
        for k in range(int(ARG[1]), END, int(ARG[2])):
            f = '%s/%04d.png' % (d, k)
            if not os.path.exists(f): t0 = time.time(); shoot(k, f, int(ARG[3])); print('POSE', k, round(time.time() - t0, 1), flush=True)
