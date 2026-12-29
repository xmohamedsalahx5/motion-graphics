"""objects.py JOB [frames,...] -> the 3D objects of the film. Without frames: a still for the storyboard."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')); from kit3d import *
J = sys.argv[1]; R = math.radians; FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'private', ''); smp, bnc = 24, 4; root = empty('root')
if J in ('bulb', 'bulboff'):
    stage(620, 760, 3.7, 0, 6); g = LIME if J == 'bulb' else mat('off', '4A5BD8', .3); q = [(.0001, 1.45)] + [(.95 * math.sin(a), .5 + .95 * math.cos(a)) for a in (R(130) * i / 40 for i in range(1, 41))]
    e = q[-1]; q += [(e[0] + (.40 - e[0]) * u ** .7, e[1] + (-.62 - e[1]) * u) for u in (i / 10 for i in range(1, 11))]; lathe('glass', q[::-1], g, par=root)
    lathe('base', rbox(.44, -1.22, -.58, .06), STEEL, par=root); [lathe('thread', [(.44, z - .05), (.49, z - .02), (.49, z + .02), (.44, z + .05)], STEEL, par=root) for z in (-.74, -.9, -1.06)]; lathe('tip', rbox(.24, -1.42, -1.2, .08), INK, par=root); root.rotation_euler = (R(8), R(14), 0)
elif J == 'bubble':
    stage(760, 640, 2.9, 0, 8, 160); b = rrect(0, .12, 2.7, 1.75, .62); plate('b', [b], PAPER, .16, .12, root); plate('tail', [[(-.95, -.55), (-.35, -.62), (-1.12, -1.18)]], PAPER, .12, .10, root)
    for k, m in ((-1, BLUE), (0, LIME), (1, TERRA)): o = lathe('dot', capsule(.21, 0, -90, 90, 32), m, par=root); o.location = (k * .62, -.30, .12 + (.16 if k == 0 else 0))
    root.rotation_euler = (R(4), 0, R(20))
elif J == 'star':
    stage(720, 720, 3.0, 0, 6, 160)
    for i in range(12): a = 2 * math.pi * i / 12 + .1; L = (1.28, 1.12)[i % 2]; w = .115; c, s = math.cos(a), math.sin(a); P = rrect(L / 2, 0, L, w * 2, .07, 5); plate('ray%d' % i, [[(x * c - z * s, x * s + z * c) for x, z in P]], TERRA, .13, .05, root)
    plate('hub', [circle(0, 0, .34)], TERRA, .15, .05, root); root.rotation_euler = (R(6), 0, R(-24))
elif J == 'card':
    stage(620, 760, 3.4, 0, 6, 160); plate('c', [rrect(0, 0, 2.1, 2.75, .16)], LIME, .06, .05, root); plate('s', [rrect(.45, .72, .72, .72, .12)], BLUE, .10, .04, root, -.08)
    for w, z in ((1.5, -.35), (1.0, -.72)): plate('l', [rrect(.98 - .17 - w / 2, z, w, .13, .06)], INK, .03, .01, root, -.10)
    root.rotation_euler = (R(4), R(-5), R(26))
elif J == 'clock':
    stage(760, 760, 3.2, 0, 6, 160); plate('rim', [circle(0, 0, 1.35)], LIME, .20, .10, root); plate('face', [circle(0, 0, 1.12)], PAPER, .06, .03, root, -.24)
    for i in range(12): a = R(30 * i); r = .92; plate('t', [circle(r * math.cos(a), r * math.sin(a), .075 if i % 3 == 0 else .04, 24)], INK, .03, .005, root, -.32)
    plate('h', [rrect(.29, 0, .72, .13, .06)], BLUE, .03, .02, root, -.36); plate('m', [rrect(0, .36, .11, .92, .05)], INK, .03, .02, root, -.42); plate('pin', [circle(0, 0, .11)], TERRA, .05, .02, root, -.46); root.rotation_euler = (R(4), 0, R(24))
elif J == 'lock':
    stage(620, 760, 3.5, .2, 6, 160); plate('b', [rrect(0, -.45, 1.9, 1.5, .30)], LIME, .26, .14, root); plate('k', [circle(0, -.36, .19)], INK, .03, .01, root, -.42); plate('k2', [rrect(0, -.66, .16, .5, .06)], INK, .03, .01, root, -.42)
    A = [(.56 * math.cos(a), 0, .85 + .56 * math.sin(a)) for a in (math.pi * i / 40 for i in range(41))]; tube('s', [(.56, 0, .1)] + A + [(-.56, 0, .1)], .13, STEEL, root); root.rotation_euler = (R(4), 0, R(22))
elif J == 'chrome':
    stage(1080, 620, 1.9, 0, 5, 420); plate('w', letters('وإبـداع', FP + 'ThmanyahSerifDisplay-Black.otf', 3.0, 110), mat('chrome', 'F2F4FF', .16, 1., 0), .16, .035, root); root.rotation_euler = (R(4), 0, R(-16)); smp, bnc = 48, 10
elif J == 'three':
    stage(620, 760, 3.0, 0, 6, 160); plate('w', letters('3', FP + 'GraphikArabic-Bold.otf', 1.55), LIME, .26, .07, root); root.rotation_euler = (R(4), 0, R(24))
elif J == 'ain':
    stage(520, 720, 3.0, 0, 6, 160); plate('w', letters('ع', FP + 'GraphikArabic-Bold.otf', 1.5), PAPER, .22, .06, root); root.rotation_euler = (R(4), 0, R(-24))
render(J, [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0], smp, bnc)
