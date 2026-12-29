"""world.py N [N ...] -> build/world/NN.png: the 3D sets of the film "the journey of an idea". One hero (a little yellow ball with eyes) lives in all of them."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); from kit3d import *
import kit3d, re
os.chdir(os.path.join(HERE, '..'))
FB, FT = 'fonts/private/GraphikArabic-Bold.otf', 'fonts/private/ThmanyahSerifDisplay-Bold.otf'
HEX = dict(pink='F59ABB', green='0E4A38', leaf='2F8F63', red='EA4426', cream='FBE9CB', yell='FFC21A', sky='9FD3EE', ink='1B1718', white='FFFDF8', clay='D97757')
M = {}
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = kit3d.S = bpy.context.scene; M.clear()
    for k, h in HEX.items(): M[k] = mat(k, h, .5, 0, .15)
    M['eye'] = mat('eye', HEX['ink'], .15, 0, 1)
def cyc(k, back=7):   # floor that bends up into the wall: one endless colour
    m = mat('set', HEX[k], .9, 0, 0); pts = [(-14, 0)] + [(back - 3, 0)] + [(back - 3 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in (math.pi / 2 * i / 24 for i in range(25))] + [(back, 30)]
    v = [(x, y, z) for y, z in pts for x in (-30, 30)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
    me = bpy.data.meshes.new('set'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('set', me); S.collection.objects.link(o); smooth(o)
def cam(h=3.2, tz=2.5, dist=17, lens=70, x=0, tx=0, roll=0, fov=None):
    d = bpy.data.cameras.new('c'); d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.lens = lens; o = bpy.data.objects.new('c', d); S.collection.objects.link(o); o.location = (x, -dist, h); o.rotation_euler = (Vector((tx, 0, tz)) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', R(roll)); S.camera = o
def sun(e=2.35, rot=(48, 0, -38), soft=9):
    d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.angle = R(soft); d.color = (1, .95, .87); o = bpy.data.objects.new('s', d); S.collection.objects.link(o); o.rotation_euler = [R(a) for a in rot]
def ball(x, y, z, r=.55, look=(0, 0), k='yell', eyes=1, sq=1, rot=0, wide=1):   # look: right/left and up/down, in degrees from the camera; sq < 1 squashes
    p = empty('b', (x, y, z)); lathe('ball', capsule(r, 0, -90, 90, 48), M[k], par=p)
    if eyes:
        e = empty('e', par=p); e.rotation_euler = (R(-look[1]), 0, R(look[0]))
        for s in (-1, 1):
            a = R(17); o = lathe('eye', capsule(r * .135, 0, -90, 90, 20), M['eye'], par=e); o.location = (s * r * .97 * math.sin(a), -r * .97 * math.cos(a), r * .12); o.scale = (.8, .45, 1.45 * wide)
            g = lathe('glint', capsule(r * .035, 0, -90, 90, 12), M['white'], par=e); g.location = (s * r * .97 * math.sin(a) + r * .03, -r * 1.035 * math.cos(a), r * .22)
    p.scale = (1 / sq ** .5, 1 / sq ** .5, sq); p.rotation_euler = (0, R(rot), 0); return p
def box(x, y, z, w, d, h, k, r=.06, par=None):   # x, y = middle, z = underside
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 5; o.data.materials.append(M[k]); smooth(o); w_ = o.modifiers.new('n', 'WEIGHTED_NORMAL'); o.parent = par; return o
def cyl(x, y, z, r, h, k, b=.06, par=None): o = lathe('cyl', rbox(r, 0, h, b), M[k], par=par); o.location = (x, y, z); return o
def sayz(text, w, x, y, z, k, f=FB, ext=.03, par=None): o = plate('t', letters(text, f, w), M[k], ext, .006, par, y); o.location = (x, y, z); return o
def logo(name, size, x, y, z, k, par=None):   # the official mark, unchanged, laid flat on a surface
    from fontTools.svgLib.path import parse_path; from fontTools.pens.recordingPen import RecordingPen
    pen = RecordingPen(); parse_path(re.search(r' d="([^"]+)"', open('film/assets/%s.svg' % name).read())[1], pen); out, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo': p0 = cur[-1]; cur += [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * a[0][i] + 3 * (1 - t) * t * t * a[1][i] + t ** 3 * a[2][i] for i in (0, 1)) for t in (j / 12 for j in range(1, 13))]
        elif op == 'qCurveTo': p0 = cur[-1]; cur += [tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * a[0][i] + t * t * a[1][i] for i in (0, 1)) for t in (j / 10 for j in range(1, 11))]
        else: out.append(cur if cur[0] != cur[-1] else cur[:-1])
    s = size / 24; o = plate(name, [[((p[0] - 12) * s, (12 - p[1]) * s) for p in c] for c in out], M[k], .012, 0, par, y); o.location = (x, y, z); return o
def tile(name, x, y, z, w, k, lk, rot=0, d=.5): p = empty('tile', (x, y, z)); plate('tile', [rrect(0, 0, w, w, w * .225, 14)], M[k], d / 2, .05, p); logo(name, w * .62, 0, -d / 2 - .065, 0, lk, p); p.rotation_euler = (0, 0, R(rot)); return p
def door(x, y, k, words=(), w=2.3, h=4.1, rx=0, rz=0):
    p = empty('door', (x, y, 0)); p.rotation_euler = (R(rx), 0, R(rz)); box(0, .06, 0, w + .34, .22, h + .17, 'white', .05, p); box(0, -.06, .0, w, .2, h, k, .04, p)
    for zz, hh in ((.35, 1.35), (1.95, 1.8)): box(0, -.17, zz, w - .6, .05, hh, k, .03, p)
    o = lathe('knob', capsule(.12, 0, -90, 90, 20), M['yell'], par=p); o.location = (-w / 2 + .24, -.28, 1.85)
    if words:
        box(0, -.27, 2.32, w - .42, .1, 1.06, 'white', .05, p); n = len(words)
        for i, (s, ww) in enumerate(words): sayz(s, ww, 0, -.35, 2.85 + (n - 1) * .22 - i * .46, 'ink', par=p)
    return p
def bubble(x, y, z, w, h, k, side=1, d=.3, rx=0, rz=0):
    p = empty('bub', (x, y, z)); r = min(w, h) * .32; b = rrect(0, 0, w, h, r, 14); plate('bub', [b], M[k], d / 2, .06, p); q = h * .26; plate('tail', [[(side * w * .16, -h / 2 + .12), (side * w * .36, -h / 2 + .12), (side * w * .36, -h / 2 - q)]], M[k], d / 2 - .02, .04, p); p.rotation_euler = (R(rx), 0, R(rz)); return p
def cloud(x, y, z, s, k='white'):
    for a, b, c, r in ((-1.05, 0, -.05, .55), (-.4, -.1, .3, .75), (.45, 0, .35, .85), (1.15, 0, 0, .6), (.1, -.15, -.15, .75), (.7, -.2, -.15, .6), (-.7, -.2, -.15, .55)): o = lathe('cl', capsule(r * s, 0, -90, 90, 40), M[k]); o.location = (x + a * s, y + b * s, z + c * s)
def arch(x, y, z, w, h, d, k, t=.42): r = w / 2; P = [(-r, 0)] + [(-r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi * i / 32 for i in range(33))] + [(r, 0), (r - t, 0)] + [((r - t) * math.cos(a), h - r + (r - t) * math.sin(a)) for a in (math.pi * i / 32 for i in range(33))] + [(-r + t, 0)]; o = plate('arch', [P], M[k], d / 2, .04, None, y); o.location = (x, y, z); return o
def gift(x, y, z, s, lid=0, rot=-18):
    p = empty('g', (x, y, z)); p.rotation_euler = (0, 0, R(rot)); p.scale = (s, s, s); box(0, 0, 0, 2, 2, 1.5, 'red', .06, p); box(0, 0, 0, .36, 2.03, 1.5, 'cream', .02, p); box(0, 0, 0, 2.03, .36, 1.5, 'cream', .02, p)
    q = empty('lid', (-.5 * (lid > 0), 0, 1.5 + lid), p); q.rotation_euler = (0, R(-24 if lid else 0), 0); box(0, 0, 0, 2.2, 2.2, .42, 'red', .06, q); box(0, 0, 0, .38, 2.23, .43, 'cream', .02, q); box(0, 0, 0, 2.23, .38, .43, 'cream', .02, q)
    for a in (-1, 1): tube('bow', [(a * (.34 - .34 * math.cos(t)) * 1.05, .0, .46 + .34 * math.sin(t) + .16 * (1 - math.cos(t))) for t in (2 * math.pi * i / 30 for i in range(30))], .07, M['cream'], q, True)
    return p
def track(pts, k='red', g=.26):
    for s in (-1, 1): tube('rail', [(x, y + s * g, z) for x, y, z in pts], .065, M[k])
    for i in range(0, len(pts), 5): x, y, z = pts[i]; tube('tie', [(x, y - g, z), (x, y + g, z)], .04, M['white'])
def spot(loc, tgt, e, ang): d = bpy.data.lights.new('sp', 'SPOT'); d.energy = e; d.spot_size = R(ang); d.spot_blend = .12; d.shadow_soft_size = .15; o = bpy.data.objects.new('sp', d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def s01(): cyc('pink'); cyl(0, 0, 0, 1.35, .10, 'white', .04); cyl(0, 0, .07, 1.1, .05, 'ink', .01); ball(.05, 0, 3.0, .78, (6, 14), sq=1.1, wide=1.1); [box(1.15 * math.cos(a), .9 * math.sin(a), 1.0 + .7 * (i % 3), .18, .18, .18, ('red', 'green', 'white')[i % 3], .03) for i, a in enumerate((.3, 1.4, 2.6, 3.6, 5.0))]; sun(); cam()
def s02():
    cyc('pink')
    for i in range(5): box(1.2 + .62 * i - .5, 1.0 + .3 * i, 0, 3.6, 2.6, 1.55 * (i + 1), 'green', .07) if i else None
    ball(-1.45, -.6, .5, .5, (32, 34), sq=.95); sun(); cam()
def s03(): cyc('cream'); door(.25, .4, 'red', (('مصمّم؟', 1.35),)); ball(-1.45, -1.0, .5, .5, (30, 22)); sun(); cam()
def s04(): cyc('cream'); door(-.25, .4, 'green', (('موشن', .95), ('ديزاينر؟', 1.25)), rz=0); ball(1.5, -1.0, .5, .5, (-30, 22)); sun(); cam()
def s05():
    cyc('cream', 24)
    for r in range(5):
        for i in range(-3, 4): door(i * 2.95 + (r % 2) * 1.45, 2 + r * 3.6, ('red', 'green', 'sky', 'pink')[(i * 3 + r * 2) % 4])
    ball(0, -2.4, .42, .42, (0, 16), sq=.92); sun(); cam(5.2, 2.6, 20, 58)
def s06():
    cyc('cream', 16)
    for i in range(7): door(2.75 - i * .95, .9 + i * .12, ('red', 'green', 'sky', 'pink')[i % 4], w=1.7, h=2.9, rx=(84, 72, 56, 40, 24, 10, 0)[i], rz=62)
    ball(-1.2, -2.0, .5, .5, (24, 14), sq=1.06, wide=1.15); sun(); cam(4.2, 2.6, 19, 64)
def s07(): cyc('red'); bubble(0, .2, 3.15, 4.0, 2.6, 'white', -1, .5); ball(1.05, .2, 5.05, .5, (-8, -10)); sun(); cam(3.2, 2.9)
def s08(): cyc('sky'); tile('openai', 0, 0, 1.62, 3.1, 'white', 'ink', -14); ball(.25, 0, 3.68, .55, (0, -14), sq=.86); sun(); cam()
def s09(): cyc('sky'); [ball(-1.75 + x, -y, r, r, (14, 4), eyes=1) for x, y, r in ((0, .9, .2), (.62, .7, .34), (1.52, .4, .52))]; ball(1.3, .9, 1.1, 1.1, (-6, 6)); [box(-1.4 + i * .8, 1.6, 0, .5, .5, .5 + i * .7, 'white', .05) for i in range(4)]; sun(); cam()
def s10():
    cyc('green', 12); box(0, -1.2, 0, 2.7, 7.6, .03, 'white', .01)
    for i in range(9): w = (1.5, 2.0, 1.7, 2.1, 1.3, 1.2, 2.0, 1.8, 2.1)[i]; box(1.1 - w / 2, 1.2 - i * .66, .03, w, .24, .012, 'red' if i in (0, 5) else 'ink', .004)
    o = lathe('roll', rbox(.7, -1.37, 1.37, .03), M['white']); o.rotation_euler = (0, R(90), 0); o.location = (0, 2.6, .7)
    for q in (-1, 1): c = lathe('core', rbox(.24, -.06, .06, .02), M['red']); c.rotation_euler = (0, R(90), 0); c.location = (q * 1.4, 2.6, .7)
    ball(0, 2.6, 1.95, .58, (0, -12), rot=10); sun(); cam(8.5, 1.35, 16, 70)
def s11(): cyc('pink'); tile('claude', 0, 0, 1.62, 3.1, 'cream', 'clay', 14); ball(-.3, 0, 4.15, .55, (0, -18), sq=1.12); sun(); cam()
def s12():
    cyc('cream'); arch(0, .3, 0, 3.4, 2.5, 1.2, 'green'); cyl(-.0, .2, 0, .72, .9, 'sky', .05); lathe('cone', [(.0001, 0), (.55, 0), (.0001, 1.0)], M['pink'], par=empty('c', (0, .2, .9))); box(-.7, .3, 2.5, 1.0, 1.0, 1.0, 'red', .06); cyl(.75, .3, 2.5, .55, .6, 'white', .06)
    ball(.75, .3, 3.62, .52, (-10, 4)); sun(); cam()
def loop(n=70, r=1.35, x0=-3.4, x1=3.4, z=.45): a = [(x0 + (0 - x0) * i / 24, .55 - .55 * i / 24, z) for i in range(24)]; b = [(r * math.sin(t), -.55 * t / (2 * math.pi) * 1.0, z + r - r * math.cos(t)) for t in (2 * math.pi * i / n for i in range(n))]; c = [(x1 * i / 24, -.55 - .55 * i / 24, z) for i in range(25)]; return a + b + c
def s13():
    cyc('red'); P = loop(); track(P, 'cream'); n = 24
    for j, (i, r) in enumerate(((10, .2), (24 + 10, .26), (24 + 22, .32), (24 + 34, .38))): x, y, z = P[i]; t = 2 * math.pi * max(0, i - 24) / 70; ball(x - (r + .06) * math.sin(t), y, z + (r + .06) * math.cos(t), r, eyes=0)
    t = 2 * math.pi * 49 / 70; x, y, z = P[24 + 49]; ball(x - .5 * math.sin(t), y, z + .5 * math.cos(t), .46, (-14, -10), rot=0, wide=1.15); sun(); cam()
def s14():
    cyc('sky', 12); P = [(p[0] * 1.0, p[1] + 2.2, p[2] * .9 + .1) for p in loop()]; track(P, 'red'); [box(-2.3 + .5 * i, 4.4, 0, .5, 1.6, 4.4 - .7 * i, 'green', .05) for i in range(5)]; arch(1.9, 4.5, 0, 2.6, 4.0, 1.0, 'pink'); box(1.9, 4.5, 4.0, .9, .9, .9, 'red', .06)
    cyl(-1.5, -.5, 0, .6, .7, 'white'); lathe('cone', [(.0001, 0), (.5, 0), (.0001, 1.1)], M['pink'], par=empty('c', (-1.5, -.5, .7))); cloud(-1.3, 5, 5.2, .5); box(1.55, -.6, 0, .9, .9, .9, 'cream', .05); door(.2, 6.3, 'red', w=1.7, h=3.0); cyl(0, -.9, 0, 1.0, .35, 'cream', .05)
    ball(0, -.9, .95, .6, (0, 8), wide=1.15); sun(); cam(4.2, 2.8, 20, 66)
def s15():
    cyc('green'); cyl(0, 0, 0, 1.25, .5, 'cream', .05); o = lathe('dome', [(1.02, 0), (1.06, .04), (1.0, .1)] + [(1.0 * math.cos(a), .1 + 1.0 * math.sin(a)) for a in (math.pi / 2 * i / 24 for i in range(25))][:-1] + [(.0001, 1.1)], M['red']); o.location = (0, 0, .5); k = lathe('k', capsule(.14, 0, -90, 90, 20), M['yell']); k.location = (0, 0, 1.72)
    ball(-1.55, -.9, .45, .45, (38, 14)); spot((2.2, -4, 10), (-.3, -.2, .4), 5200, 26); cam()
def s16(): cyc('sky'); cloud(.1, .4, 3.0, .98); box(-.55, .1, 3.75, .7, .7, .7, 'red', .05); arch(.6, .2, 3.85, 1.2, 1.2, .5, 'green', .25); ball(-1.0, -.9, .6, .6, (22, 38)); [ball(-.6 + i * .28, -.5, 1.45 + i * .38, .08 + i * .04, k='white', eyes=0) for i in range(3)]; sun(); cam()
def hat(x, y, z, s, kind, par=None):
    p = empty('h', (x, y, z), par); p.scale = (s, s, s)
    if kind == 0: lathe('brim', rbox(.8, 0, .08, .03), M['green'], par=p); lathe('top', rbox(.5, .05, .75, .06), M['green'], par=p); lathe('band', [(.505, .1), (.515, .12), (.515, .26), (.505, .28)], M['cream'], par=p)
    if kind == 1: q = lathe('beret', capsule(.72, 0, -90, 90, 30), M['red'], par=p); q.scale = (1, 1, .34); q.location = (.1, 0, .2); lathe('st', rbox(.05, .4, .6, .02), M['red'], par=p).location = (.1, 0, 0)
    if kind == 2: lathe('cone', [(.0001, 0), (.5, 0), (.0001, 1.15)], M['pink'], par=p); q = lathe('pom', capsule(.13, 0, -90, 90, 16), M['white'], par=p); q.location = (0, 0, 1.15)
    return p
def s17(): cyc('cream'); [(cyl(x, .8, 0, .62, h, k, .05), hat(x, .8, h, .72, t)) for x, h, k, t in ((-1.45, 1.9, 'sky', 0), (1.45, 2.3, 'pink', 2))]; b = ball(0, -.6, .95, .95, (0, 5)); h = hat(.12, -.6, 1.7, 1.05, 1); h.rotation_euler = (0, R(12), 0); sun(); cam()
def s18():
    cyc('red'); box(.75, -.3, 0, 2.5, 2.2, .75, 'cream', .16); cyl(.75, -.3, .75, .55, .10, 'ink', .04); tube('stick', [(.75, -.3, .8), (.42, -.3, 2.15)], .11, M['white']); k = lathe('k', capsule(.42, 0, -90, 90, 36), M['green']); k.location = (.36, -.3, 2.4); cyl(1.55, -.95, .75, .22, .14, 'red', .04)
    ball(-1.5, -.2, 1.9, .52, (22, 0), rot=-14); tube('path', [(-1.5 - .0 + .55 * math.sin(i / 5), .5, .15 + i * .05) for i in range(28)], .035, M['white']); sun(); cam()
def s19():
    cyc('green'); p = empty('ph', (.3, 0, 2.2)); p.rotation_euler = (R(-6), 0, R(-16)); plate('ph', [rrect(0, 0, 2.4, 4.25, .34, 14)], M['ink'], .13, .06, p); m = bpy.data.materials.new('scr'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath('build/board/01.png')); e = N.new('ShaderNodeEmission'); o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(t.outputs[0], e.inputs[0]); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    w, h = 1.07, 1.9; me = bpy.data.meshes.new('scr'); me.from_pydata([(-w, -.21, -h), (w, -.21, -h), (w, -.21, h), (-w, -.21, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); q = bpy.data.objects.new('scr', me); S.collection.objects.link(q); q.parent = p
    ball(-1.5, -1.3, .5, .5, (34, 24)); sun(); cam()
def s20():
    cyc('pink'); p = empty('clap', (0, 0, 1.75)); p.rotation_euler = (0, 0, R(12)); box(0, 0, -1.5, 3.3, .3, 2.5, 'ink', .07, p); logo('claude', 1.5, 0, -.17, -.28, 'clay', p)
    for z, a in ((1.03, 0), (1.42, -17)):
        q = empty('bar', (1.65, 0, z), p); q.rotation_euler = (0, R(-a), 0); box(-1.65, 0, 0, 3.3, .32, .36, 'ink', .04, q)
        for i in range(4): o = plate('st', [[(-.3 - i * .8, .03), (-.68 - i * .8, .03), (-.5 - i * .8, .33), (-.12 - i * .8, .33)]], M['white'], .004, 0, q, -.17)
    ball(-1.45, -1.1, .5, .5, (28, 16), wide=1.1); sun(); cam()
def s21(): cyc('red'); ball(0, 0, .75, .75, (0, 6), sq=.94, wide=1.25); sun(); cam()
def s22(): cyc('green'); o = sayz('3', 2.35, 0, 0, 1.85, 'cream', ext=.45); ball(.05, 0, 4.05, .52, (0, -6), wide=1.1); [box(x, y, 0, s, s, s, k, .05) for x, y, s, k in ((-1.7, -.9, .6, 'red'), (1.65, -.7, .75, 'pink'), (1.55, 1.6, 1.3, 'sky'), (-1.7, 1.5, 1.5, 'white'))]; sun(); cam()
def s23(): cyc('sky'); ball(0, -2, 1.1, 1.1, (0, 10), wide=1.25); [bubble(*a) for a in ((-1.45, 1.0, 3.0, 1.5, 1.0, 'white', 1), (1.4, 1.0, 3.35, 1.7, 1.1, 'pink', -1))]; sun(); cam()
def s24(): cyc('sky'); [bubble(*a) for a in ((.55, .3, 3.25, 3.0, .95, 'white', 1), (-.55, -.1, 1.95, 3.0, .95, 'pink', -1), (.55, -.5, .72, 2.9, .95, 'red', 1))]; ball(-1.35, .2, 3.9 - 1.0, .4, (24, -6)); sun(); cam()
def s25(): cyc('green'); gift(.1, .2, 0, 1.35, 0); ball(-1.5, -1.6, .45, .45, (34, 14)); sun(); cam()
def s26():
    cyc('cream')
    for i, l in enumerate('SKILL'): x = -1.76 + i * .88; dn = .16 if i == 4 else 0; box(x, -.2, 0, .8, 1.0, .25, 'ink', .05); box(x, -.2, .2 - dn, .74, .94, .55, 'red' if i == 4 else 'white', .1); o = sayz(l, .13 if l == 'I' else .36, x, -.2, 0, 'white' if i == 4 else 'ink', ext=.01); o.rotation_euler = (0, 0, 0); o.location = (x, -.2, .765 - dn)
    ball(1.55, -.1, 2.45, .52, (-6, -22), sq=1.1); sun(); cam(8.5, 1.9, 15, 70)
def s27(): cyc('pink'); g = gift(-.05, -5.2, 1.2, .62, 0, -24); g.rotation_euler = (R(20), R(-10), R(-24)); ball(.1, -4.2, 3.15, 1.05, (0, -4), wide=1.2, rot=8); [tube('sp', [(x, 0, z), (x * 1.25, 1.5, z - .5)], .04, M['white']) for x, z in ((-1.9, 3.6), (1.9, 3.3), (-1.5, 1.2), (1.7, .9))]; sun(); cam()
if __name__ == '__main__':
    os.makedirs('build/world', exist_ok=True)
    for n in map(int, sys.argv[1:]):
        t = time.time(); reset(); globals()['s%02d' % n](); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .96, .93, 1); bg.inputs[1].default_value = .10 if n == 15 else .52
        S.render.engine = 'CYCLES'; C = S.cycles; C.samples = 24; C.use_adaptive_sampling = True; C.adaptive_threshold = .04; C.use_denoising = True; C.max_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; S.view_settings.view_transform = 'Standard'
        S.render.resolution_x, S.render.resolution_y = 594, 1056; S.render.filepath = os.path.abspath('build/world/%02d.png' % n); bpy.ops.render.render(write_still=True); print('FRAME', n, round(time.time() - t, 1), flush=True)
