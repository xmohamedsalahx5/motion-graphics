"""The collage film, 0:00 - 0:32.  film.py still t t t | render [from] | sound"""
import sample as A
from sample import *
DUR = 769 / 24; Lz = 1
# ---- faster shadows: one blurred silhouette per cut-out, kept small
@functools.lru_cache(400)
def _sh(uid, s): im = KEEP[uid]; w, h = im.width() // 4 + 1, im.height() // 4 + 1; p = int(s * 3) + 4; sf = skia.Surface(w + 2 * p, h + 2 * p); c = sf.getCanvas(); c.clear(0); c.translate(p, p); c.scale(.25, .25); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(ColorFilter=skia.ColorFilters.Blend(col((28, 16, 10)), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(s * 4, s * 4))); return sf.makeImageSnapshot(), p
KEEP = {}
def put(s, im, x, y, sc=1., rot=0., lift=10, op=1., pivot=None):
    im = sk(im) if isinstance(im, np.ndarray) else im; KEEP[im.uniqueID()] = im; w, h = im.width(), im.height(); c = s.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); px, py = pivot or (w / 2, h / 2); c.translate(-px, -py); LN = skia.SamplingOptions(skia.FilterMode.kLinear)
    if lift:
        a = math.radians(rot); dx, dy = lift * .7, lift * 1.25; X, Y = (dx * math.cos(a) + dy * math.sin(a)) / sc, (-dx * math.sin(a) + dy * math.cos(a)) / sc
        for g, o in ((1., .36), (.25, .32)): q, p = _sh(im.uniqueID(), max(.4, round((lift * .8 * g / sc + .8) / 4, 1))); c.save(); c.translate(X * g, Y * g); c.scale(4, 4); c.drawImage(q, -p, -p, LN, skia.Paint(Alphaf=o * op)); c.restore()
    c.drawImage(im, 0, 0, SO, skia.Paint(Alphaf=op)); c.restore()
Page.put = put
def seg2(p, a, b, s, tail=0, L=210, w=13, sag=14, nd=True):
    d = math.dist(a, b); ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; nx, ny = -uy, ux; c = p.c
    if s <= 0 or tail >= d: return
    c.save(); R = 4000; q = skia.Path(); q.moveTo(a[0] + nx * R, a[1] + ny * R); q.lineTo(b[0] + nx * R, b[1] + ny * R); q.lineTo(b[0] - nx * R, b[1] - ny * R); q.lineTo(a[0] - nx * R, a[1] - ny * R); q.close(); c.clipPath(q, True); e = min(d, s - L * .9); f0 = max(0, tail) / d
    if e > tail + 2:
        k = sag * (1 - .6 * ramp(s, d, d + L)) * e / d; F = np.linspace(f0 * d / e, 1, 5); p.thread([(a[0] + ux * e * f + nx * k * math.sin(f * math.pi), a[1] + uy * e * f + ny * k * math.sin(f * math.pi) + k * .5 * math.sin(f * math.pi)) for f in F], w, lift=6)
    if nd and s < d + L: p.needle(a[0] + ux * s, a[1] + uy * s, math.degrees(math.atan2(uy, ux)), L, 15, 10)
    c.restore()
# ---- cut-outs
GAL, NAF, GLS, WAT = sk(cut(rgba('galen.png'), 14, 6, 51)), sk(cut(rgba('nafis.png'), 20, 8, 52)), sk(np.pad(rgba('glass.png'), ((40, 40), (40, 40), (0, 0)))), sk(rgba('watch.png'))
BLACK = (34, 29, 27); S_blk, S_bl3, S_mu3, S_re3 = sk(torn(1300, 1100, BLACK, 61, 8, 12)), sk(torn(1000, 1300, BLUE, 62, 8, 12)), sk(torn(1100, 700, MUST, 63, 8, 12)), sk(torn(1300, 560, RED, 64, 8, 12))
def paper_disc(r, colr, seed):
    n = 2 * r + 60; yy, xx = np.mgrid[:n, :n].astype('f4') - n / 2; d = np.hypot(xx, yy); a = np.clip(r - d + noise(n, n, 40, seed) * 5 + noise(n, n, 5, seed + 1) * 2, 0, 1); im = torn(n - 80, n - 80, colr, seed, sides=''); im = cv2.resize(im, (n, n)); im[..., 3] = a * 255; return sk(im)
D_red, D_blue, D_must = paper_disc(400, RED, 71), paper_disc(455, BLUE, 72), paper_disc(110, MUST, 73)
def rays_im():
    sf = skia.Surface(1500, 1500); c = sf.getCanvas(); c.clear(0); q = np.random.default_rng(5); c.translate(750, 750)
    for i in range(72): a = i * 5 + q.uniform(-1, 1); r0, r1 = 480, q.uniform(560, 735) if i % 2 else 560; c.save(); c.rotate(a); c.drawLine(r0, 0, r1, 0, skia.Paint(AntiAlias=True, StrokeWidth=5, Color=col((196, 134, 26)), StrokeCap=skia.Paint.kRound_Cap)); c.restore()
    return sf.makeImageSnapshot()
RAYS = rays_im()
def ghost_im(t, size):
    """the word you cannot quite see: tracing paper, only a dashed outline"""
    w = Word(t, DISPLAY, size, 700 if DISPLAY.endswith('MarkaziText.ttf') else None); b = w.path().computeTightBounds(); im = torn(int(b.width() + size * .8), int(b.height() + size * .62), (250, 247, 240), 81, edge=5, rough=5); im[..., 3] = (im[..., 3] * .8).astype('u1'); h, wd = im.shape[:2]; sf = skia.Surface(wd, h); k = sf.getCanvas(); k.clear(0); k.drawImage(sk(im), 0, 0); k.translate(wd / 2 - b.centerX(), h / 2 - b.centerY()); k.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(INK, .16))); k.drawPath(w.path(), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7.5, Color=col(INK), PathEffect=skia.DashPathEffect.Make([20, 9], 0))); return sf.makeImageSnapshot()
t_ = lambda s, z, b=WHITE, c=INK, sd=1: strip_im(s, z, b, c, 100 + sd)
X1, X2, X3, X4, X5 = t_('محدش شافها', 190, sd=1), t_('مش', 220, sd=2), t_('موجودة', 220, RED, WHITE, 3), t_('جالينوس', 250, RED, WHITE, 4), ghost_im('غير مرئية', 230)
X6, X7, X8, X9, X10, X11, X12 = t_('اليمين', 120, BLUE, WHITE, 6), t_('الشمال', 120, MUST, INK, 7), t_('؟', 330, MUST, INK, 8), t_('قرون طويلة', 190, sd=9), None, t_('علاء الدين', 140, sd=11), t_('ابن النفيس', 215, BLUE, WHITE, 12)
def stamp_im():
    w = Word('مقبول', DISPLAY, 190, None if not DISPLAY.endswith('MarkaziText.ttf') else 700); b = w.path().computeTightBounds(); W_, H_ = int(b.width() + 130), int(b.height() + 110); sf = skia.Surface(W_, H_); c = sf.getCanvas(); c.clear(0); P_ = lambda s: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=s, Color=col(WHITE)); c.drawRoundRect(skia.Rect.MakeLTRB(4, 4, W_ - 4, H_ - 4), 30, 30, skia.Paint(AntiAlias=True, Color=col(RED))); c.drawRoundRect(skia.Rect.MakeLTRB(12, 12, W_ - 12, H_ - 12), 26, 26, P_(.01)); c.drawRoundRect(skia.Rect.MakeLTRB(32, 32, W_ - 32, H_ - 32), 14, 14, P_(6)); c.translate(W_ / 2 - b.centerX(), H_ / 2 - b.centerY()); c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(WHITE))); a = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).copy(); n = noise(H_, W_, 5, 91) + noise(H_, W_, 1.5, 92) * .8; a[..., 3] = (a[..., 3] * np.clip(1.25 - np.clip(n - .12, 0, 1) * 3.4, .25, 1)).astype('u1'); return sk(a)
STAMP = stamp_im()
def century(n, last=False):
    im = torn(800, 1060, RED if last else ((233, 211, 170), (226, 200, 154), (238, 220, 184))[n % 3], 200 + n, edge=7, rough=8); h, w = im.shape[:2]; sf = skia.Surface(w, h); c = sf.getCanvas(); c.clear(0); c.drawImage(sk(im), 0, 0); k = WHITE if last else (62, 44, 32); S_ = lambda s, a=1.: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=s, Color=col(k, a))
    for m, s in ((92, 7), (108, 2.5)): c.drawRect(skia.Rect.MakeLTRB(m, m, w - m, h - m), S_(s, .85))
    for x in (92, w - 92):
        for y in (92, h - 92): c.drawCircle(x, y, 26, skia.Paint(AntiAlias=True, Color=col(RED if last else (226, 200, 154)))); c.drawCircle(x, y, 24, S_(5)); c.drawCircle(x, y, 9, skia.Paint(AntiAlias=True, Color=col(k)))
    q = np.random.default_rng(n)
    if not last:
        for r in range(4):                          # faded writing, deliberately not letters
            y = 860 + r * 42; x = w - 150
            while x > 150: d = q.uniform(36, 120); p = skia.Path(); p.moveTo(x, y); [p.quadTo(x - d * (i + .5) / 4, y + q.uniform(-13, 9), x - d * (i + 1) / 4, y + q.uniform(-3, 3)) for i in range(4)]; c.drawPath(p, S_(3.2, .42)); x -= d + 18
    for s, z, y in (('القرن', 130, 300), (str(n), 500, 680)):
        wd = Word(s, DISPLAY, z, 700 if DISPLAY.endswith('MarkaziText.ttf') else None); b = wd.path().computeTightBounds(); c.save(); c.translate(w / 2 - b.centerX(), y - b.centerY()); c.drawPath(wd.path(), skia.Paint(AntiAlias=True, Color=col(k))); c.restore()
    return sf.makeImageSnapshot()
PAGES = [century(n, n == 13) for n in range(3, 14)]; T_PAGE = [25.06, 25.34, 25.60, 25.84, 26.06, 26.26, 26.46, 26.64, 26.82, 27.0, 27.2]
# ---- 7.4 - 12.8 : nobody has ever seen them
T_OFF = (11.50, 11.62, 12.36, 11.74, 11.86)
def cams3(t): a, b, c_ = cams2(7.4); g = es(ramp(t, 8.3, 10.2)); k = ramp(t, 7.4, 12.9); return a + .46 * g + .05 * k, b + (540 - b) * g + 10 * (math.sin(t) - math.sin(7.4)) * (1 - g), c_ + (850 - c_) * g + 30 * ramp(t, 10.2, 11.6)
def lens_at(t): u = back(ramp(t, 8.62, 9.3), 1.1); g = es(ramp(t, 9.5, 11.4)); return 540 + (1 - u) * 620 + 16 * math.sin(t * 2.2), 815 + (1 - u) * 900 + 120 * g, u
def heart_cut(p, d, shadow=20): b = beat(d - 1.3) * .5; p.put(CH, *CC, CS, 0, shadow)
def scene3(p, t, d):
    c = p.c; z, fx, fy = cams3(t); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy); j = rnd('s2', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a)); jx, jy, r1, r2, r3 = J(.7), J(.7), J(.12), J(.12), J(.08)
    def table(): c.drawImage(BG[1], -610, -690, SO); p.put(S_b2, 120, 640, 1, 7 + r1, 10); p.put(S_m2, 960, 900, 1, -12 + r2, 10)
    def rig(): c.save(); c.translate(CC[0] + jx, CC[1] + jy); c.rotate(.8 * math.sin(d * 1.6) + r3); c.translate(-CC[0], -CC[1])
    table(); rig(); heart_cut(p, d)
    for k in range(5):
        u = d - T_OFF[k]; x, y = (SL + SR) / 2, SY[k]
        if u < 0: p.put(PILL[k], x, y, .47 * 1.04, (k - 2) * 1.2, 4)
        elif k != 2 and u < 1.2: q = rnd('off', k); p.put(PILL[k], x + q.uniform(-260, 260) * u, y - 420 * u + 2100 * u * u, .49 * (1 + u), u * q.uniform(-500, 500), 10 + 50 * u)
    for row, t0, t1, tl in ((2, 0, 0, 8.45), (1, 7.5, 8.6, 8.55)):
        y = SY[row]; a, b = (CC[0] - 640, y + 120 + (row == 1) * -60), (SL + 8, y); c2, e = (SR - 8, y), (CC[0] + 900, y - 330 - (row == 1) * 60); dd = math.dist(a, b); s = 1150 + 800 * ei(ramp(d, 7.4, 8.1), 1.3) if row == 2 else 1900 * ramp(d, t0, t1) ** 1.1; tail = 1750 * ei(ramp(d, tl, tl + .55), 1.5); seg2(p, a, b, s, tail, sag=46); seg2(p, c2, e, s - dd - 60, tail - dd - 60, sag=10)
    c.restore(); lx, ly, u = lens_at(d); R = 138; q = skia.Path(); q.addCircle(lx, ly, R)
    if u > 0:
        c.save(); c.clipPath(q, True); c.translate(lx, ly); c.scale(1.75, 1.75); c.translate(-lx, -ly); table(); rig(); heart_cut(p, d, 0); c.restore(); c.restore(); k = R / 318; p.put(GLS, lx, ly, k, -8 + 6 * math.sin(d * 1.9) + (1 - u) * 30, 34, pivot=(372 + 40, 369 + 40))
    c.restore()
    g = ramp(t, 12.36, 12.76)
    if g > 0: x = W / 2 + (540 - fx) * z; y = H / 2 + (SY[2] - fy) * z; m = es(g); X, Y = x + (540 - x) * m, y + (900 - y) * m - 160 * math.sin(math.pi * g); r = 26 * math.exp(4.05 * g ** 1.25); q = skia.Path(); th = np.linspace(0, 2 * np.pi, 200, endpoint=False); rr = r * (1 + .02 * np.sin(th * 3 + 1) + .01 * np.sin(th * 13)); q.addPoly([skia.Point(float(X + v * math.cos(a)), float(Y + v * (.62 + .38 * m) * math.sin(a))) for a, v in zip(th, rr)], True); c.save(); c.clipPath(q, True); c.drawImage(BLKBG, 0, 0); c.restore(); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3 + 14 * g, Color=col((246, 241, 228))))
BLKBG = sk(torn(W, H, BLACK, 300, sides='')[40:-40, 40:-40])
# ---- 12.76 - 25 : Galen and his problem (one wide table)
G, H2 = (470, 790), (1570, 700); BG4 = sk(cv2.resize(torn(2000, 1750, CREAM, 11, sides='')[40:-40, 40:-40], None, fx=1.9, fy=1.9, interpolation=cv2.INTER_CUBIC))
def cams4(t):
    a = eo(ramp(t, 12.7, 14.1), 3); z, x, y = 1.28 - .28 * a + .08 * es(ramp(t, 14.1, 16.3)), 500 + 40 * a, 760 + 190 * a - 30 * ramp(t, 14.1, 16.3)
    g = es(ramp(t, 15.95, 16.95)); z += (1.08 - z) * g + .14 * es(ramp(t, 17, 19.4)); x += (1560 - x) * g; y += (900 - y) * g
    g = es(ramp(t, 19.45, 20.25)); z += (.60 - z) * g; x += (985 - x) * g; y += (990 - y) * g
    k = ramp(t, 20.0, 21.9); z += .05 * k; x += 26 * k; g = es(ramp(t, 21.0, 23.3)); z += (1.12 - z) * g; x += (1560 - x) * g; y += (930 - y) * g; return z, x + 9 * math.sin(t * 1.1), y
def scene4(p, t, d):
    c = p.c; z, fx, fy = cams4(t); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy); c.drawImage(BG4, -850, -720, SO); j = rnd('s4', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a))
    u = back(ramp(d, 15.9, 16.6), 1.); p.put(S_bl3, 1830 + (1 - u) * 1000, 560, 1, 9 + J(.1), 10); p.put(S_mu3, 1380, 1120 + (1 - u) * 900, 1, -10 + J(.1), 10)
    u = eo(ramp(d, 12.76, 13.35), 3); p.put(S_blk, 480 - 190 * u, 860 - 420 * u, 2.3 - 1.3 * u, 4 - 12 * u + J(.1), 12); u = back(ramp(d, 13.1, 13.6), 1.5)
    if d > 13.1: p.put(D_red, 540, 600, .1 + .9 * u, J(.4), 12)
    u = back(ramp(d, 13.3, 13.9), 1.25); k = es(ramp(d, 19.5, 20.0)); nod = 2.5 * math.sin(math.pi * ramp(d, 20.1, 20.6)) * 2
    if d > 13.25: p.put(GAL, G[0] + J(.6), G[1] + (1 - u) * 1200 + J(.6), .8 * (1 + .012 * math.sin(d * 2)), -1.5 + 1.2 * math.sin(d * 1.3) + (1 - u) * 9 + nod, 24)
    for i, (x, y, r, tq) in enumerate(((880, 250, 14, 15.66), (100, 420, -16, 15.83), (930, 620, 20, 16.0))):
        if tq <= d < 20: u = back(ramp(d, tq - .08, tq + .17), 2.4); p.put(X8, x + J(.8), y + 10 * math.sin(d * 3 + i) + J(.8), (.46, .36, .4)[i] * max(.05, u), r + 4 * math.sin(d * 2.4 + i * 2), 16)
    u = back(ramp(d, 15.95, 16.6), 1.1); c.save(); c.translate(H2[0] + J(.7) + (1 - u) * 700, H2[1] + J(.7)); c.rotate(1. * math.sin(d * 1.5) + (1 - u) * 10); b = beat4(d); c.scale(1 + .022 * b, 1 + .016 * b); p.put(CH, 0, 0, CS, 0, 20)
    ox = lambda k: (SY[k] - CC[1]); L_, R_ = SL - CC[0], SR - CC[0]
    # the needle wants to cross, and the wall stops it
    a, e = (-620, ox(2) + 90), (L_ + 2, ox(2)); dd = math.dist(a, e); s = (dd - 16) * eo(ramp(d, 16.9, 17.34), 2)
    for tk in (17.34, 17.76, 18.18): v = ramp(d, tk, tk + .40); s -= 120 * math.sin(math.pi * v) if d >= tk else 0
    s -= (dd + 60) * es(ramp(d, 19.2, 19.7)); seg2(p, a, e, s, 0, sag=40)
    # he sticks the holes on himself, and they fade to a dashed outline
    for i, k in enumerate((2, 1, 3, 0, 4)):
        t0 = 20.16 + i * .12; f = ramp(d, t0, t0 + .42)
        if 0 < f < 1 or f == 1:
            gx, gy = G[0] + 330 - H2[0], G[1] + 60 - H2[1]; h = ox(k); m = es(f); x, y = gx * (1 - m), gy + (h - gy) * m - 420 * math.sin(math.pi * f); op = 1 - .88 * es(ramp(d, 21.3, 21.9)); p.put(PILL[k], x, y, .49 * (1 + 1.3 * math.sin(math.pi * f)), 360 * f + (k - 2) * 1.2, 4 + 50 * math.sin(math.pi * f), op)
            if d > 21.2: o = ramp(d, 21.2, 21.6); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(-40, h - 21, 40, h + 21)); [c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w_, Color=col(k_, o), PathEffect=skia.DashPathEffect.Make([11, 8], d * 30 // 1 % 19))) for w_, k_ in ((8, WHITE), (4.5, RED))]
    y = ox(3); a, e = (-640, y + 90), (L_ + 8, y); dd = math.dist(a, e); s = 1500 * es(ramp(d, 22.1, 23.5)); seg2(p, a, e, s, 0, sag=40); seg2(p, (R_ - 8, y), (900, y - 300), s - dd - 60, 0, sag=10); c.restore()
    o = ei(ramp(d, 19.5, 20.0), 2)
    if 18.08 <= d < 20: slap2(p, X6, H2[0] - 300 - o * 300, 1130 + o * 1500, -3, d, 18.08, .95)
    if 18.5 <= d < 20: slap2(p, X7, H2[0] + 262 + o * 200, 1120 + o * 1500, 3, d, 18.5, .95)
    if 18.92 <= d < 19.9: o = ei(ramp(d, 19.55, 19.9), 2); slap2(p, X8, H2[0] + 20, 470 - o * 900, 6 + o * 40, d, 18.92, .95)
    c.restore()
def beat4(t): return sum(math.exp(-(t - b - e) * 9) * k for b in np.arange(16.9, 24, .92) for e, k in ((0, 1.), (.25, .6)) if 0 <= t - b - e < .5)
def slap2(p, im, x, y, rot, d, t0, sc): u = min(3, int((d - t0) * 12 + .01)); k = (1.35, 1.1, .965, 1.)[u]; p.put(im, x, y, sc * k, rot + (5, 2, -.7, 0)[u], 12 + 300 * max(0, k - 1))
# ---- 23.4 - 32 : the page, the centuries, the tear
def grab(f):
    q = sheet(); f(q); return q.sf.makeImageSnapshot()
EDGE = sk(torn(W - 20, H - 20, (250, 246, 236), 310, edge=4, rough=9))
def scene6(p, t, d):
    c = p.c; g = es(ramp(t, 23.4, 24.1)); k = ramp(t, 24.1, 28.9); c.save(); c.translate(W / 2, H / 2); z = 1 + .07 * es(k); hit = sum(math.exp(-(t - q) * 15) * math.sin((t - q) * 80) for q in [24.5] + T_PAGE if t >= q); c.scale(z, z); c.rotate(.8 * math.sin(t * .9) * g); c.translate(-W / 2 + 3 * hit, -H / 2 + 5 * hit + 20 * k); c.drawImage(BG[0], -610, -690, SO); j = rnd('s6', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a)); p.put(S_b2, -40, 1100, 1, 12 + J(.1), 10); p.put(S_m2, 1060, 420, 1, 14 + J(.1), 10)
    sc = 1 - .36 * g; x, y, r = 540, 960 - 230 * g, -4 * g
    if d < T_PAGE[3]: im = grab(lambda q: scene4(q, t, d)); p.put(EDGE, x, y, sc * 1.025, r, 22 * g + .1); p.put(im, x, y, sc, r, 0)
    if d >= 24.5 and d < T_PAGE[3]: u = min(2, int((d - 24.5) * 12 + .01)); p.put(STAMP, 560, 800, (1.7, 1.02, 1.)[u] * 1.02, -14, (26, 0, 0)[u])
    for i, (im, tp) in enumerate(zip(PAGES, T_PAGE)):
        if d >= tp - .01 and not (i + 3 < len(T_PAGE) and d > T_PAGE[i + 3] + .3): q = rnd('pg', i); u = min(3, int((d - tp) * 12 + .01)); s = (1.45, 1.1, .985, 1.)[u]; o = (1, 0, 0, 0)[u]; l = i == len(PAGES) - 1; p.put(im, 540 + (0 if l else q.uniform(-34, 34)) + o * q.uniform(-260, 260), 790 + (0 if l else q.uniform(-26, 26)) + o * 160, s * (1.06 if l else 1.02), (-2 if l else q.uniform(-8, 8)) + o * q.uniform(-25, 25), (90, 26, 10, 12)[u])
    u = back(ramp(d, 25.0, 25.6), 1.3)
    if d >= 25:
        sw = 7 * math.sin((d - 25) * 2.6); X, Y = 925, 1330 + (1 - u) * 1100; c.save(); c.translate(X, Y); c.rotate(sw); c.scale(.4, .4); p.put(WAT, 0, 0, 1, 0, 40, pivot=(558, 853)); turn = 360 * 7 * es(ramp(d, 25.1, 27.5)) + 40
        for a, l, w_ in ((turn / 12 + 30, 190, 20), (turn, 290, 13)): c.save(); c.rotate(a); q = skia.Path(); q.moveTo(-w_ / 2, 40); q.lineTo(-w_, -l * .55); q.lineTo(0, -l); q.lineTo(w_, -l * .55); q.lineTo(w_ / 2, 40); q.close(); c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((26, 19, 15)))); c.restore()
        c.drawCircle(0, 0, 20, skia.Paint(AntiAlias=True, Color=col((26, 19, 15)))); c.drawCircle(0, 0, 8, skia.Paint(AntiAlias=True, Color=col(MUST))); c.restore()
    c.restore()
RIP = None
def rip():
    q = np.random.default_rng(8); y = np.arange(-40, H + 60, 14.); x = 600 - (y / H - .5) * 260 + np.cumsum(q.normal(0, 5, len(y))) * .6 + q.normal(0, 7, len(y)); return list(zip(x.tolist(), y.tolist()))
RIP = rip()
END7 = 769 / 24
def naf_world(p, d):
    c = p.c; c.drawImage(BG[1], -610, -690, SO); j = rnd('s7', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a))
    u = back(ramp(d, 29.1, 29.7), 1.1); p.put(S_re3, 1000 + (1 - u) * 900, 1120, 1, -10 + J(.1), 10); p.put(S_m2, -60 - (1 - u) * 900, 330, 1, 20 + J(.1), 10)
    u = back(ramp(d, 29.3, 29.9), 1.6)
    if d > 29.3: p.put(RAYS, 540, 640, .7 + .3 * u, d * 5 // .5 * .5, 0, max(0, min(1, u)))
    u = back(ramp(d, 28.95, 29.5), 1.4)
    if d > 28.95: p.put(D_blue, 540, 640, .1 + .9 * u, J(.3), 14)
    f = ramp(d, 30.1, 31.5)
    if f > 0:                                       # the thread comes along and crowns him
        q = skia.Path(); q.moveTo(-80, 1180); q.cubicTo(20, 1100, 83, 960, 64.7, 706.8); q.arcTo(skia.Rect.MakeLTRB(60, 160, 1020, 1120), 172, 196, False); q.cubicTo(980, 930, 1060, 1060, 1200, 1100); p.thread(q, 15, lift=8, t=max(.01, es(f)))
    u = back(ramp(d, 29.0, 29.65), 1.25)
    if d > 28.98: p.put(NAF, 545 + J(.6), 860 + (1 - u) * 1200 + J(.6), .62, 1.5 + 1.1 * math.sin(d * 1.2) - (1 - u) * 8, 26)
def scene7(p, t, d):
    c = p.c; k = ramp(t, 28.8, END7); z = 1.16 - .16 * eo(ramp(t, 28.8, 30), 3) + .09 * es(ramp(t, 30, END7)); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2 - 10 * math.sin(t), -H / 2 + 26 * k); naf_world(p, d); c.restore()
    g = ei(ramp(d, 28.84, 29.34), 1.9)
    if d < 29.34:
        im = grab(lambda q: scene6(q, min(t, 28.9), min(d, 28.84)))
        for sd in (-1, 1):
            c.save(); c.translate(W / 2 + sd * (980 * g + 14 * ramp(d, 28.84, 28.93)), 960 + 140 * g); c.rotate(sd * 16 * g); c.translate(-W / 2, -960); q = skia.Path(); w_ = lambda o: [(-sd * -900 if False else (-700 if sd < 0 else W + 700), -60)] + [(x + o, y) for x, y in RIP] + [((-700 if sd < 0 else W + 700), H + 60)]
            def poly(o): q = skia.Path(); q.addPoly([skia.Point(float(a), float(b)) for a, b in w_(o)], True); return q
            edge = poly(-sd * 22); c.save(); c.translate(16, 26); c.drawPath(edge, skia.Paint(AntiAlias=True, Color=col((28, 14, 8), .4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))); c.restore(); c.save(); c.clipPath(edge, True); c.drawImage(EDGE_W, -60, -60); c.restore(); c.clipPath(poly(0), True); c.drawImage(im, 0, 0); c.restore()
EDGE_W = sk(torn(W + 200, H + 200, (248, 243, 231), 320, sides=''))
fit = lambda im: min(1, 1010 / (im.width() - 80))
def frame(t):
    if t < 7.38: return A.frame(t)
    p = sheet(); c = p.c; d = math.floor(t * 12 + 1e-6) / 12; dr = 6 * math.sin(t * 1.3)
    if t < 12.76: scene3(p, t, d)
    elif t < 23.4: scene4(p, t, d)
    elif t < 28.84: scene6(p, t, d)
    else: scene7(p, t, d)
    if t < 8.7: k, xr, xl = pair(T4, T5); slap(p, T4, xr + dr, 1395, 2, d, 5.54, 8.3, seed=4, sc=k); slap(p, T5, xl + dr, 1425, -2.5, d, 6.04, 8.22, seed=5, sc=k)
    slap(p, X1, 540 + dr, 1400, -2, d, 9.66, 11.75, 21, fit(X1)); k, xr, xl = pair(X2, X3); slap(p, X2, xr + dr, 1395, 3, d, 12.12, 13.25, 22, k); slap(p, X3, xl + dr, 1420, -3, d, 12.24, 13.33, 23, k)
    slap(p, X4, 540 + dr, 1400, -3, d, 14.86, 16.1, 24, fit(X4)); slap(p, X5, 540 + dr, 1420, -2, d, 21.14, 23.45, 25, fit(X5))
    slap(p, X9, 540 + dr, 1450, 2, d, 25.46, 27.0, 26, fit(X9));
    slap(p, X11, 660 + dr, 1150, 2.5, d, 30.25, seed=28); slap(p, X12, 540 + dr, 1450, -2, d, 31.24, seed=29, sc=fit(X12))
    c.drawImage(GRAIN[int(t * 12) % 4], 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.4)); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .45), 1250, [0, 0, col((60, 30, 10), .17)], [0, .55, 1]))); return p.arr()
def sound():
    import sound as S; mix, S.mix = S.mix, lambda *a: None; A.DUR = DUR; A.sound(); C = S.cue; n = S.nz; TT = S.T
    paper = lambda d=.28: S.bp(n(d), 1200, 9000) * np.abs(S.bp(n(d), 20, 90)) * np.linspace(1, 0, int(d * S.SR)) ** 1.2; tap = lambda: S.thud()[:12000] * .6 + S.bp(n(.25), 900, 6000) * np.exp(-TT(.25) / .018) * .5; zip_ = lambda d: S.bp(n(d), 2500, 8000) * np.sin(np.pi * np.linspace(0, 1, int(d * S.SR))) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 70 * TT(d)))
    def tear(d): e = np.linspace(0, 1, int(d * S.SR)); return S.bp(n(d), 900, 10000) * (np.abs(S.bp(n(d), 30, 160)) * 4 + .15) * np.sin(np.pi * e ** .6)
    for t, d, db, pn in ((7.45, 1., -26, -.2), (8.5, .5, -24, .3), (16.9, .4, -25, -.3), (22.1, 1.2, -25, 0), (30.1, 1.3, -25, 0)): C(t, zip_(d), db, pn)
    for t, d, db, pn in ((8.22, .35, -21, -.3), (11.7, .35, -21, -.3), (12.78, .6, -18, 0), (13.1, .35, -23, .2), (13.3, .6, -20, 0), (13.25, .35, -22, -.3), (15.95, .7, -22, .4), (16.1, .35, -22, -.3), (19.55, .4, -23, .2), (23.45, .7, -19, 0), (27.0, .3, -23, -.3), (29.1, .6, -22, .3), (29.0, .6, -19, 0)): C(t, paper(d), db, pn)
    for t in (9.66, 12.12, 12.24, 14.86, 18.08, 18.5, 18.92, 21.14, 25.46, 27.2, 30.25, 31.24): C(t, tap(), -16)
    C(8.62, S.air(.7), -23, .5); C(9.3, S.glass(1500), -30, .2)
    for i, t in enumerate((11.50, 11.62, 11.74, 11.86)): C(t, S.pop(520 - 50 * i), -21, 0)
    C(12.3, S.air(.5, 150, 2500, .85), -16); C(12.74, S.thud(), -10)
    for i, t in enumerate((15.66, 15.83, 16.0)): C(t, S.pop(400 + 90 * i), -21, (-.3, .3, 0)[i])
    C(15.95, S.air(.9), -24, .3)
    for i, t in enumerate((17.34, 17.76, 18.18)): C(t, S.wood(240 - 18 * i), -14, -.1); C(t, S.click(1400), -22)
    C(19.45, S.air(.8), -23, -.2)
    for i in range(5): C(20.16 + i * .12, S.air(.4, 900, 6000), -28, -.4); C(20.58 + i * .12, S.click(620 + 60 * i), -18, .3)
    C(24.5, S.thud(), -8); C(24.5, tap(), -11); C(24.5, S.wood(150), -13)
    for i, t in enumerate(T_PAGE): C(t, paper(.25), -17 + .3 * i, (-1) ** i * .25); C(t, tap(), -19 + .5 * i)
    t = 25.1; i = 0
    while t < 27.5: C(t, S.click(1900 if i % 2 else 1500), -25, .5); i += 1; t += .30 - .18 * math.sin(math.pi * (t - 25.1) / 2.5)
    C(28.84, tear(.75), -12); C(28.84, S.thud(), -12); C(29.5, S.thud(), -16); mix(O + 'film.wav', DUR)
if __name__ == '__main__':
    m = sys.argv[1]; D_ = O + 'film/'; os.makedirs(D_, exist_ok=True)
    if m == 'still':
        r = [cv2.resize(frame(float(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]; n = 7; r += [r[0] * 0] * (-len(r) % n); cv2.imwrite(O + sys.argv[2], np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])[..., ::-1])
    elif m == 'part':
        for i in range(*map(int, sys.argv[2:5])): cv2.imwrite(f'{D_}{i:04d}.jpg', frame(i / FPS)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97])
    elif m == 'sound': sound()
    else:
        a, b, n = int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 769, os.cpu_count(); ps = [subprocess.Popen([sys.executable, __file__, 'part', str(a + i), str(b), str(n)], env={**os.environ, 'PYTHONHASHSEED': '0'}) for i in range(n)]; assert not any(q.wait() for q in ps)
