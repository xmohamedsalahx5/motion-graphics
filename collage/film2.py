"""The collage film, 0:32 - end.  film2.py still OUT t t t | render [from to] | part a b n | sound"""
import film as F
from film import *
from scipy.interpolate import PchipInterpolator as PC
T0, END = 769 / 24, 2508 / 24
# ---- cut-outs
im_ = lambda n, e=14, s=1: sk(cut(rgba(n), e, 6, 400 + s))
LOOK, READ, MALP, MANUS, LIB, BACK, BOOKS, MICRO, SCROLL = im_('look.png', 16, 1), im_('read.png', 16, 2), im_('malp.png', 16, 3), im_('manus.png', 12, 4), im_('library.png', 12, 5), im_('back.png', 5, 6), im_('books.png', 10, 7), im_('micro.png', 10, 8), im_('scroll.png', 10, 9)
LUNGS = sk(cut(rgba('lungs.png'), 14, 6, 1)); _n = rgba('net.png'); NET = sk(cut(_n, 14, 5, 410))
def gap_im():
    a = _n.copy(); h, w = a.shape[:2]; x = np.mgrid[:h, :w][1] / w + noise(h, w, 30, 5) * .04; m = np.clip(np.minimum(x - .36, .66 - x) * 60, 0, 1)[..., None]; pap = np.array((236, 222, 194), 'f4') * (1 + noise(h, w, 3, 6)[..., None] * .07); a[..., :3] = a[..., :3] * (1 - m) + pap * m; return sk(cut(a, 14, 5, 410))
NGAP = gap_im(); _x = rgba('glass.png')
big2 = lambda c, s: sk(cv2.resize(torn(2000, 1750, c, s, sides='')[40:-40, 40:-40], None, fx=1.9, fy=1.9, interpolation=cv2.INTER_CUBIC))
B_CR, B_BK, B_RD, B_BL, B_MU = big2(CREAM, 501), big2(BLACK, 502), big2(RED, 503), big2(BLUE, 504), big2((222, 164, 52), 505); SH2 = sk(cv2.resize(torn(1400, 1900, (246, 234, 208), 506, 5, 8), None, fx=1.9, fy=1.9, interpolation=cv2.INTER_CUBIC))
TAPE = [sk(torn(430, 62, RED, 510 + i, 5, 5)) for i in range(2)]; D_big, D_bm = paper_disc(430, RED, 511), paper_disc(430, MUST, 512)
CELL = [paper_disc(19, c, 515 + i) for i, c in enumerate((BLUE, RED))]
def card(rows, bg, k, seed):
    im = torn(800, 1060, bg, seed, edge=7, rough=8); h, w = im.shape[:2]; sf = skia.Surface(w, h); c = sf.getCanvas(); c.clear(0); c.drawImage(sk(im), 0, 0); S_ = lambda s: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=s, Color=col(k, .85))
    for m, s in ((92, 7), (108, 2.5)): c.drawRect(skia.Rect.MakeLTRB(m, m, w - m, h - m), S_(s))
    for s, z, y in rows:
        wd = Word(s, DISPLAY, z, None); b = wd.path().computeTightBounds(); f = min(1, 620 / b.width()); c.save(); c.translate(w / 2, y); c.scale(f, f); c.translate(-b.centerX(), -b.centerY()); c.drawPath(wd.path(), skia.Paint(AntiAlias=True, Color=col(k))); c.restore()
    return sf.makeImageSnapshot()
OLD = (233, 211, 170); BRN = (62, 44, 32)
HUND = [card(((str(n), 420, 500), ('سنة', 190, 840)), RED if n == 400 else OLD, WHITE if n == 400 else BRN, 520 + n // 100) for n in (100, 200, 300, 400)]; T_H = (61.6, 61.95, 62.28, 62.62)
CENT = [century(n) for n in range(14, 21)]; T_C = [71.0 + .155 * i for i in range(7)]; C1924 = card((('سنة', 170, 300), ('1924', 420, 660)), MUST, INK, 530)
def stamp(t, c_=RED, z=170):
    w = Word(t, DISPLAY, z, None); b = w.path().computeTightBounds(); w_, h_ = int(b.width() + 120), int(b.height() + 100); sf = skia.Surface(w_, h_); c = sf.getCanvas(); c.clear(0); c.drawRoundRect(skia.Rect.MakeLTRB(4, 4, w_ - 4, h_ - 4), 28, 28, skia.Paint(AntiAlias=True, Color=col(c_))); c.drawRoundRect(skia.Rect.MakeLTRB(26, 26, w_ - 26, h_ - 26), 14, 14, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=col(WHITE))); c.translate(w_ / 2 - b.centerX(), h_ / 2 - b.centerY()); c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(WHITE))); a = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).copy(); n = noise(h_, w_, 5, 91) + noise(h_, w_, 1.5, 92) * .8; a[..., 3] = (a[..., 3] * np.clip(1.25 - np.clip(n - .12, 0, 1) * 3.4, .25, 1)).astype('u1'); return sk(a)
ST_BER = stamp('برلين', RED, 210)
def outline(n):
    a = np.pad(rgba(n)[..., 3], 20); q = skia.Path(); cs, _ = cv2.findContours((a > 128).astype('u1'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for k in cs:
        if cv2.contourArea(k) > 500: k = cv2.approxPolyDP(k, 2, True)[:, 0]; q.addPoly([skia.Point(float(x - a.shape[1] / 2), float(y - a.shape[0] / 2)) for x, y in k], True)
    return q
O_MIC = outline('micro.png')
# ---- words: image, x, y, rotation, in, out
t2 = lambda s, z, b=WHITE, c=INK, n=1: strip_im(s, z, b, c, 600 + n)
def duo(a, b): k, xr, xl = pair(a[0], b[0]); return [(a[0], xr, 1395, 2, a[1], a[2], k), (b[0], xl, 1425, -2.5, b[1], b[2], k)]
def one_(im, a, b, r=-2, y=1410, x=540): return [(im, x, y, r, a, b, fit(im))]
TXT = [(X11, 660, 1150, 2.5, 30.25, 32.42, 1), (X12, 540, 1450, -2, 31.24, 32.34, fit(X12))] + one_(t2('لأ', 240, RED, WHITE, 1), 33.66, 34.42, -4) + duo((t2('سميك', 220, n=2), 34.6, 35.9), (t2('ومصمت', 220, BLUE, WHITE, 3), 35.12, 35.98)) + one_(t2('مفيش فتحات', 200, n=4), 36.1, 37.8, 2) + one_(t2('إزاي؟', 270, MUST, INK, 5), 39.3, 40.0, 3) + one_(t2('طريق تاني', 230, RED, WHITE, 6), 41.48, 42.25) \
    + one_(t2('الرئة', 260, n=7), 43.28, 44.2, 2) + one_(t2('الشريان الرئوي', 200, BLUE, WHITE, 8), 44.3, 45.35) + one_(t2('القلب', 250, n=9), 45.98, 46.7, 2) + one_(t2('الأوردة الرئوية', 200, RED, WHITE, 10), 46.84, 47.75) + duo((t2('الدورة', 190, n=11), 49.12, 50.9), (t2('الدموية', 190, RED, WHITE, 12), 49.56, 50.98)) + one_(t2('مش كاملة', 240, RED, WHITE, 13), 51.98, 52.55) \
    + one_(t2('مايكروسكوب', 200, n=14), 54.22, 56.2, 2) + one_(t2('افترض', 250, MUST, INK, 15), 57.36, 58.5) + one_(t2('اتصالات دقيقة', 200, n=16), 58.88, 61.3, 2) + one_(t2('مالبيجي', 240, RED, WHITE, 17), 63.84, 64.75) + one_(t2('الشعيرات الدموية', 200, n=18), 65.16, 66.5, 2) + one_(t2('في الرئة', 230, MUST, INK, 19), 66.75, 68.3) + one_(t2('تويست أخير', 230, n=20), 70.04, 71.0, -4, 900) \
    + one_(t2('طبيب مصري', 210, n=21), 73.5, 75.3, 2) + one_(t2('التطاوي', 250, RED, WHITE, 22), 75.64, 77.0) + one_(t2('ألمانيا', 240, MUST, INK, 23), 77.4, 77.95, 2) + one_(t2('مخطوطة', 240, n=24), 78.28, 80.9) + duo((t2('نفس', 220, n=25), 82.3, 83.2), (t2('الكلام', 220, MUST, INK, 26), 82.46, 83.28)) \
    + one_(t2('007 سنة', 260, n=27), 86.1, 87.0) + one_(t2('غلط', 300, RED, WHITE, 28), 89.22, 89.85, -4) + one_(t2('رجع كلامه', 220, n=29), 90.42, 91.25, 2) + one_(t2('أجمل جزء', 230, MUST, INK, 30), 92.18, 93.15) + one_(t2('العلم', 270, n=31), 93.3, 94.5) + one_(t2('أقدم واحد', 210, OLD, INK, 32), 94.82, 95.75, 2) + one_(t2('أشهر واحد', 210, OLD, INK, 33), 96.0, 96.62) + one_(t2('العلم', 270, n=34), 96.7, 97.8, 2) + one_(t2('الدليل', 260, BLUE, WHITE, 35), 98.0, 98.9) + one_(t2('استنى', 320, RED, WHITE, 36), 99.0, 100.3, -5) + one_(t2('فاهمين غلط؟', 200, n=37), 100.8, 101.5, 2) + one_(t2('الصورة كاملة', 200, RED, WHITE, 38), 102.78, 999, -2, 1500)
# ---- helpers
class CAM:
    def __init__(s, *k): a = np.array([(q + (0,) * (5 - len(q))) for q in k], float); s.f = PC(a[:, 0], np.column_stack([np.log(a[:, 1]), a[:, 2:]])); s.a, s.b = a[0, 0], a[-1, 0]
    def __call__(s, t, q=1.): u = min(max(t, s.a), s.b); z, x, y, r = s.f(u); z = math.exp(z); e = max(0, t - s.b); return z * (1 + .03 * e), x + q * 8 * (math.sin(t * 1.1) - math.sin(s.a * 1.1)) / max(1, z), y + q * 6 * (math.sin(t * .8 + 1) - math.sin(s.a * .8 + 1)) / max(1, z), r
def shot(c, cam, hit=0): z, x, y, r = cam; c.save(); c.translate(W / 2 + 3 * hit, H / 2 + 6 * hit); c.rotate(r); c.scale(z, z); c.translate(-x, -y)
hits = lambda t, L: sum(math.exp(-(t - q) * 15) * math.sin((t - q) * 80) for q in L if 0 <= t - q < .6)
def jit(d, n='w'): j = rnd(n, int(d * 12)); return lambda a=1.: float(j.uniform(-a, a))
def bit(p, im, x, y, sc, r, d, t0, dx=0, dy=1200, dr=10, lift=18, dur=.6, s=1.2, J=None):
    if d < t0: return
    u = back(ramp(d, t0, t0 + dur), s); J = J or (lambda a=1.: 0); p.put(im, x + (1 - u) * dx + J(.6), y + (1 - u) * dy + J(.6), sc, r + (1 - u) * dr + J(.12), lift)
def popb(p, im, x, y, sc, r, d, t0, lift=14, s=1.8, dur=.4):
    if d >= t0: u = back(ramp(d, t0 - .05, t0 + dur), s); p.put(im, x, y, sc * max(.04, u), r, lift)
def slam(p, im, x, y, sc, r, d, t0, k0=1.45, lift=12):
    if d >= t0 - .01: u = min(3, int((d - t0) * 12 + .01)); p.put(im, x, y, sc * (k0, 1.1, .985, 1.)[u], r + (6, 2, 0, 0)[u], (90, 26, 10, lift)[u])
def path(pts): q = spline(pts, False); k = skia.Path(); k.moveTo(*map(float, q[0])); [k.lineTo(*map(float, v)) for v in q[1:]]; return k
def at(pm, f):
    r = pm.getPosTan(pm.getLength() * max(0, min(1, f))); (x, y), (a, b) = [(v.x(), v.y()) if hasattr(v, 'x') else v for v in r]; return x, y, math.degrees(math.atan2(b, a))
def sew(p, q, pm, f, c_, w=15):
    if f <= .004: return
    if f < 1: x, y, a = at(pm, f); p.thread(q, w, c_, 7, max(.003, f - 120 / pm.getLength())); p.needle(x, y, a, 190, 15, 10)
    else: p.thread(q, w, c_, 7)
def iris(p, q, g, draw, rim=10, colr=(247, 242, 230)):
    """look through a hole cut in the sheet: everything inside is the next scene"""
    c = p.c; c.save(); c.clipPath(q, True); draw(); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=70, Color=col((18, 6, 6), .5 * (1 - g)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))); c.restore(); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=rim, Color=col(colr)))
_th = np.linspace(0, 2 * np.pi, 220, endpoint=False); _hr = 1 + .09 * np.sin(_th * 3 + .5) + .05 * np.sin(_th * 7 + 2) + .012 * np.sin(_th * 31)
def blob(x, y, r, rough=1.): q = skia.Path(); q.addPoly([skia.Point(float(x + r * (1 + (k - 1) * rough) * math.cos(a)), float(y + r * (1 + (k - 1) * rough) * math.sin(a))) for a, k in zip(_th, _hr)], True); return q
def tear(p, im, d, t0, dur=.5):
    c = p.c; g = ei(ramp(d, t0, t0 + dur), 1.9)
    if g >= 1: return
    for sd in (-1, 1):
        def poly(o): q = skia.Path(); e = -700 if sd < 0 else W + 700; q.addPoly([skia.Point(float(a), float(b)) for a, b in [(e, -60)] + [(x + o, y) for x, y in RIP] + [(e, H + 60)]], True); return q
        c.save(); c.translate(W / 2 + sd * (980 * g + 14 * ramp(d, t0, t0 + .09)), 960 + 140 * g); c.rotate(sd * 16 * g); c.translate(-W / 2, -960); e = poly(-sd * 22); c.save(); c.translate(16, 26); c.drawPath(e, skia.Paint(AntiAlias=True, Color=col((28, 14, 8), .4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))); c.restore(); c.save(); c.clipPath(e, True); c.drawImage(EDGE_W, -60, -60); c.restore(); c.clipPath(poly(0), True); c.drawImage(im, 0, 0); c.restore()
dash = lambda w, c_, a=1., ph=0, on=18, off=12: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=col(c_, a), PathEffect=skia.DashPathEffect.Make([on, off], ph))
# ---- world A, 32 - 52.6 : the wall says no, the blood finds another road
HX, HY = H2; h_ = lambda *P: [(HX + x, HY + y) for x, y in P]; LY = -1080
Q_BL = path(h_((-150, 290), (-110, 130), (-50, 10), (0, -130), (70, -225), (200, -285), (360, -283), (480, -350), (500, -560), (420, -800), (260, LY + 70), (170, LY + 10))); Q_B2 = path(h_((420, -800), (200, LY + 190), (0, LY + 30), (-170, LY + 10), (-200, LY + 90)))
Q_RD = path(h_((215, LY + 130), (380, LY + 210), (610, -700), (650, -420), (560, -190), (365, -124), (250, -115), (165, -50), (140, 80), (150, 280))); M_BL, M_B2, M_RD = [skia.PathMeasure(q, False) for q in (Q_BL, Q_B2, Q_RD)]
TWIG = [path(h_(*[(x * 1.143, LY + y * 1.143) for x, y in P])) for P in (((150, 10), (190, -60), (270, -90)), ((150, 10), (230, 30), (300, 60)), ((160, 60), (190, 140), (260, 210)), ((140, -40), (130, -140), (165, -210)), ((-150, 10), (-190, -60), (-270, -60)), ((-170, 60), (-230, 90), (-300, 130)), ((-170, 80), (-190, 160), (-260, 220)), ((-140, -40), (-130, -140), (-160, -210)))]
camA = CAM((T0, 1.09, 545.8, 934), (32.3, 1.09, 560, 934), (33.05, 1.0, 1500, 900), (33.7, 1.12, 1570, 985), (34.5, 1.5, 1566, 960), (35.5, 1.75, 1566, 970), (36.9, 1.9, 1566, 990), (37.9, 1.7, 1566, 980), (39.3, 1.25, 1540, 920), (39.9, 1.15, 1500, 910), (40.6, 1.02, 570, 950), (41.9, 1.12, 600, 1000), (42.5, 1.35, 1420, 900), (43.3, 1.0, 1800, 120), (43.9, .98, 1610, -200), (44.7, .92, 1720, 260), (45.4, .96, 1790, 60), (46.3, 1.12, 1740, 740), (47.1, 1.15, 1700, 800), (48.1, .60, 1610, 420), (49.6, .56, 1600, 430), (52.7, .6, 1600, 410))
def beatA(d): return sum(math.exp(-(d - b - e) * 9) * k for b in np.arange(37.95, 53, .92) for e, k in ((0, 1.), (.25, .6)) if 0 <= d - b - e < .5)
def cells(p, pm, d, t0, n, sp, c0, c1=None, f1=1., sc=1.):
    for i in range(n):
        f = ((d - t0) * sp + i / n); f = f % 1 if d - t0 > (1 - i / n) * 0 and f < 60 else 0
        if (d - t0) * sp < f - 1e-3 and (d - t0) * sp < 1: continue
        x, y, _ = at(pm, f); p.put(CELL[c0], x + 6 * math.sin(i * 7 + d * 5), y + 6 * math.cos(i * 5 + d * 4), sc * (1 + .15 * math.sin(i * 3)), d * 90 + i * 50, 8)
def worldA(p, t, d):
    c = p.c; J = jit(d, 'A'); hit = hits(t, (33.66, 33.83, 34.68, 35.2)); shot(c, camA(t), hit); c.save(); c.translate(-1300, -1620); c.scale(1.26, 1.26); c.drawImage(B_CR, 0, 0, SO); c.restore()
    if t < 33.3: naf_world(p, d)
    u = back(ramp(d, 32.0, 32.7), .7); p.put(SH2, 2310 + (1 - u) * 1500, 100, 1, 1.5, 16)
    if t < 32.1: c.restore(); return
    u = back(ramp(d, 32.15, 32.85), 1.); p.put(S_bl3, 1260 + (1 - u) * 1900, 520, 1, 9 + J(.1), 10); p.put(S_mu3, 1900 + (1 - u) * 1500, 1130, 1, -10 + J(.1), 10)
    if 39.4 < t < 43.1:
        o = 1700 * ei(ramp(d, 42.25, 42.85), 1.6)
        p.put(S_re3, 900 - o, 1230, 1, -10 + J(.1), 10); p.put(S_m2, -60 - o, 330, 1, 20 + J(.1), 10); p.put(RAYS, 500 - o, 640, 1, d * 5 // .5 * .5, 0); p.put(D_blue, 500 - o, 620, 1, J(.3), 14); p.put(LOOK, 480 - o + J(.6), 860 + J(.6), .6, .9 * math.sin(d * 1.4), 26)
    if t > 42:
        p.put(S_m2, HX - 260, HY + LY + 150, 1.15, 9 + J(.1), 10); u = back(ramp(d, 42.6, 43.25), 1.1); p.put(LUNGS, HX + J(.7), HY + LY - (1 - u) * 1500 + J(.7), .8 * (1 + .018 * math.sin(d * 2.6)), .8 * math.sin(d * 1.3), 22)
    b = beatA(d); u = back(ramp(d, 32.2, 32.95), 1.); c.save(); c.translate(HX + J(.7) + (1 - u) * 1700, HY + J(.7)); c.rotate(.9 * math.sin(d * 1.5) * (t < 42) + (1 - u) * 9); c.scale(1 + .02 * b, 1 + .015 * b); p.put(CH, 0, 0, CS, 0, 20)
    ox = lambda k: SY[k] - CC[1]; L_, R_ = SL - CC[0], SR - CC[0]; M_ = (L_ + R_) / 2
    for i, tp in enumerate((33.66, 33.83)):
        if tp <= d < 34.9: k = min(2, int((d - tp) * 12 + .01)); o = ei(ramp(d, 34.45, 34.85), 2); p.put(TAPE[i], M_ - o * 900, 200 - o * 200, (1.5, 1.05, 1.)[k] * 1.15, (46, -44)[i] - o * 50, (50, 8, 6)[k] + 40 * o)
    # the needle tries the wall twice more
    if 34.3 < d < 36.3:
        a, e = (-620, 290), (L_ + 2, 215); dd = math.dist(a, e); s = (dd - 16) * eo(ramp(d, 34.35, 34.68), 2)
        for tk in (34.68, 35.2): v = ramp(d, tk, tk + .42); s -= 110 * math.sin(math.pi * v) if d >= tk else 0
        seg2(p, a, e, s - (dd + 60) * es(ramp(d, 35.75, 36.15)), 0, sag=40)
    # no holes: the last dots jump off, and the dashed ghosts are rubbed out too
    for k in range(5):
        on, off = 35.7 + k * .05, 36.26 + k * .11
        if on <= d: u = d - off; q = rnd('o2', k); (p.put(PILL[k], M_, ox(k), .49 * max(.1, back(ramp(d, on, on + .25), 2)), (k - 2) * 1.2, 4) if u < 0 else p.put(PILL[k], M_ + q.uniform(-330, 330) * u, ox(k) - 430 * u + 2100 * u * u, .49 * (1 + u), u * q.uniform(-500, 500), 10 + 50 * u) if u < 1.1 else None)
        g0 = 37.35 + k * .07
        if off < d < g0 + .2: a = 1 - ramp(d, g0, g0 + .2); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(M_ - 38, ox(k) - 20, M_ + 38, ox(k) + 20)); c.drawPath(q, dash(8, WHITE, a, d * 30 // 1 % 19, 11, 8)); c.drawPath(q, dash(4.5, RED, a, d * 30 // 1 % 19, 11, 8))
    if 37.9 < d < 42.6:                             # the blood is stuck in the right room
        for i in range(9): q = rnd('bl', i); u = back(ramp(d, 37.95 + i * .05, 38.35 + i * .05), 1.6); vx = abs(math.sin(d * 2.4 + i * .8)); popx = -230 + 165 * vx; p.put(CELL[0], popx + q.uniform(-22, 12), 130 + 30 * i * (1 - .35 * vx) + 8 * math.sin(d * 5 + i), 1.3 * max(.05, u), d * 120 + i * 40, 10)
    c.restore()
    fb, fr = es(ramp(d, 42.35, 43.55)), es(ramp(d, 45.2, 46.9)); sew(p, Q_BL, M_BL, fb, BLUE, 17); sew(p, Q_B2, M_B2, es(ramp(d, 43.35, 43.95)), BLUE, 14)
    for i, q in enumerate(TWIG):
        f = eo(ramp(d, 43.6 + i * .05, 44.3 + i * .05), 2)
        if f > .02: p.thread(q, 8, BLUE, 4, f)
        f = eo(ramp(d, 44.75 + i * .04, 45.35 + i * .04), 2)
        if f > .02: p.thread(q, 8.5, RED, 4, f)
    sew(p, Q_RD, M_RD, fr, RED, 17)
    if d > 43.5: cells(p, M_BL, d, 43.5, 9, .42, 0, sc=1.25)
    if d > 46.6: cells(p, M_RD, d, 46.6, 9, .42, 1, sc=1.25)
    c.restore()
# ---- 50.7 : a piece of the picture is missing
PX, PY, PR = 540, 800, 320
def page_hole(p, im, d, t0, sc=1., y0=0):
    c = p.c; q = blob(PX, PY, PR); u = d - t0; c.drawImage(im, 0, 0)
    if d < t0: n = es(ramp(d, t0 - .55, t0)); m = skia.Path(); skia.PathMeasure(q, True).getSegment(0, n * skia.PathMeasure(q, True).getLength(), m, True); c.drawPath(m, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=15, Color=col((247, 242, 230)))); c.drawPath(m, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=col((40, 24, 16)))); return
def piece(c, im, x, y, r, sc, lift):
    q = blob(PX, PY, PR); c.save(); c.translate(x, y); c.rotate(r); c.scale(sc, sc); c.translate(-PX, -PY); c.save(); c.translate(lift * .7, lift * 1.2); c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((20, 10, 6), .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lift * .5 + 1))); c.restore(); c.save(); c.clipPath(q, True); c.drawImage(im, 0, 0, SO); c.restore(); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13, Color=col((247, 242, 230)))); c.restore()
def sceneA(p, t, d):
    c = p.c
    if t < 51.2: return worldA(p, t, d)
    im = grab(lambda q: worldA(q, t, d)); g = ramp(t, 52.5, 53.05); z = math.exp(1.9 * ei(g, 1.6)); c.save(); c.translate(PX, PY + (960 - PY) * es(g)); c.scale(z, z); c.translate(-PX, -PY); page_hole(p, im, d, 51.92); c.restore()
    if d < 51.92: return
    q = blob(PX, PY + (960 - PY) * es(g), PR * z); iris(p, q, g, lambda: worldB(p, t, d), 13); u = d - 51.92
    if d < 52.72: popb(p, X8, PX, PY - 10, .95 * (1 - ei(ramp(d, 52.45, 52.7), 2) * .95), 6 * math.sin(d * 5), d, 52.02)
    if u < 1: piece(c, im, PX + 260 * u, PY - 560 * u + 2500 * u * u, 70 * u, 1 + .5 * u, 10 + 60 * u)
# ---- world B : he had no microscope, so he guessed
NX, NY = 1690, 740
camB = CAM((51.9, 1.25, 430, 960), (53.0, 1.12, 470, 930), (54.3, 1.0, 560, 900), (55.5, 1.08, 620, 880), (56.5, 1.0, 680, 900), (57.35, .93, 1620, 860), (58.9, 1.05, 1690, 850), (61.8, 1.0, 1690, 860))
LINK = []
for i in range(7):
    q = rnd('lk', i); y0, y1 = -230 + i * 77, -230 + ((i * 3) % 7) * 77; LINK.append(path([(-170, y0 * .8), (-80, y0 * .9 + q.uniform(-40, 40)), (40, y1 * .95 + q.uniform(-40, 40)), (190, y1 * .8)]))
def worldB(p, t, d):
    c = p.c; J = jit(d, 'B'); shot(c, camB(t)); c.drawImage(B_BK, -1000, -900, SO); p.put(S_bl3, -60, 1150, 1, 24 + J(.1), 12); p.put(S_re3, 700, 1480, 1, -7 + J(.1), 12); p.put(D_bm, 350, 560, 1, J(.3), 12); p.put(READ, 350 + J(.6), 890 + J(.6), .62, .9 * math.sin(d * 1.3), 26)
    f = es(ramp(d, 53.5, 54.6)); a = 1 - ramp(d, 56.3, 56.7)          # the tool he does not have: only its outline
    if f > 0 and a > 0:
        c.save(); c.translate(835 + J(.6), 590 + 12 * math.sin(d * 2)); c.rotate(3 * math.sin(d * 1.6)); c.scale(.6, .6); c.clipRect(skia.Rect.MakeLTRB(-400, 560 - 1160 * f, 400, 600)); c.drawPath(O_MIC, skia.Paint(AntiAlias=True, Color=col(WHITE, .09 * a))); c.drawPath(O_MIC, dash(8, WHITE, a, d * 40 // 1 % 38, 22, 16)); c.restore()
        popb(p, X8, 850, 560, .38, 8 * math.sin(d * 3), d, 55.0)
    if t > 56.3:
        p.put(S_mu3, 2150, 1250, 1, -12 + J(.1), 12); p.put(NGAP, NX + J(.6), NY + J(.6), .8, 1.2 * math.sin(d), 24); c.save(); c.translate(NX, NY)
        for i, q in enumerate(LINK):
            f = es(ramp(d, 57.5 + i * .3, 58.3 + i * .3))
            if f > .01: m = skia.PathMeasure(q, False); k = skia.Path(); m.getSegment(0, m.getLength() * f, k, True); c.drawPath(k, dash(9, WHITE, 1, -(d * 36 // 1 % 28), 16, 12)); c.drawPath(k, dash(5.5, RED if i % 2 else BLUE, 1, -(d * 36 // 1 % 28), 16, 12))
        c.restore()
        if d > 57.5:
            i = min(6, int((d - 57.5) / .3)); m = skia.PathMeasure(LINK[i], False); x, y, a = at(m, es(ramp(d, 57.5 + i * .3, 58.3 + i * .3))); o = ei(ramp(d, 60.3, 60.9), 2); p.needle(NX + x + o * 900, NY + y - o * 700, 215, 300, 17, 14)
    c.restore()
# ---- world C : 400 years, Malpighi, the microscope
MX, MY = 850, 1010; EYE = (MX - 343 * .68 + 210 * .68, MY - 554 * .68 + 30)
camC = CAM((61.5, 1.0, 540, 960), (63.2, 1.1, 540, 930), (63.9, 1.0, 540, 950), (64.6, 1.1, 600, 900))
def worldC(p, t, d):
    c = p.c; J = jit(d, 'C'); shot(c, camC(t), hits(t, T_H)); c.drawImage(BG[1], -610, -690, SO); p.put(S_b2, 1040, 420, 1, 14 + J(.1), 10); p.put(S_m2, 60, 1480, 1, 24 + J(.1), 10)
    o = ei(ramp(d, 63.1, 63.55), 2); popb(p, D_big, 440, 600, 1.05, J(.3), d, 63.2)
    bit(p, MALP, 428, 850, .88, .8 * math.sin(d * 1.3), d, 63.25, 0, 1500, -8, 26, J=J); bit(p, MICRO, MX, MY, .68, 1.2 * math.sin(d * 1.7), d, 63.95, 800, 200, 20, 24, J=J)
    if o < 1:
        for i, (im, tp) in enumerate(zip(HUND, T_H)):
            if d >= tp - .01: q = rnd('hu', i); slam(p, im, 540 + q.uniform(-30, 30) + (i - 1.5) * o * 500, 820 + q.uniform(-20, 20) + o * 1900, 1.04, (-2 if i == 3 else q.uniform(-7, 7)) + o * (i - 1.5) * 40, d, tp, 2.2 if i == 0 else 1.5)
    c.restore()
def sceneBC(p, t, d):
    if d < 61.6 - .01: return worldB(p, t, d)
    worldC(p, t, d); g = ramp(t, 64.62, 65.12)
    if g > 0: z, x, y, _ = camC(t); X, Y = W / 2 + (EYE[0] - x) * z, H / 2 + (EYE[1] - y) * z; m = es(g); X += (540 - X) * m; Y += (960 - Y) * m; iris(p, blob(X, Y, 24 * math.exp(4.1 * ei(g, 1.3)), .15), g, lambda: worldN(p, t, d), 6 + 26 * g, (150, 112, 48))
# ---- world N : what the lens shows
camN = CAM((64.6, 1.5, 300, 960), (65.5, 1.35, 480, 940), (66.4, 1.2, 760, 930), (67.1, .78, 560, 900), (68.5, .86, 540, 880), (70.3, 1.0, 540, 880))
FLOW = [skia.PathMeasure(path([(-600, 10), (-420, 10 + s * 40), (-260, s * 150), (-60, s * 210 + 30), (140, s * 170), (330, s * 110), (460, 20), (600, 10)]), False) for s in (-1, .25, 1)]
Q_TW = path([(540 + (120 + 470 * (k / 40)) * math.cos(k * .62 - 2), 820 + (160 + 620 * (k / 40)) * math.sin(k * .62 - 2)) for k in range(41)]); M_TW = skia.PathMeasure(Q_TW, False)
def worldN(p, t, d):
    c = p.c; J = jit(d, 'N'); shot(c, camN(t)); c.drawImage(B_BK, -1400, -700, SO); m = es(ramp(t, 66.55, 67.2)); p.put(S_re3, 100, 1450, 1.2, -12 + J(.1), 12); u = back(ramp(d, 66.5, 67.1), 1.); p.put(S_bl3, 1000 + (1 - u) * 1400, 360, 1, 10 + J(.1), 12)
    if d > 66.5: p.put(LUNGS, 540 + J(.6), 820 + (1 - u) * 1700 + J(.6), 1.02 * (1 + .015 * math.sin(d * 2.6)), .8 * math.sin(d), 24)
    sc = 1.55 + (.40 - 1.55) * m; c.save(); c.translate(540 + 210 * m + J(.5), 950 + 20 * m + J(.5)); c.rotate(2.2 * math.sin(d * .9) + 6 * m); c.scale(sc, sc); p.put(NET, 0, 0, 1, 0, 24)
    for i, pm in enumerate(FLOW):
        for k in range(7): f = ((d - 60) * .26 + k / 7 + i * .05) % 1; x, y, _ = at(pm, f); p.put(CELL[int(f > .5)], x + 7 * math.sin(k * 9 + d * 4), y + 7 * math.cos(k * 4 + d * 5), .72 + .1 * math.sin(k * 5), d * 100 + k * 50, 7)
    c.restore(); f = es(ramp(d, 68.45, 69.8))
    if f > 0: sew(p, Q_TW, M_TW, f * .999, RED, 19)
    c.restore()
def sceneD(p, t, d):                                # the sheet turns over: a twist, then the centuries
    c = p.c; g = es(ramp(d, 69.66, 70.16)); a = math.pi * g; k = math.cos(a)
    if g < 1: c.drawImage(BG[0], -610, -690, SO)
    back_ = lambda q: (q.c.drawImage(B_RD, -900, -500, SO), q.put(S_m2, 980, 300, 1, 12, 10), q.put(S_b2, 0, 1500, 1, 30, 10), popb(q, RAYS, 540, 900, 1.5, d * 8, d, 69.9, 0))
    if k > 0: im = grab(lambda q: worldN(q, min(t, 70.2), d))
    else: im = None
    c.save(); z = 1 - .16 * math.sin(a) + .05 * ramp(t, 70.2, 72); c.translate(W / 2, H / 2 + 5 * hits(t, T_C)); c.skew(0, .12 * math.sin(a) * (1 if k > 0 else -1)); c.scale(max(.01, abs(k)) * z, z); c.translate(-W / 2, -H / 2)
    if g < 1: c.drawRect(skia.Rect.MakeLTRB(20, 30, W + 20, H + 30), skia.Paint(Color=col((20, 10, 5), .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24))); c.drawRect(skia.Rect.MakeLTRB(-12, -12, W + 12, H + 12), skia.Paint(Color=col((247, 242, 230))))
    if im: c.drawImage(im, 0, 0)
    else: c.save(); c.clipRect(skia.Rect.MakeWH(W, H)); back_(p); c.restore()
    for i, (q_, tp) in enumerate(zip(CENT, T_C)): q = rnd('ce', i); slam(p, q_, 540 + q.uniform(-40, 40), 860 + q.uniform(-30, 30), 1.04, q.uniform(-9, 9), d, tp)
    c.restore()
# ---- world E : 1924
camE = CAM((72.1, 1.0, 540, 960), (73.4, 1.07, 540, 930), (74.3, 1.0, 540, 960), (75.9, 1.1, 540, 930), (76.9, .92, 540, 930), (77.75, 1.0, 540, 900), (78.3, 1.0, 540, 900))
def worldE(p, t, d):
    c = p.c; J = jit(d, 'E'); g = ramp(t, 77.72, 78.25); z, x, y, r = camE(t); z *= math.exp(1.2 * ei(g, 1.6)); m = es(g); shot(c, (z, x, y + (690 - y) * m, r), hits(t, (72.12,))); c.drawImage(B_CR, -1300, -1000, SO); p.put(S_b2, 1020, 560, 1.2, 9 + J(.1), 10); p.put(S_red, 60, 1560, 1, -14 + J(.1), 10)
    bit(p, S_m2, 160, 620, 1.1, 14, d, 73.3, -900, 0, 20, 10, J=J); popb(p, D_bm, 560, 560, 1, J(.3), d, 73.35); bit(p, LIB, 540, 760, .84, .3 * math.sin(d), d, 76.25, 0, 1700, 4, 22, .7, 1., J)
    m2 = es(ramp(d, 73.3, 73.85)); o = ei(ramp(d, 76.2, 76.6), 2); slam(p, C1924, 540 - 285 * m2 - 800 * o, 830 - 500 * m2, 1.08 - .6 * m2, -2 - 7 * m2 + 2 * math.sin(d * 2), d, 72.12, 2.2)
    u = ramp(d, 73.45, 74.9); st = (d - 73.45) * 9; w = (1 - ramp(d, 74.7, 75.1)); k = es(ramp(t, 76.2, 77.0)); sc = .86 - .24 * k - .05 * m
    if d >= 73.4 and g <= .35: p.put(BACK, -420 + 960 * eo(u, 1.6) + J(.6), 1000 + 200 * k - abs(math.sin(st)) * 30 * w + J(.6), sc, 4.5 * math.sin(st) * w + .9 * math.sin(d * 1.6), 26)
    c.restore(); return 540, H / 2 + (765 - (y + (690 - y) * m)) * z, z
def sceneEF(p, t, d):
    X, Y, z = worldE(p, t, d); g = ramp(t, 77.72, 78.25)
    if g > 0: w, h = 62 * math.exp(2.9 * ei(g, 1.4)), 110 * math.exp(2.9 * ei(g, 1.4)); q = skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(X - w, Y - h, X + w, Y + h * 3), w, w); iris(p, q, g, lambda: worldF(p, t, d), 6 + 12 * g); e = ei(ramp(g, .35, 1), 1.5); p.put(BACK, X, H / 2 + (1200 - (765 - (Y - H / 2) / z)) * z + 1300 * e, (.62 - .05 * es(g)) * z * (1 + .25 * e), .9 * math.sin(d * 1.6), 26)   # he stands before the door and walks in
# ---- world F : the manuscript in Berlin
camF = CAM((77.7, 1.25, 560, 860), (78.5, 1.0, 540, 940), (80.9, 1.1, 540, 900), (81.8, 1.05, 540, 920), (82.6, 1.32, 500, 780, 8), (83.35, 1.28, 510, 810, 5), (83.9, 1.0, 540, 930), (85.1, 1.08, 540, 920))
def worldF(p, t, d):
    c = p.c; J = jit(d, 'F'); shot(c, camF(t), hits(t, (78.3, 81.36, 83.44))); c.drawImage(B_BL, -1400, -900, SO); p.put(S_re3, 120, 1500, 1.1, -12 + J(.1), 12); p.put(S_m2, 1080, 260, 1, 12 + J(.1), 12); p.put(BOOKS, 310 + J(.5), 250, .8, -4, 22); bit(p, SCROLL, 900, 330, .62, 16 + 2 * math.sin(d * 1.5), d, 78.0, 200, -900, 60, 22, J=J)
    u = back(ramp(d, 78.15, 78.6), 1.); p.put(MANUS, 540 + J(.6), 860 + (1 - u) * 1500 + J(.6), .63, 1.0 * math.sin(d * 1.1) + (1 - u) * 14, 30)
    for i in range(5):                              # a red thread follows the lines he is reading
        f = es(ramp(d, 81.8 + i * .27, 82.2 + i * .27)); x0, y0 = 462, 640 + i * 42
        if f > .01: p.thread([(x0, y0), (x0 - 130 * f, y0 + 22 * f - 3), (x0 - 260 * f, y0 + 44 * f)], 8, RED, 4)
    if d >= 81.36: k = min(2, int((d - 81.36) * 12 + .01)); p.put(ST_BER, 715, 640, (1.4, .84, .82)[k], -12, (26, 0, 0)[k])
    slam(p, PAGES[-1], 560, 790, .86, -4 + 1.2 * math.sin(d * 2), d, 83.44, 1.9); c.restore()
# ---- world G : two doctors, seven hundred years
camG = CAM((84.5, 1.16, 540, 900), (85.5, 1.0, 540, 950), (86.9, 1.06, 540, 930), (87.6, 1.4, 400, 790), (89.3, 1.55, 410, 800), (89.75, 1.52, 420, 800), (90.35, 1.4, 760, 800), (91.5, 1.5, 750, 780))
Q_GG = path([(-60, 1150), (150, 1240), (330, 1180), (540, 1210), (760, 1170), (930, 1240), (1160, 1120)])
def worldG(p, t, d):
    c = p.c; J = jit(d, 'G'); shot(c, camG(t), hits(t, (86.1, 89.22))); c.drawImage(B_MU, -1400, -900, SO); p.put(SPLIT, 1180, 940, 1, 4, 14); u = lambda a: es(ramp(d, a, a + .5))
    popb(p, RAYS, 800, 560, .66 + .3 * u(90.3), d * 6 // .5 * .5, d, 90.2, 0); popb(p, D_big, 285, 560, .68, J(.3), d, 84.9); popb(p, D_bm, 800, 560, .66, J(.3), d, 85.0)
    bit(p, NAF, 285, 830, .46, 1.2 * math.sin(d * 1.3), d, 84.8, -700, 0, -12, 24, J=J); bit(p, BACK, 800, 890, .6, 1.2 * math.sin(d * 1.1 + 1), d, 85.0, 700, 0, 12, 24, J=J); f = es(ramp(d, 85.4, 86.3))
    if f > .01: p.thread(Q_GG, 17, RED, 8, f)
    u_ = back(ramp(d, 87.3, 87.75), 1.3)
    if d > 87.3:                                    # what everyone believed
        c.save(); c.translate(560, 600 - 40 * (1 - u_)); c.rotate(7 + 2 * math.sin(d * 2)); c.scale(.2 * max(.05, u_), .2 * max(.05, u_)); p.put(CH, 0, 0, 1, 0, 14); [p.put(PILL[k], (SL + SR) / 2 / CS - CC[0] / CS, (SY[k] - CC[1]) / CS, .9, 0, 3) for k in range(5)]; [p.put(TAPE[i], 0, 330, (3.2, 2.5)[min(1, int((d - q) * 12 + .01))], (44, -44)[i], 8) for i, q in enumerate((89.22, 89.38)) if d >= q]; c.restore()
    bit(p, MANUS, 800, 930, .30, -4 + 2 * math.sin(d * 2), d, 90.2, 0, 900, 20, 26, J=J); c.restore()
SPLIT = sk(torn(1180, 2700, BLUE, 540, 9, 12))
# ---- the board : the whole story on one table, with one piece missing
def board(p, d, lit=0):
    c = p.c; J = jit(d, 'H'); p.put(S_red, 300, 250, 1, -8, 10); p.put(S_b2, 1030, 1150, 1, 10, 10); p.put(S_m2, 60, 1330, 1, 12, 10)
    p.put(LUNGS, 250 + J(.5), 330, .42, -6 + 1.2 * math.sin(d * 1.3), 18); b = beatA(50 + d % 2.76 - .05); p.put(CH, 845 + J(.5), 370, .31 * (1 + .03 * b), 6, 18); p.put(GAL, 110, 860, .27, -7 + 1.5 * math.sin(d), 16); p.put(MICRO, 975, 900, .4, 7 + 1.5 * math.sin(d * 1.2), 16); p.put(NET, 215, 1215, .31, d * 7, 16); p.put(MANUS, 850, 1235, .29, 5 + math.sin(d * 1.4), 18); p.put(BOOKS, 550, 1290, .36, -3, 16)
Q_BO = path([(-60, 620), (120, 560), (300, 560), (480, 430), (700, 440), (860, 620), (985, 740), (1000, 1010), (860, 1100), (640, 1180), (420, 1150), (250, 1060), (130, 1010), (60, 1120), (-60, 1180)])
camH = CAM((91.0, 1.9, 540, 800), (91.7, 1.6, 420, 560), (92.3, 1.55, 760, 560, -3), (93.0, 1.5, 760, 1040, 3), (93.7, 1.3, 540, 960))
def sceneH(p, t, d):
    c = p.c; shot(c, camH(t)); c.drawImage(BG[0], -610, -690, SO); board(p, d); p.thread(Q_BO, 14, RED, 7, max(.01, es(ramp(d, 91.3, 92.9)))); g = es(ramp(t, 91.1, 91.6)); im = grab(lambda q: worldG(q, min(t, 91.6), d)); z0, x0, y0, r0 = camH(t); k = (1 - g) / z0 + g * .25; c.translate(x0 + (540 - x0) * g, y0 + (790 - y0) * g); c.rotate(-r0 * (1 - g) - 4 * g); c.scale(k, k); c.translate(-W / 2, -H / 2); w = 34 * g
    if g > 0: c.drawRect(skia.Rect.MakeLTRB(20, 40, W + 40, H + 60), skia.Paint(Color=col((20, 10, 5), .45 * min(1, g * 4)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))); c.drawRect(skia.Rect.MakeLTRB(-w, -w, W + w, H + w), skia.Paint(Color=col((247, 242, 230))))
    c.drawImage(im, 0, 0, SO); c.restore()
# ---- world I : what science is
camI = CAM((93.2, 1.0, 540, 960), (94.7, 1.08, 540, 920), (96.2, 1.15, 540, 860), (96.9, 1.0, 540, 950), (98.0, 1.2, 540, 860), (98.9, 1.35, 540, 880), (99.2, 1.25, 540, 880, -4), (100.6, 1.1, 540, 900, -3), (101.6, 1.18, 540, 890, 0))
def worldI(p, t, d):
    c = p.c; J = jit(d, 'I'); shot(c, camI(t), hits(t, (94.0, 94.82, 96.55, 99.0, 99.06)) * 1.6); c.drawImage(B_MU, -1400, -900, SO); p.put(S_bl3, 1000, 300, 1, 12 + J(.1), 12); p.put(S_red, 100, 1560, 1, -12 + J(.1), 12)
    f = ei(ramp(d, 96.5, 97.1), 1.8)
    if f < 1:
        popb(p, D_big, 540, 480, .85, J(.3), d, 94.3)
        for i, (x, y, r, tq) in enumerate(((560, 1180, 2, 93.55), (520, 930, -4, 94.0))): bit(p, BOOKS, x + f * 700 * (i + 1), y + f * 1500, .66, r + f * 90 * (i + 1) + (1.5 * math.sin(d * 4) * i), d, tq, 0, -1500, 12, 20, .4, .6)
        bit(p, GAL, 530 + f * 1300, 480 + f * 900, .52, 2.5 * math.sin(d * 3) + f * 150, d, 94.35, 0, -1400, -12, 24, .45, .8, J)
    if d > 96.6:
        u = back(ramp(d, 96.65, 97.3), 1.); c.save(); c.translate(540 + J(.6), 740 + (1 - u) * 1500); c.rotate(.9 * math.sin(d * 1.4)); hb = .02 * beatA(50 + d % 2.76); c.scale(.95 + hb, .95 + hb)
        def heart(s=20): p.put(CH, 0, 0, CS, 0, s)
        heart(); v = back(ramp(d, 97.4, 97.95), 1.2); sx, sy = (1 - v) * 900 + 30 * math.sin(d * 2), 190 + (1 - v) * 700 + 90 * math.sin(d * 1.5); R = 165
        if d > 97.4: q = skia.Path(); q.addCircle(sx, sy, R); c.save(); c.clipPath(q, True); c.translate(sx, sy); c.scale(1.7, 1.7); c.translate(-sx, -sy); heart(0); c.restore(); p.put(GLS, sx, sy, R / 318, -8 + 5 * math.sin(d * 1.9), 34, pivot=(412, 409))
        c.restore()
        for i, (x, y, r, tq) in enumerate(((170, 330, -14, 99.65), (920, 420, 16, 99.9), (140, 980, 12, 100.25), (940, 1060, -12, 100.5))): popb(p, X8, x, y + 10 * math.sin(d * 3 + i), .44, r + 5 * math.sin(d * 2.4 + i * 2), d, tq)
    c.restore()
def sceneI(p, t, d):
    g = ei(ramp(d, 93.18, 93.5), 1.5)
    if g < 1: sceneH(p, t, d); p.c.save(); p.c.translate(0, -2150 * (1 - g)); p.put(EDGE, 540, 960, 1.05, 2 * (1 - g), 30); p.c.clipRect(skia.Rect.MakeLTRB(0, -60, W, H)); worldI(p, t, d); p.c.restore()
    else: worldI(p, t, d)
# ---- 101.5 : the picture is complete
PIC = None
def pic():
    global PIC
    if PIC is None: PIC = grab(lambda q: (q.c.drawImage(BG[1], -610, -690, SO), q.put(RAYS, 540, 760, .72, 0, 0), q.put(D_blue, 540, 760, .68, 0, 12), q.put(NAF, 545, 880, .42, 1.5, 24)))
    return PIC
camJ = CAM((101.4, 1.22, 540, 860), (102.6, 1.08, 540, 850), (103.1, 1.1, 540, 860), (END, .97, 540, 905))
def sceneJ(p, t, d):
    c = p.c; shot(c, camJ(t), hits(t, (102.88,)) * 1.5); c.drawImage(BG[0], -610, -690, SO); board(p, d); q = blob(PX, PY, PR); u = ramp(d, 102.1, 102.88)
    c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((28, 20, 18)))); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14, Color=col((247, 242, 230)))); p.thread(Q_BO, 14, RED, 7, max(.01, es(ramp(d, 101.5, 102.6))))
    if u < 1: popb(p, X8, PX, PY - 10, .8 * (1 - ei(ramp(d, 102.45, 102.7), 2) * .95), 5 * math.sin(d * 5), d, 101.55)
    if u > 0: m = es(u); k = 1 + .9 * (1 - m); b = .018 * beatA(50 + (d - 102.9) % 1.84) * (u >= 1); piece(c, pic(), PX + (1 - m) * 900, PY + (1 - m) * 700, (1 - m) * 60 + (1.2 * math.sin(d * 1.5) if u >= 1 else 0), k + b, 12 + 110 * (1 - m))
    f = es(ramp(d, 102.95, 103.9))
    if f > 0: a = skia.Path(); a.addArc(skia.Rect.MakeLTRB(PX - 352, PY - 352, PX + 352, PY + 352), 130, 359 * f); p.thread(a, 17, RED, 9)
    c.restore()
def scene(p, t, d):
    if t < 53.05: sceneA(p, t, d)
    elif t < 65.12: sceneBC(p, t, d)
    elif t < 69.66: worldN(p, t, d)
    elif t < 72.12: sceneD(p, t, d)
    elif t < 78.25: sceneEF(p, t, d)
    elif t < 84.54: worldF(p, t, d)
    elif t < 91.08:
        worldG(p, t, d)
        if d < 85.1: tear(p, grab(lambda q: worldF(q, t, 84.5)), d, 84.5, .55)
    elif t < 93.18: sceneH(p, t, d)
    elif t < 101.48: sceneI(p, t, d)
    else:
        sceneJ(p, t, d)
        if d < 102: tear(p, grab(lambda q: worldI(q, 101.5, 101.42)), d, 101.42, .55)
def frame(t):
    if t < T0 - 1e-6: return F.frame(t)
    p = sheet(); c = p.c; d = math.floor(t * 12 + 1e-6) / 12; dr = 6 * math.sin(t * 1.3); scene(p, t, d)
    for i, (im, x, y, r, a, b, k) in enumerate(TXT):
        if a <= t < b + .4: slap(p, im, x + dr, y, r, d, a, b, 40 + i, k)
    c.drawImage(GRAIN[int(t * 12) % 4], 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.4)); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .45), 1250, [0, 0, col((60, 30, 10), .17)], [0, .55, 1]))); return p.arr()
def sound():
    import sound as S; mix = S.mix; S.mix = lambda *a: None; F.DUR = END; F.sound(); C = S.cue; n = S.nz; TT = S.T
    paper = lambda d=.28: S.bp(n(d), 1200, 9000) * np.abs(S.bp(n(d), 20, 90)) * np.linspace(1, 0, int(d * S.SR)) ** 1.2; tap = lambda: S.thud()[:12000] * .6 + S.bp(n(.25), 900, 6000) * np.exp(-TT(.25) / .018) * .5; zip_ = lambda d: S.bp(n(d), 2500, 8000) * np.sin(np.pi * np.linspace(0, 1, int(d * S.SR))) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 70 * TT(d)))
    def tear_(d): e = np.linspace(0, 1, int(d * S.SR)); return S.bp(n(d), 900, 10000) * (np.abs(S.bp(n(d), 30, 160)) * 4 + .15) * np.sin(np.pi * e ** .6)
    for i, (_, x, y, r, a, b, k) in enumerate(TXT):
        if a > T0: C(a, tap(), -16)
        if T0 < b < 200: C(b, paper(.33), -22, -.3)
    for t, d, db, pn in ((32.3, .8, -24, .3), (39.95, .7, -24, -.3), (52.45, .7, -16, 0), (56.6, .8, -24, .3), (64.55, .7, -16, 0), (66.5, .7, -21, 0), (69.6, .6, -15, 0), (77.65, .7, -16, 0), (87.0, .7, -24, -.3), (89.75, .6, -24, .3), (91.05, .6, -20, 0), (102.1, .8, -20, .4)): C(t, S.air(d), db, pn)
    for t, d, db, pn in ((34.35, .35, -25, -.3), (42.35, 1.2, -23, 0), (45.2, 1.6, -23, 0), (57.5, 2.6, -28, 0), (68.45, 1.4, -21, 0), (81.8, 1.4, -24, -.2), (85.4, .9, -24, 0), (91.3, 1.5, -26, 0), (101.5, 1.1, -25, 0), (102.95, .95, -22, 0)): C(t, zip_(d), db, pn)
    for t, d, db, pn in ((32.15, .6, -21, .4), (42.6, .6, -21, 0), (63.15, .6, -19, 0), (63.95, .5, -21, .4), (73.3, .5, -22, -.3), (76.25, .7, -20, 0), (78.0, .4, -23, .4), (78.15, .5, -19, 0), (84.8, .5, -22, -.4), (85.0, .5, -22, .4), (90.2, .5, -21, .2), (93.15, .5, -15, 0), (96.5, .7, -17, .3), (96.65, .6, -21, 0), (97.4, .5, -23, .5)): C(t, paper(d), db, pn)
    for t in (33.66, 33.83, 89.22, 89.38): C(t, tear_(.16), -16)
    for t in (34.68, 35.2): C(t, S.wood(225), -14, -.1); C(t, S.click(1400), -22)
    for k in range(5): C(36.26 + k * .11, S.pop(540 - 45 * k), -21); C(35.7 + k * .05, S.click(700 + 60 * k), -23); C(37.35 + k * .07, S.pop(700 - 40 * k), -27)
    for b in np.arange(37.95, 51.2, .92): C(b, S.thud(), -18); C(b + .25, S.thud(), -22)
    C(51.37, zip_(.55), -20); C(51.92, tear_(.4), -13); C(52.02, S.pop(330), -18); C(55.0, S.pop(420), -21, .4)
    for i, t in enumerate(T_H): C(t, paper(.25), -16); C(t, tap(), -16 + i); C(t, S.thud(), -16 + 2 * i)
    C(63.95, S.glass(1300), -30, .4)
    for i in range(14): C(65.1 + i * .22 + .05 * (i % 3), S.pop(600 + 70 * (i * 5 % 4)), -32, (i % 3 - 1) * .5)
    for i, t in enumerate(T_C): C(t, paper(.2), -17, (-1) ** i * .25); C(t, tap(), -18 + .4 * i)
    C(72.12, S.thud(), -9); C(72.12, tap(), -12)
    for i in range(5): C(73.62 + i * .349, S.thud(), -21, -.5 + .12 * i); C(73.62 + i * .349, S.click(500), -28, -.5 + .12 * i)
    C(78.35, S.thud(), -14); C(81.36, S.thud(), -8); C(81.36, tap(), -11); C(83.44, S.thud(), -11); C(83.44, paper(.25), -15); C(84.5, tear_(.7), -12)
    C(90.3, S.glass(1700), -28); C(93.95, S.thud(), -13); C(94.35, S.thud(), -14); C(97.1, S.thud(), -12); C(99.0, S.thud(), -7); C(99.0, tap(), -11)
    for i, t in enumerate((99.65, 99.9, 100.25, 100.5)): C(t, S.pop(400 + 80 * i), -20, (-.4, .4, -.4, .4)[i])
    C(101.42, tear_(.7), -12); C(101.55, S.pop(330), -20); C(102.88, S.thud(), -8); C(102.88, tap(), -11); C(103.0, S.glass(1500), -26); mix(O + 'film2.wav', END)
if __name__ == '__main__':
    m = sys.argv[1]; D_ = O + 'film/'; noise.cache_clear(); import gc; gc.collect(); gc.freeze(); N = 4
    def par(f, jobs):                               # the cut-outs are loaded once, then shared by forked workers
        kids = []
        for w in range(N):
            k = os.fork()
            if not k:
                try: [f(j) for j in jobs[w::N]]; os._exit(0)
                except BaseException: import traceback; traceback.print_exc(); os._exit(1)
            kids.append(k)
        assert not any([os.waitpid(k, 0)[1] for k in kids])
    if m == 'still':
        T = sys.argv[3:]; tmp = O + 'st/'; os.makedirs(tmp, exist_ok=True); par(lambda j: np.save(f'{tmp}{j}.npy', cv2.resize(frame(float(T[j])), (432, 768), interpolation=cv2.INTER_AREA)), list(range(len(T)))); r = [np.load(f'{tmp}{j}.npy') for j in range(len(T))]; k = 8; r += [r[0] * 0] * (-len(r) % k); rows = [np.hstack(r[i:i + k]) for i in range(0, len(r), k)]
        for i in range(0, len(rows), 3): cv2.imwrite(f'{O}{sys.argv[2]}{i // 3}.jpg', np.vstack(rows[i:i + 3])[..., ::-1])
    elif m == 'sound': sound()
    else: par(lambda i: cv2.imwrite(f'{D_}{i:04d}.jpg', frame(i / FPS)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97]), list(range(int(sys.argv[2]), int(sys.argv[3]))))
