"""objects.py JOB [JOB ...] -> build/3d/o_JOB/NNNN.png: every 3D object of the film on its own, seen from many angles, so the film can turn it freely.
Turning objects use the angles in ANG; loops have 96 frames for a full tumble. 230 px = one unit."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from world import *
import world as WD
ANG = [*range(-62, -30, 4), *[-30 + 1.5 * i for i in range(41)], *range(34, 63, 4)]
NEED = dict(burst=(-28, 62), tile=(-18, 62), ain=(-36, 62), bubble=(2, 54), card=(-62, 26), three=(-62, 18), word=(-10, 62), q=(-52, 28))   # the angles the film really uses
PPU = 230; COL = dict(top='ink', topw='white', cone='blue', conew='white', conet='clay', ber='ink', berb='blue', bert='clay')
def make(j):   # -> (w, h) in units, centre height, animated empty or None, kind
    p = empty('root')
    if j == 'hero': lathe('b', capsule(1.3, 0, -90, 90, 96), M['yell'], par=p); return 2.8, 2.8, 0, p, 'still'
    if j.startswith('body_'): lathe('b', capsule(.8, 0, -90, 90, 72), M[j[5:]], par=p); return 1.8, 1.8, 0, p, 'still'
    if j.startswith('hat_'): k = j[4:]; hat(0, 0, 0, 1, 0 if k.startswith('top') else 2 if k.startswith('cone') else 1, COL[k], p); return 1.8, 1.6, .55, p, 'still'
    if j == 'burst': burst(0, 0, 0, 3.1).parent = p; return 3.5, 3.5, 0, p, 'turn'
    if j == 'tile': tile('openai', 0, 0, 0, 2.4, 'white', 'ink').parent = p; return 3.0, 2.8, 0, p, 'turn'
    if j == 'ain': word3('ع', FB, 1.9, 0, 0, 0, 'white', .24).parent = p; return 2.4, 3.2, 0, p, 'turn'
    if j == 'bubble': bubble(0, 0, 0, 3.7, 2.4, 'white', -1, .5).parent = p; return 4.1, 3.5, -.2, p, 'turn'
    if j == 'card': card(0, 0, 0, 1.2, 0, 0).parent = p; return 2.9, 3.7, 0, p, 'turn'
    if j == 'three': word3('3', FB, 2.0, 0, 0, 0, 'blue', .4).parent = p; return 2.6, 3.2, 0, p, 'turn'
    if j == 'q':
        L = letters('؟', FB, 1.7); L.sort(key=lambda c: -(max(q[1] for q in c) - min(q[1] for q in c))); print('DOT', sum(q[1] for q in L[1]) / len(L[1]), flush=True); o = plate('q', L[:1], M['white'], .2, .05, p); return 2.2, 3.4, 0, p, 'turn'
    if j == 'word': M['chrome'] = mat('chrome', 'F4F6FF', .10, 1, 0); word3('وإبداع', FT, 4.1, 0, 0, 0, 'chrome', .22).parent = p; return 4.6, 2.6, 0, p, 'turn'
    if j.startswith('cube_'): box(0, 0, -.5, 1, 1, 1, j[5:], .09, p); return 1.9, 1.9, 0, p, 'loop'
    if j.startswith('ring_'): r, t = (.72, .3) if j == 'ring_blue' else (.6, .22); ring(0, 0, 0, r, j[5:], 78, 0, t).parent = p; return 2.3, 2.3, 0, p, 'loop'
    if j == 'cyl': cyl(0, 0, -.55, .62, 1.1, 'white', par=p); return 1.4, 1.5, 0, p, 'still'
    if j == 'cone': lathe('c', [(.0001, 0), (.42, 0), (.0001, .95)], M['sky'], par=p); return 1.0, 1.3, .45, p, 'still'
    if j == 'pad': box(0, 0, 0, 2.2, 2.0, .7, 'white', .16, p); cyl(0, 0, .7, .5, .1, 'ink', .04, p); return 2.6, 1.5, .45, p, 'still'
    if j == 'stick': tube('stick', [(0, 0, 0), (0, 0, 1.25)], .1, M['ink'], p); k = lathe('k', capsule(.38, 0, -90, 90, 36), M['lime'], par=p); k.location = (0, 0, 1.45); return 1.0, 2.1, .85, p, 'still'
    if j.startswith('step'): h = 1.35 * int(j[4:]); box(0, 0, 0, 3.4, 2.4, h, 'blue', .08, p); return 3.7, h + .6, h / 2, p, 'still'
if __name__ == '__main__':
    ONLY = [int(x) for x in os.environ.get('ONLY', '').split(',') if x]
    for j in sys.argv[1:]:
        reset(); w, h, z, p, kind = make(j); d = 'build/3d/o_' + j; os.makedirs(d, exist_ok=True); S = WD.S; t0 = time.time()
        c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'VERTICAL'; c.ortho_scale = h; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); e = R(7); o.location = (0, -14 * math.cos(e), z + 14 * math.sin(e)); o.rotation_euler = (R(90) - e, 0, 0); S.camera = o
        sun(); wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; bg = next(x for x in wd.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .96, .93, 1); bg.inputs[1].default_value = .6
        if j == 'word':   # chrome only looks like chrome when it has something to reflect: bright and deep-blue bands
            N, K = wd.node_tree.nodes, wd.node_tree.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); mp = N.new('ShaderNodeMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = .5; mp.inputs[2].default_value = .5; r_ = N.new('ShaderNodeValToRGB'); cr = r_.color_ramp
            for q_, c_ in ((.0, '0A1470'), (.38, '1C2FC0'), (.47, 'FFFFFF'), (.56, 'E8ECFF'), (.62, '16209A'), (.74, '8EA0FF'), (.86, 'FFFFFF')): e_ = cr.elements.new(q_) if q_ else cr.elements[0]; e_.color = lin(c_)
            cr.elements[-1].color = lin('D4FF2E'); K.new(tc.outputs['Generated'], sx.inputs[0]); K.new(sx.outputs[2], mp.inputs[0]); K.new(mp.outputs[0], r_.inputs[0]); K.new(r_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
        S.render.engine = 'CYCLES'; C = S.cycles; C.samples = 14; C.use_adaptive_sampling = True; C.adaptive_threshold = .1; C.use_denoising = True; C.max_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; S.view_settings.view_transform = 'Standard'
        S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.compression = 20; S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = round(w * PPU), round(h * PPU)
        for i in range(0, {'still': 1, 'turn': len(ANG), 'loop': 96}[kind], 2 if kind == 'loop' else 1):
            f = os.path.abspath('%s/%04d.png' % (d, i))
            if ONLY and i not in ONLY: continue
            if os.path.exists(f) or kind == 'turn' and not NEED[j][0] - 2 <= ANG[i] <= NEED[j][1] + 2: continue
            if kind == 'turn': p.rotation_euler = (0, 0, R(ANG[i]))
            if kind == 'loop': a = 2 * math.pi * i / 96; p.rotation_euler = (R(18) * math.sin(a), R(14) * math.cos(a), a if 'cube' not in j else a / 4)
            S.render.filepath = f[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4] + '.part.png', f)
        print('JOB', j, round(time.time() - t0, 1), flush=True)
