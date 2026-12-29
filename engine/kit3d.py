"""kit3d.py -> Blender helpers shared by every film: materials, lathe, tubes, plates, words, stage, renderer."""
import bpy, math, sys, os, time
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', '3d')
FPS = 60

def lin(h): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def mat(name, h, rough=.32, metal=0., coat=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, v in (('Base Color', lin(h)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .12)): b.inputs[k].default_value = v
    return m
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
INK, PAPER, BLUE, LIME, TERRA, SKY = (mat(*a) for a in (('ink', '17171C', .35), ('paper', 'F1F1EC', .38), ('blue', '1E3BFF', .25), ('lime', 'C8F51E', .32), ('terra', 'E0683F', .32), ('sky', '8EA0FF', .3)))
STEEL = mat('steel', 'C9CBD6', .28, 1., 0)

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def lathe(name, prof, m, seg=96, wire=0, par=None):
    v, f = [], []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg; f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m); smooth(o)
    if wire: w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = wire; w.use_even_offset = False
    if par: o.parent = par
    return o
def rbox(r, z0, z1, b, n=8):   # profile of a rounded disc
    q = [(0.0001, z0)] + [(r - b + b * math.sin(a), z0 + b - b * math.cos(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    return q + [(r - b + b * math.cos(a), z1 - b + b * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))] + [(0.0001, z1)]
def capsule(r, h, a0, a1, n):   # part of a capsule outline; angle runs from the bottom pole (-90) to the top pole (90), straight side at 0
    q = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); q.append((max(r * math.cos(a), .0001), r * math.sin(a) + (h if a > 1e-6 else -h if a < -1e-6 else 0)))
    return q
def tube(name, pts, r, m, par=None, cyc=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc; s.use_smooth = True
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o); c.materials.append(m); o.parent = par; return o
def empty(name, loc=(0, 0, 0), par=None):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.location = loc; o.parent = par; return o

def light(loc, e, size, target=(0, 0, 1.2)):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = e; d.size = size; o = bpy.data.objects.new('a', d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def stage(w, h, scale, z, elev, back=260):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale * max(w, h) / h; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); e = math.radians(elev); o.location = (0, -12 * math.cos(e), z + 12 * math.sin(e))
    o.rotation_euler = (Vector((0, 0, z)) - o.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x, S.render.resolution_y = w, h
    light((-4.5, -4.5, z + 4), 520, 2.6, (0, 0, z)); light((5, -3, z + 1.5), 170, 3.5, (0, 0, z)); light((2.5, 5, z + 4), back, 2.5, (0, 0, z))
def key(o, path, idx, fn, n):
    for f in range(-1, n + 1): v = getattr(o, path); v[idx] = fn(f / FPS); o.keyframe_insert(path, index=idx, frame=f)

out = lambda x, p=4: 1 - (1 - min(max(x, 0), 1)) ** p
inn = lambda x, p=3: min(max(x, 0), 1) ** p
def ring_down(t, amp, freq, tau): return 0 if t < 0 else amp * math.sin(2 * math.pi * freq * t) * math.exp(-t / tau)
R = math.radians

def plate(name, polys, m, ext, bev, par=None, y=0):   # flat outlines (x, z) -> a thick bevelled piece facing the camera; inner outlines become holes
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 6; c.offset = -bev * .6
    for P in polys:
        s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for a, b in zip(s.points, P): a.co = (*b, 0, 1)
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o); c.materials.append(m); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, y, 0); o.parent = par; return o
def rrect(x, z, w, h, r, n=10): return [(x + sx * (w / 2 - r) + r * math.cos(a), z + sz * (h / 2 - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (math.radians(a0 + 90 * i / n) for i in range(n + 1))]
def circle(x, z, r, n=64): return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def letters(text, font, width, d=0):   # outlines of a word, centred, width in scene units; d = kashida in px at size 200
    import skia; from type_ar import Word; p = Word(text, font, 200, None).path(d); b = p.computeTightBounds(); k = width / b.width(); out = []; m = skia.PathMeasure(p, True); more = True
    while more:
        L = m.getLength(); n = max(12, int(L / 3)); q = [m.getPosTan(L * i / n)[0] for i in range(n)]; more = m.nextContour(); out.append([((v.x() - b.centerX()) * k, -(v.y() - b.centerY()) * k) for v in q])
    return out
def glass(h, rough=.03): m = mat('glass', h, rough, 0, 0); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.35; return m
def render(job, frames, samples=20, bounces=4):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.86, .9, 1, 1); bg.inputs[1].default_value = .55
    S.render.engine = 'CYCLES'; C = S.cycles; C.samples = samples; C.use_adaptive_sampling = True; C.adaptive_threshold = .05; C.use_denoising = True; C.max_bounces = bounces; C.caustics_reflective = C.caustics_refractive = False
    S.render.film_transparent = True; C.film_transparent_glass = True; S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.fps = FPS; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.compression = 20
    os.makedirs(os.path.join(OUT, job), exist_ok=True)
    for f in frames:
        p = os.path.abspath(os.path.join(OUT, job, '%04d.png' % f))
        if os.path.exists(p): continue
        t = time.time(); S.frame_set(f); S.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '.part.png', p); print('FRAME', job, f, round(time.time() - t, 1), flush=True)