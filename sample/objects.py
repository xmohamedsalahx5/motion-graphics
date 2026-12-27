"""objects.py JOB [first last] -> renders the 3D objects of the sample with Blender's own engine (pip package "bpy"), as PNG with alpha.
JOB: mic | play | pen | cube | ring | ball | pill.  Frames that already exist are kept, so a stopped render can go on.  --still N,N: only those frames."""
import bpy, math, sys, os, time
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', '3d')
JOB = sys.argv[1]; FPS = 60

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
def stage(w, h, scale, z, elev):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale * max(w, h) / h; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); e = math.radians(elev); o.location = (0, -12 * math.cos(e), z + 12 * math.sin(e))
    o.rotation_euler = (Vector((0, 0, z)) - o.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x, S.render.resolution_y = w, h
    light((-4.5, -4.5, z + 4), 520, 2.6, (0, 0, z)); light((5, -3, z + 1.5), 170, 3.5, (0, 0, z)); light((2.5, 5, z + 4), 110 if JOB == 'play' else 420, 2.5, (0, 0, z))
def key(o, path, idx, fn, n):
    for f in range(-1, n + 1): v = getattr(o, path); v[idx] = fn(f / FPS); o.keyframe_insert(path, index=idx, frame=f)

out = lambda x, p=4: 1 - (1 - min(max(x, 0), 1)) ** p
inn = lambda x, p=3: min(max(x, 0), 1) ** p
def ring_down(t, amp, freq, tau): return 0 if t < 0 else amp * math.sin(2 * math.pi * freq * t) * math.exp(-t / tau)
R = math.radians
if JOB == 'mic':          # frame 0 = film time 0. Lands at 0.45, jumps at 2.05
    N = 142; stage(720, 960, 3.2, 1.35, 10); root = empty('root')
    lathe('base', rbox(.78, 0, .17, .07), PAPER, par=root); lathe('band', rbox(.60, .15, .215, .03), LIME, par=root)
    tube('stem', [(0, 0, .15), (0, 0, .96)], .085, STEEL, root)
    A = [(.68 * math.cos(a), 0, 1.62 + .68 * math.sin(a)) for a in (math.pi + math.pi * i / 40 for i in range(41))]
    tube('yoke', [(-.68, 0, 1.95)] + A + [(.68, 0, 1.95)], .062, STEEL, root)
    H = empty('head', (0, 0, 1.92), root)
    lathe('body', capsule(.5, .28, -90, 0, 16), INK, par=H)
    lathe('collar', [(.49, -.06), (.535, -.05), (.545, 0), (.545, .05), (.535, .1), (.49, .11)], LIME, par=H)
    lathe('core', [(r * .93, z) for r, z in capsule(.5, .28, 0.01, 90, 16)], INK, par=H)
    lathe('grille', [(.5, .08), (.5, .14), (.5, .20), (.5, .26)] + capsule(.5, .28, 3, 90, 13), STEEL, seg=44, wire=.026, par=H)
    for s in (-1, 1): tube('knob', [(s * .5, 0, 0), (s * .80, 0, 0)], .125, LIME if s < 0 else LIME, H)
    key(root, 'rotation_euler', 2, lambda t: R(-150 + 172 * out(t / .95, 3) - 14 * min(t, 2.05) / 2.05 + 300 * inn((t - 2.0) / .4, 2)), N)
    key(H, 'rotation_euler', 0, lambda t: R(12 + ring_down(t - .45, 26, 2.6, .22) + 9 * math.sin(max(0, t - .95) * 3.1) * out((t - .95) / .4)), N)
elif JOB == 'play':       # frame 0 = film time 2.30
    N = 163; stage(860, 860, 3.0, 0, 6); root = empty('root'); r, L = .30, 1.02; P = []
    for k in range(3):    # rounded triangle, pointing right
        a = 2 * math.pi * k / 3; c = (L * math.cos(a), L * math.sin(a))
        for i in range(17): b = a - math.pi / 3 + 2 * math.pi / 3 * i / 16; P.append((c[0] + r * math.cos(b), c[1] + r * math.sin(b), 0))
    c = bpy.data.curves.new('tri', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .20; c.bevel_depth = .17; c.bevel_resolution = 10; s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
    for p, q in zip(s.points, P): p.co = (*q, 1)
    o = bpy.data.objects.new('tri', c); S.collection.objects.link(o); c.materials.append(BLUE); o.rotation_euler = (R(90), 0, 0); o.location = (-.12, 0, 0); o.parent = root
    key(root, 'rotation_euler', 2, lambda t: R(-385 + 360 * out(t / 1.0, 3) + 44 * (.5 - .5 * math.cos(math.pi * min(max((t - .5) / 2.2, 0), 1)))), N)
    key(root, 'rotation_euler', 0, lambda t: R(-10 + 22 * out(t / 1.1, 3) - ring_down(t - .7, 7, 1.5, .4)), N)
elif JOB == 'pen':        # nib with its tip at the origin, swinging gently; 1.6 s loop. Tip = pixel (180, 368) of 360x420
    N = 96; stage(360, 420, 3.2, 1.2, 0); root = empty('root'); bz = lambda a, b, c, d, u: tuple((1 - u) ** 3 * a[k] + 3 * (1 - u) ** 2 * u * b[k] + 3 * (1 - u) * u * u * c[k] + u ** 3 * d[k] for k in (0, 1))
    side = [bz((.05, .06), (.18, .45), (.62, .75), (.62, 1.25), i / 24) for i in range(25)] + [bz((.62, 1.25), (.62, 1.55), (.46, 1.75), (.42, 1.98), i / 12) for i in range(1, 13)]
    def plate(name, P, m, ext, bev, y=0):
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 6; c.offset = -bev; q = c.splines.new('POLY'); q.points.add(len(P) - 1); q.use_cyclic_u = True
        for a, b in zip(q.points, P): a.co = (*b, 0, 1)
        o = bpy.data.objects.new(name, c); S.collection.objects.link(o); c.materials.append(m); o.rotation_euler = (R(90), 0, 0); o.location = (0, y, 0); o.parent = root
    circ = lambda x, z, r: [(x + r * math.cos(2 * math.pi * i / 40), z + r * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    plate('nib', side + [(-x, z) for x, z in side[::-1]], PAPER, .10, .05)
    plate('hole', circ(0, 1.2, .13), INK, .165, .004); plate('slit', [(.014, .22), (.014, 1.2), (-.014, 1.2), (-.014, .22)], INK, .160, .001)
    plate('cap', [(.58, 1.92), (.58, 2.34), (-.58, 2.34), (-.58, 1.92)], LIME, .20, .08)
    key(root, 'rotation_euler', 2, lambda t: R(24 * math.sin(2 * math.pi * t / 1.6)), N)
else:                     # small tumbling loops, 1.6 s, seamless because of the object's symmetry
    N = 96; stage(300, 300, 2.7, 0, 18); root = empty('root')
    if JOB == 'cube':
        bpy.ops.mesh.primitive_cube_add(size=1.35); o = bpy.context.object; b = o.modifiers.new('b', 'BEVEL'); b.width = .2; b.segments = 8; o.data.materials.append(TERRA); smooth(o); o.parent = root; root.rotation_euler = (R(28), R(18), 0); key(o, 'rotation_euler', 2, lambda t: R(90) * t / 1.6, N)
    if JOB == 'ring':
        o = tube('ring', [(.62 * math.cos(a), .62 * math.sin(a), 0) for a in (2 * math.pi * i / 96 for i in range(96))], .235, SKY, root, True); root.rotation_euler = (R(20), R(25), 0); key(o, 'rotation_euler', 0, lambda t: R(60 + 180 * t / 1.6), N)
    if JOB == 'ball': N = 1; lathe('ball', capsule(.85, 0, -90, 90, 48), INK, par=root)
    if JOB == 'pill': o = lathe('pill', capsule(.38, .5, -90, 90, 48), TERRA, par=root); root.rotation_euler = (0, R(30), 0); key(o, 'rotation_euler', 0, lambda t: R(180 * t / 1.6), N)

w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.86, .9, 1, 1); bg.inputs[1].default_value = .55
S.render.engine = 'CYCLES'; C = S.cycles; C.samples = 20; C.use_adaptive_sampling = True; C.adaptive_threshold = .05; C.use_denoising = True; C.max_bounces = 4; C.caustics_reflective = C.caustics_refractive = False
S.render.film_transparent = True; S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.fps = FPS; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.compression = 20
a = sys.argv[2:]; os.makedirs(os.path.join(OUT, JOB), exist_ok=True)
F = [int(x) for x in a[1].split(',')] if a[:1] == ['--still'] else range(int(a[0]) if a else 0, min(N, int(a[1])) if a else N)
for f in F:
    p = os.path.abspath(os.path.join(OUT, JOB, '%04d.png' % f))
    if os.path.exists(p) and a[:1] != ['--still']: continue
    t = time.time(); S.frame_set(f); S.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '.part.png', p); print('FRAME', JOB, f, round(time.time() - t, 1), flush=True)
