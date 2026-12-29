"""world.py N [N ...] -> build/world/NN.png: the 3D part of every shot, on a transparent ground. One hero (a little yellow ball with eyes) lives in all of them."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); from kit3d import *
import kit3d, re
os.chdir(os.path.join(HERE, '..'))
FB, FT = 'fonts/private/GraphikArabic-Bold.otf', 'fonts/private/ThmanyahSerifDisplay-Bold.otf'
HEX = dict(blue='2340FF', lime='C8F51E', sky='8EA0FF', clay='E0683F', yell='FFBE12', ink='17171C', white='FBFBF7', grey='BDBDBA', dark='8A8A88')
M = {}
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = kit3d.S = bpy.context.scene; M.clear()
    for k, h in HEX.items(): M[k] = mat(k, h, .5, 0, .15)
    M['eye'] = mat('eye', HEX['ink'], .15, 0, 1)
def floor():   # invisible ground: only the shadows that fall on it are kept, so any flat colour can go behind
    bpy.ops.mesh.primitive_plane_add(size=60); o = bpy.context.object; o.data.materials.append(mat('fl', 'FFFFFF', .9, 0, 0)); o.is_shadow_catcher = True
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
def bubble(x, y, z, w, h, k, side=1, d=.3, rx=0, rz=0):
    p = empty('bub', (x, y, z)); r = min(w, h) * .32; b = rrect(0, 0, w, h, r, 14); plate('bub', [b], M[k], d / 2, .06, p); q = h * .26; plate('tail', [[(side * w * .16, -h / 2 + .12), (side * w * .36, -h / 2 + .12), (side * w * .36, -h / 2 - q)]], M[k], d / 2 - .02, .04, p); p.rotation_euler = (R(rx), 0, R(rz)); return p
def cloud(x, y, z, s, k='white'):
    for a, b, c, r in ((-1.05, 0, -.05, .55), (-.4, -.1, .3, .75), (.45, 0, .35, .85), (1.15, 0, 0, .6), (.1, -.15, -.15, .75), (.7, -.2, -.15, .6), (-.7, -.2, -.15, .55)): o = lathe('cl', capsule(r * s, 0, -90, 90, 40), M[k]); o.location = (x + a * s, y + b * s, z + c * s)
def arch(x, y, z, w, h, d, k, t=.42): r = w / 2; P = [(-r, 0)] + [(-r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi * i / 32 for i in range(33))] + [(r, 0), (r - t, 0)] + [((r - t) * math.cos(a), h - r + (r - t) * math.sin(a)) for a in (math.pi * i / 32 for i in range(33))] + [(-r + t, 0)]; o = plate('arch', [P], M[k], d / 2, .04, None, y); o.location = (x, y, z); return o
def hat(x, y, z, s, kind, k='blue', par=None):
    p = empty('h', (x, y, z), par); p.scale = (s, s, s)
    if kind == 0: lathe('brim', rbox(.8, 0, .08, .03), M[k], par=p); lathe('top', rbox(.5, .05, .75, .06), M[k], par=p); lathe('band', [(.505, .1), (.515, .12), (.515, .26), (.505, .28)], M['white'], par=p)
    if kind == 1: q = lathe('beret', capsule(.72, 0, -90, 90, 30), M[k], par=p); q.scale = (1, 1, .34); q.location = (.1, 0, .2); lathe('st', rbox(.05, .4, .6, .02), M[k], par=p).location = (.1, 0, 0)
    if kind == 2: lathe('cone', [(.0001, 0), (.5, 0), (.0001, 1.15)], M[k], par=p); q = lathe('pom', capsule(.13, 0, -90, 90, 16), M['white'], par=p); q.location = (0, 0, 1.15)
    return p
def ring(x, y, z, r, k, rx=60, rz=20, t=.16): o = tube('ring', [(r * math.cos(a), r * math.sin(a), 0) for a in (2 * math.pi * i / 64 for i in range(64))], t, M[k], None, True); o.location = (x, y, z); o.rotation_euler = (R(rx), 0, R(rz)); return o
def cube(x, y, z, s, k, rx=12, rz=30): o = box(0, 0, -s / 2, s, s, s, k, s * .09); o.location = (x, y, z); o.rotation_euler = (R(rx), R(8), R(rz)); return o
def word3(text, f, w, x, y, z, k, ext=.2, rz=0, d=0, drop=0): L = letters(text, f, w, d); L = sorted(L, key=lambda c: -(max(p[0] for p in c) - min(p[0] for p in c))); L = L[:len(L) - drop]; o = plate('w', L, M[k], ext, .04, None, y); o.location = (x, y, z); o.rotation_euler = (R(90), 0, R(rz)); return o
def card(x, y, z, s, rot=0, rz=18, k='lime'):
    p = empty('card', (x, y, z)); p.scale = (s, s, s); p.rotation_euler = (0, R(rot), R(rz)); plate('c', [rrect(0, 0, 2.1, 2.75, .16)], M[k], .07, .05, p); plate('s', [rrect(.45, .72, .72, .72, .12)], M['blue'], .08, .04, p, -.09)
    for w, zz in ((1.5, -.35), (1.0, -.72)): plate('l', [rrect(.81 - w / 2, zz, w, .14, .06)], M['ink'], .03, .01, p, -.11)
    return p
def burst(x, y, z, size, rz=0, d=.2): o = logo('claude', size, 0, 0, 0, 'clay'); o.data.extrude = d; o.data.bevel_depth = .05; o.data.bevel_resolution = 5; o.data.offset = -.02; o.location = (x, y, z); o.rotation_euler = (R(90), 0, R(rz)); return o

def s01(): ball(0, 0, 1.5, 1.25, (0, 6), sq=.95, wide=1.1)
def s02():
    for i in range(1, 4): box(1.1 + .75 * i, .8 + .2 * i, 0, 3.4, 2.4, 1.35 * i, 'blue', .08)
    ball(-1.45, -.5, .55, .55, (32, 34), sq=.95)
def s03(): word3('ع', FB, 1.9, .55, .3, 1.75, 'white', .24, -22); ball(-1.25, -.7, .68, .68, (34, 18))
def s04(): ball(0, 0, 2.62, .72, (22, 0), rot=12, wide=1.1)
def s05():
    for x, y, r, k, h, hk, l in ((-1.55, 1.6, .75, 'sky', 0, 'ink', 8), (0, 2.0, .85, 'clay', 2, 'blue', 0), (1.55, 1.6, .75, 'white', 1, 'ink', -8), (-1.75, .1, .55, 'blue', 2, 'white', 12), (1.7, .1, .6, 'ink', 0, 'clay', -12), (-.75, .5, .6, 'white', 0, 'blue', 4), (.85, .5, .58, 'sky', 1, 'clay', -4)):
        z = r * (2.1 if y > 1.2 else 1); ball(x, y, z, r, (l, 4), k=k if k != 'ink' else 'dark'); hat(x, y, z + r * .8, r * .85, h, hk); y > 1.2 and cyl(x, y, 0, r * .9, r * 1.1, 'white', .05)
    ball(0, -1.4, .5, .5, (0, 24), sq=.93)
def s06(): ball(0, 0, 2.2, .62, (0, 4), wide=1.25); cube(-1.6, 0, 3.2, .5, 'lime'); ring(1.6, 0, 3.0, .3, 'sky', t=.12); word3('ع', FB, .55, 1.55, 0, 1.3, 'white', .1, -20); card(-1.5, 0, 1.2, .3, 20); hat(.1, 0, 3.75, .5, 2, 'clay'); hat(0, 0, .55, .5, 0, 'white')
def s07(): bubble(0, .1, 2.1, 3.7, 2.4, 'white', -1, .5, rz=14); [ball(x, -.55, 2.1, .3, eyes=0, k=k) for x, k in ((-1.05, 'blue'), (1.0, 'clay'))]; ball(0, -.7, 2.42, .46, (0, 4))
def s08(): tile('openai', 0, 0, 1.3, 2.4, 'white', 'ink', -16); ball(.2, 0, 3.02, .56, (0, -14), sq=.86)
def s09(): ball(0, 0, 1.6, 1.3, (-14, -8), wide=1.15)
def s10(): p = plate('page', [rrect(0, 0, 2.9, 3.5, .16)], M['white'], .05, .04, None, .3); p.location = (.15, .3, 1.85); [box(1.4 - q / 2, .22, 3.15 - i * .33, q, .04, .12, 'blue' if i in (0, 5) else 'sky', .02) for i, q in enumerate((1.2, 2.1, 1.8, 2.2, 1.5, 1.0, 1.7, 1.4, 1.6))]; ball(-1.25, -.6, .62, .62, (30, 26))
def s11(): burst(0, 0, 1.75, 3.1, 14); ball(.0, 0, 3.75, .55, (0, -16), sq=1.08)
def s12(): ring(-1.2, .4, 1.15, .72, 'blue', 78, 24, .3); cube(1.35, .5, .72, 1.1, 'clay', 0, 28); cyl(.05, .3, 0, .62, 1.1, 'white'); ball(.05, .3, 1.75, .64, (0, 2)); lathe('cone', [(.0001, 0), (.42, 0), (.0001, .95)], M['sky'], par=empty('c', (1.35, .5, 1.28)))
def s13(): ball(0, 0, 3.32, .5, (20, -8), wide=1.15, rot=20)
def s14(): M['chrome'] = mat('chrome', 'AEBBFF', .12, 1, 0); word3('وإبداع', FT, 4.1, 0, 0, 1.6, 'chrome', .22, -10); ball(-.35, .0, 3.2, .55, (0, -14), sq=1.06)
def s15(): L = letters('؟', FB, 1.7); L.sort(key=lambda c: -(max(p[1] for p in c) - min(p[1] for p in c))); dz = sum(p[1] for p in L[1]) / len(L[1]); o = plate('q', L[:1], M['white'], .2, .05); o.location = (0, 0, 2.1); o.rotation_euler = (R(90), 0, R(16)); ball(.1, -.1, 2.1 + dz, .42, (0, 22))
def s16(): ball(0, 0, 1.75, .74, (0, 4), wide=1.1)
def s17(): ball(0, 0, 1.05, 1.05, (0, 4)); hat(.12, 0, 1.85, 1.15, 1, 'clay').rotation_euler = (0, R(12), 0)
def s18(): box(.85, -.1, 0, 2.2, 2.0, .7, 'white', .16); cyl(.85, -.1, .7, .5, .1, 'ink', .04); tube('stick', [(.85, -.1, .75), (.5, -.1, 1.95)], .1, M['ink']); lathe('k', capsule(.38, 0, -90, 90, 36), M['lime']).location = (.45, -.1, 2.15); ball(-1.4, -.1, 1.75, .6, (24, 0), rot=-14)
def s19(): ball(-.9, 0, 1.12, .42, (20, 20))
def s20(): burst(.25, .2, 1.9, 3.0, -12); ball(-1.2, -.7, .62, .62, (30, 22), wide=1.1)
def s21(): ball(0, 0, .85, .85, (0, 6), k='grey', sq=.93, wide=1.25)
def s22(): word3('3', FB, 2.0, 0, 0, 1.45, 'blue', .4, 16); ball(0, 0, 3.42, .55, (0, -6), wide=1.1); cube(-1.75, -.5, .5, .75, 'white', 0, 24); cube(1.75, -.4, .42, .65, 'clay', 0, 40); ring(1.75, .8, 2.1, .36, 'white', 70, 20, .14); cube(-1.7, .8, 2.3, .5, 'sky')
def s23(): ball(0, 0, 1.6, 1.45, (0, 10), wide=1.25)
def s24(): ball(-1.5, 0, 3.02, .42, (22, -14))
def s25(): card(.2, .2, 1.75, 1.2, 0, 18); ball(-1.2, -.7, .62, .62, (28, 24)); ring(1.8, .6, .5, .36, 'sky', 78, 20, .16)
def s26(): ball(1.35, 0, 2.95, .55, (-14, -18), sq=1.1)
def s27(): card(.75, -1.5, 1.15, .82, -14, 20); ball(-.3, .3, 2.55, 1.1, (10, -4), wide=1.2, rot=-8)
if __name__ == '__main__':
    os.makedirs('build/world', exist_ok=True)
    for n in map(int, sys.argv[1:]):
        t = time.time(); reset(); floor(); globals()['s%02d' % n](); sun(); cam(); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .96, .93, 1); bg.inputs[1].default_value = .6
        S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.engine = 'CYCLES'; C = S.cycles; C.samples = 24; C.use_adaptive_sampling = True; C.adaptive_threshold = .04; C.use_denoising = True; C.max_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; S.view_settings.view_transform = 'Standard'
        S.render.resolution_x, S.render.resolution_y = 594, 1056; S.render.filepath = os.path.abspath('build/world/%02d.png' % n); bpy.ops.render.render(write_still=True); print('FRAME', n, round(time.time() - t, 1), flush=True)
