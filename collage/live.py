"""Making-of teaser: one hand runs everything.  3D camera, motion blur, depth of field.  live.py still t.. | render"""
from kit import *
import math, json, subprocess, gc
O = ROOT + '/build/collage/'; FPS, DUR = 30, 10.6; VW, VH = 1920, 1080; BLK = (18, 17, 19); RED, YEL, BLU, CRM = (206, 34, 34), (246, 186, 44), (28, 84, 122), (250, 244, 230)
def ramp(t, a, b): return max(0., min(1., (t - a) / (b - a)))
es = lambda u: u * u * (3 - 2 * u); eo = lambda u, p=3: 1 - (1 - u) ** p; ei = lambda u, p=3: u ** p; eio = lambda u: 16 * u ** 5 if u < .5 else 1 - (-2 * u + 2) ** 5 / 2
def back(u, s=1.9): u -= 1; return u * u * ((s + 1) * u + s) + 1
def spring(u, f=3.2, k=6.): return 1 - math.exp(-k * u) * math.cos(f * 2 * math.pi * u) if u > 0 else 0.
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear); PT = lambda c, a=1., **k: skia.Paint(AntiAlias=True, Color=col(c, a), **k)
# ---- images
def surf(w, h, f): s = skia.Surface(int(w), int(h)); c = s.getCanvas(); c.clear(0); f(c); return s.makeImageSnapshot().withDefaultMipmaps()
def rr(w, h, r, x=0, y=0): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
def rgb(p, w, h):
    a = cv2.imread(p, -1); al = a[..., 3:] / 255. if a.shape[2] == 4 else 1.; a = (a[..., :3] * al + 236 * (1 - al)).astype('u1'); k = max(w / a.shape[1], h / a.shape[0]); a = cv2.resize(a, None, fx=k * 1.001, fy=k * 1.001, interpolation=cv2.INTER_AREA); y = int((a.shape[0] - h) * .3); x = (a.shape[1] - w) // 2; return sk(cv2.cvtColor(a[y:y + h, x:x + w], cv2.COLOR_BGR2RGBA))
class Pic:
    """an image with two out-of-focus copies"""
    def __init__(s, im, dof=True):
        s.w, s.h = im.width(), im.height(); s.v = [(im, 0)]
        for b in (5, 14) if dof else (): p = b * 3; s.v.append((surf(s.w + 2 * p, s.h + 2 * p, lambda c: c.drawImage(im, p, p, LIN, skia.Paint(ImageFilter=skia.ImageFilters.Blur(b, b)))), p))
def word(t, z, k, f=None): w = Word(t, f or DISPLAY, z, None); b = w.path().computeTightBounds(); return surf(b.width() + 24, b.height() + 24, lambda c: (c.translate(12 - b.left(), 12 - b.top()), c.drawPath(w.path(), PT(k))))
def put_ar(c, t, x, y, z, k, al='r', f=None): w = Word(t, f or SANS, z, None); b = w.path().computeTightBounds(); c.save(); c.translate(x - {'r': b.right(), 'c': b.centerX(), 'l': b.left()}[al], y); c.drawPath(w.path(), PT(k)); c.restore(); return b.width()
def photo(n, w=420, h=560): i = rgb(f'{O}u/{n}.webp', w, h); return Pic(surf(w, h, lambda c: (c.clipRRect(rr(w, h, 30), True), c.drawImage(i, 0, 0), c.drawRRect(rr(w, h, 30), PT(CRM, .35, Style=skia.Paint.kStroke_Style, StrokeWidth=3)))))
WALL = [photo(n, 420, h) for n, h in ((9, 600), (5, 500), (7, 420), (16, 540), (25, 600), (17, 560), (18, 600), (13, 460), (11, 560), (10, 600), (15, 440), (8, 560))]
LK = cv2.cvtColor(cv2.imread(O + 'kit/layers/ibn_alnafis.png', -1), cv2.COLOR_BGRA2RGBA); LAY = [Pic(sk(cv2.cvtColor(cv2.imread(f'{O}kit/layers/{n}.png', -1), cv2.COLOR_BGRA2RGBA)), False) for n in ('bg', 'paper_red', 'paper_yellow', 'rays', 'disc_blue', 'ibn_alnafis', 'text')]
@functools.lru_cache(60)
def film(i):
    a = sk(cv2.cvtColor(cv2.resize(cv2.imread(f'{O}film/{i:04d}.jpg'), (648, 1152), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA)); return Pic(surf(648, 1152, lambda c: (c.clipRRect(rr(648, 1152, 46), True), c.drawImage(a, 0, 0), c.drawRRect(rr(648, 1152, 46), PT(CRM, .5, Style=skia.Paint.kStroke_Style, StrokeWidth=4)))), False)
def bubble(t, me=True, z=62):
    w = Word(t, SANS, z, None); b = w.path().computeTightBounds(); W_, H_ = b.width() + z * 1.5, z * 2.1
    def f(c):
        k = BLK if me else CRM; c.drawRRect(rr(W_, H_, H_ * .42, 20, 4), PT(k)); q = skia.Path(); x = 20 + W_ if me else 20; s = 1 if me else -1; q.moveTo(x - s * 46, H_ * .6); q.quadTo(x - s * 6, H_ * .9, x + s * 16, H_ + 2); q.quadTo(x - s * 40, H_ + 10, x - s * 76, H_ * .96); q.close(); c.drawPath(q, PT(k)); c.translate(20 + W_ / 2 - b.centerX(), 4 + H_ * .5 - b.centerY()); c.drawPath(w.path(), PT(CRM if me else BLK))
    return Pic(surf(W_ + 40, H_ + 16, f))
# ---- camera
def rot(y=0., p=0., r=0.):
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
class Cam:
    F = 1500.
    def __init__(s, x=0, y=0, z=-1500, yaw=0., pitch=0., roll=0., focus=1500.): s.p = np.array([x, y, z], float); s.R = rot(yaw, pitch, roll).T; s.focus = focus
    def quad(s, P, w, h, R):
        q = (np.array([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]) @ R.T + np.array(P, float) - s.p) @ s.R.T
        return None if q[:, 2].min() < 60 else (np.column_stack([VW / 2 + q[:, 0] / q[:, 2] * s.F, VH / 2 + q[:, 1] / q[:, 2] * s.F]), q[:, 2].mean())
def card(c, cam, pic, P, sc=1., R=None, op=1., dof=True):
    R = np.eye(3) if R is None else R; Q = cam.quad(P, pic.w * sc, pic.h * sc, R)
    if Q is None or op <= 0: return
    q, z = Q
    if q[:, 0].max() < -60 or q[:, 0].min() > VW + 60 or q[:, 1].max() < -60 or q[:, 1].min() > VH + 60: return
    e = abs(1 / z - 1 / cam.focus) * cam.focus; l = 0 if not dof or len(pic.v) == 1 else int(e > .28) + int(e > .75); im, p = pic.v[l]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (pic.w, 0), (pic.w, pic.h), (0, pic.h)]), np.float32(q)); c.save(); c.concat(skia.Matrix.MakeAll(*[float(v) for v in M.ravel()])); c.drawImage(im, -p, -p, LIN, skia.Paint(Alphaf=op, AntiAlias=True)); c.restore()
def cards(c, cam, L):
    for a in sorted(L, key=lambda a: -((np.array(a[1], float) - cam.p) @ cam.R.T)[2]): card(c, cam, *a)
def bg(c, k, k2=None, x=.5, y=.4): c.drawRect(skia.Rect.MakeWH(VW, VH), skia.Paint(Shader=skia.GradientShader.MakeRadial((VW * x, VH * y), 1350, [col(k), col(k2 or tuple(v * .55 for v in k))])))
def hand(c, x, y, dn=0., s=2.4):
    """the pointer that runs the show"""
    c.save(); c.translate(x, y); k = s * (1 - .16 * dn); c.scale(k, k); q = skia.Path(); q.addPoly([skia.Point(*v) for v in ((0, 0), (0, 27), (6.5, 21), (11, 31), (15.5, 29), (11, 19.5), (19.5, 19))], True); c.save(); c.translate(3, 6); c.drawPath(q, PT((0, 0, 0), .4, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3))); c.restore(); J = dict(StrokeJoin=skia.Paint.kRound_Join); c.drawPath(q, PT(CRM, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=5, **J)); c.drawPath(q, PT(BLK)); c.restore()
def ring(c, x, y, u, k=CRM, r=420):
    if 0 < u < 1:
        for d in (0, .18): v = ramp(u, d, 1); c.drawCircle(x, y, r * eo(v), PT(k, (1 - v) * .9, Style=skia.Paint.kStroke_Style, StrokeWidth=26 * (1 - v) + 1))
def chip(t, k, tk): w = Word(t, SANS, 46, None); b = w.path().computeTightBounds(); return Pic(surf(b.width() + 76, 96, lambda c: (c.drawRRect(rr(b.width() + 76, 96, 48), PT(k)), c.translate(38 - b.left(), 48 - b.centerY()), c.drawPath(w.path(), PT(tk)))), False)
C_PIN, C_GPT, C_CLD = chip('بينتريست', CRM, RED), chip('شات جي بي تي', CRM, BLK), chip('كلود', CRM, BLU)
def title(c, im, x, y, sc, a=1., r=0., chp=None, cu=1.):
    if sc <= 0 or a <= 0: return
    c.save(); c.translate(x, y); c.rotate(r); c.save(); c.scale(sc, sc); c.drawImage(im, -im.width() / 2, -im.height() / 2, LIN, skia.Paint(Alphaf=a)); c.restore()
    if chp and cu > 0: i = chp.v[0][0]; c.translate(0, im.height() / 2 * sc + 80); c.scale(cu, cu); c.drawImage(i, -i.width() / 2, -i.height() / 2, LIN)
    c.restore()
TY = 'فيديو عن ابن النفيس'; T_BTN = word('يلا', 120, CRM); T_REF, T_SCN, T_CHAT, T_CLD = word('الريفرنس', 420, CRM), word('المشاهد', 420, CRM), word('ساعات من الرغي', 300, BLK), word('والنتيجة', 330, CRM)
# ---- A : type it, press it
BX, BY = 480, 560
def sA(c, t, cut=2.02):
    g = ei(ramp(t, 1.62, cut), 2.6); z = (1 + .10 * es(ramp(t, 0, 1.6))) * math.exp(2.9 * g); k = es(ramp(t, 1.60, 1.9)); fx, fy = 960 + (BX - 960) * k, 540 + (BY - 540) * k; bg(c, (44, 42, 48), BLK); c.save(); c.translate(960, 540); c.rotate(-3 * g); c.scale(z, z); c.translate(-fx, -fy); u = back(ramp(t, 0, .35), 1.4); c.save(); c.translate(960, 560); c.scale(.7 + .3 * u, .7 + .3 * u); c.translate(-960, -560)
    c.drawRRect(rr(1360, 230, 115, 280, 445), PT((66, 63, 70))); c.drawRRect(rr(1360, 230, 115, 280, 445), PT(CRM, .28, Style=skia.Paint.kStroke_Style, StrokeWidth=3)); n = int(len(TY) * ramp(t, .28, 1.05) + .01); x = 1560
    if n: x = 1560 - put_ar(c, TY[:n].rstrip() or TY[0], 1560, 590, 96, CRM) - 16
    if t % .4 < .22 or n < len(TY): c.drawRRect(rr(7, 110, 3, x - 7, 505), PT(RED))
    dn = es(ramp(t, 1.38, 1.46)) * (1 - ramp(t, 1.50, 1.6)); ho = es(ramp(t, 1.15, 1.35)); s = 1 + .06 * ho - .14 * dn; c.save(); c.translate(BX, BY); c.scale(s, s); c.drawRRect(rr(330, 180, 90, -165, -90), PT(RED)); c.drawImage(T_BTN, -T_BTN.width() / 2, -T_BTN.height() / 2, LIN, skia.Paint(Alphaf=1 - ramp(t, 1.62, 1.8))); c.restore(); ring(c, BX, BY, ramp(t, 1.46, 1.95)); c.restore(); c.restore()
    m = eio(ramp(t, .85, 1.34)); hand(c, 1500 + (BX + 30 - 1500) * m, 1180 + (BY + 30 - 1180) * m - 130 * math.sin(math.pi * m), dn) if t < 1.66 else None
# ---- B : a wall of references, one is picked and comes apart into layers
GRID = [(i, j) for i in range(-9, 10) for j in range(3)]; PK = (3, 1)
def sB(c, t):
    f = ramp(t, 1.8, 3.1); tr = -2500 + 3900 * (es(f) * .5 + eo(f, 2.4) * .5); pk = eio(ramp(t, 3.28, 3.85)); ex = eo(ramp(t, 3.72, 4.5), 3); bg(c, (196, 34, 32), (96, 10, 14)); cam = Cam(tr, 60 * math.sin(t * 2), -1500 - 1500 * (1 - eo(ramp(t, 1.8, 2.7), 3)) + 260 * pk, .5 * (1 - eo(ramp(t, 1.8, 3.0), 2)) - .10, 0, .10 * (1 - eo(ramp(t, 1.8, 2.9))), 1500); L = []
    for i, j in GRID:
        if (i, j) == PK: continue
        n = (i * 5 + j * 7) % 12; q = np.random.default_rng(i * 31 + j + 400); o = ei(ramp(t, 3.25 + q.uniform(0, .18), 3.9), 2); L.append((WALL[n], (i * 480 - 30 + (i * 480 - 1400) * o * 1.3, (j - 1) * 640 + (i % 2) * 190 - 90 + (j - 1) * o * 900 - 40 * math.sin(t * 1.5 + i), 90 * ((i * 7 + j * 3) % 5) + 1500 * o), 1., rot(.5 * o * (1 if i > 3 else -1), 0, .2 * o), 1 - ex))
    cards(c, cam, L)
    dk = ramp(t, 2.1, 2.3) * (1 - ramp(t, 2.85, 3.05))
    def ttl():
        if dk > 0: c.drawRect(skia.Rect.MakeWH(VW, VH), PT((70, 6, 10), .72 * dk))
        if t < 3.2: u = back(ramp(t, 2.22, 2.5), 1.6); o = ei(ramp(t, 2.84, 3.06), 2); title(c, T_REF, 960 - 2200 * o, 500, u * .92, 1, -3, C_PIN, back(ramp(t, 2.42, 2.68), 2))
    # the chosen picture: same spot on the wall, then it opens like a book of glass
    P0 = np.array([PK[0] * 480 - 30., 190 - 90., 0]); P1 = np.array([tr + 20., 10, -230.]); P = P0 + (P1 - P0) * pk; hov = es(ramp(t, 3.0, 3.18)) * (1 - ramp(t, 3.3, 3.4)); R = rot(-.72 * ex + .25 * math.sin(math.pi * pk), .12 * ex, 0)
    if ex <= 0: card(c, cam, WALL[0], P + (0, 0, -110 * hov), 1 + .06 * hov + .5 * pk, R); ttl()
    else:
        for i, p in enumerate(LAY): d = (i - 3) * 112 * ex; card(c, cam, p, P + R @ np.array([0, -12 * math.sin(t * 3 + i) * ex, -d]) + (70 * ex, 0, 0), .47 - .13 * ex, R, ramp(ex, 0, .12) if i else 1)
        u = back(ramp(t, 3.98, 4.25), 1.6); title(c, T_SCN, 385, 470, .5 * u, 1, 0, C_GPT, back(ramp(t, 4.15, 4.4), 2)) if u > 0 else None
    q = cam.quad(P0, 10, 10, np.eye(3)); m = es(ramp(t, 2.72, 3.1)); hx, hy = (q[0].mean(0) if q else (960, 540)); dn = es(ramp(t, 3.16, 3.22)) * (1 - ramp(t, 3.26, 3.34)); ring(c, hx, hy, ramp(t, 3.22, 3.7))
    if 2.6 < t < 3.75: o = ei(ramp(t, 3.4, 3.75), 2); hand(c, 1700 + (hx + 40 - 1700) * m + 700 * o, 1200 + (hy + 30 - 1200) * m + 500 * o, dn)
# ---- C : hours of chatting (the words are the real ones)
MSG = [('مش عايزك تبدا تنفيذ دلوقتي', 1, 4.62), ('حاضر', 0, 5.02), ('اعمل عينة بس 7 ثواني', 1, 5.28), ('قدامك قد ايه؟', 1, 5.55), ('حوالي 5 دقايق', 0, 5.78), ('لسه قد ايه؟', 1, 6.0), ('خلصت تقريبا', 0, 6.18), ('كمل للآخر بقا', 1, 6.34), ('جميل بس...', 1, 6.5), ('انت بتضحك عليا ولا ايه؟', 1, 6.7), ('خلاص فكك', 1, 7.02), ('عايز ستايل تاني!', 1, 7.2)]; BUB = [bubble(m, me, 70 if i in (0, 9) else 62) for i, (m, me, _) in enumerate(MSG)]
def sC(c, t):
    bg(c, (252, 200, 66), (236, 160, 26)); last = max([i for i, m in enumerate(MSG) if t >= m[2]] or [0]); sh = sum(math.exp(-(t - m[2] - .1) * 16) * math.sin((t - m[2]) * 95) * (1.6 if i in (0, 9) else 1) for i, m in enumerate(MSG) if 0 <= t - m[2] - .1 < .5); ou = ei(ramp(t, 7.72, 8.25), 2.2)
    u = back(ramp(t, 4.86, 5.14), 1.5); title(c, T_CHAT, 960, 185 + 5 * sh, .66 * u * (1 - ou), 1, -1.5); up = sum(194 * eo(ramp(t, m[2], m[2] + .2), 2) for i, m in enumerate(MSG) if i > 2) - 0; up = max(0, up); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0 if ou > 0 else 318, VW, VH)) if ou == 0 and t > 4.95 else None; c.translate(0, 7 * sh)
    for i, (m, me, t0) in enumerate(MSG):
        if t < t0: continue
        im = BUB[i]; a = ramp(t, t0, t0 + .13); k = (7 if i == 0 else 2.3) ** (1 - eo(a, 2)) * (1 - .07 * math.exp(-(t - t0 - .13) * 12) * math.sin(max(0, t - t0 - .13) * 40)); k *= 1.24; y = 480 + i * 194 - up; x = (1680 - im.w * .62) if me else (240 + im.w * .62); r = (2.2 if me else -2.2) * math.sin(i * 2.3) + 10 * (1 - a) * (1 if me else -1)
        if i == 0: f = es(ramp(t, 4.95, 5.15)); x, y, k = 960 + (x - 960) * f, 560 + (y - 560) * f, k * (1.3 - .3 * f)
        if ou: q = np.random.default_rng(i); dx, dy = x - 960, y - 560; x += (dx * 2.2 + q.uniform(-700, 700)) * ou; y += (dy * 2.4 - 200) * ou; k *= 1 + 2.6 * ou; r += q.uniform(-90, 90) * ou
        if -260 < y < 1400: c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); c.drawImage(im.v[0][0], -im.w / 2, -im.h / 2, LIN, skia.Paint(Alphaf=min(1, a * 3))); c.restore()
    c.restore()
# ---- D : and the film
def sD(c, t):
    a = eo(ramp(t, 7.9, 8.9), 3); bg(c, (38, 106, 150), (10, 34, 54), .36); k = t - 7.9; cam = Cam(-330 + 900 * (1 - a) - 40 * k, 30 * math.sin(k), -1500 - 1700 * (1 - a) + 70 * k, -.20 * (1 - a) + .06 * math.sin(k * .8), 0, .12 * (1 - a), 1500); L = []; H_ = max(0, int((t - 7.9) * 24))
    for i, (x, y, z, s0, ry) in enumerate(((-1500, -120, 900, 360, .5), (-820, 260, 620, 1500, .35), (-250, -260, 1300, 1830, .2), (620, -180, 1000, 2020, -.25), (1180, 220, 700, 1560, -.4), (1750, -60, 1200, 520, -.5))): L.append((film2_(s0 + H_), (x, y + 30 * math.sin(k * 1.4 + i), z), .8, rot(ry), .5))
    u = spring(ramp(t, 8.15, 9.6), 1.7, 6.5); L.append((film(min(2507, 806 + H_)), (-600, -5, 60), .74 * max(.01, u), rot(.30 - 1.5 * (1 - min(1, eo(ramp(t, 8.15, 8.8)))) + .05 * math.sin(k * 1.3), 0, 0))); cards(c, cam, L); w = back(ramp(t, 8.62, 8.9), 1.7); title(c, T_CLD, 1370, 480, w * .84, 1, -2, C_CLD, back(ramp(t, 8.85, 9.1), 2)) if w > 0 else None
@functools.lru_cache(200)
def film2_(i): a = cv2.cvtColor(cv2.resize(cv2.imread(f'{O}film/{i // 2 * 2:04d}.jpg'), (324, 576), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA); b = cv2.GaussianBlur(a, (0, 0), 3.2); im = sk(b); q = Pic(surf(648, 1152, lambda c: (c.clipRRect(rr(648, 1152, 46), True), c.scale(2, 2), c.drawImage(im, 0, 0, LIN))), False); return q
def draw(c, t):
    if t < 2.02: sA(c, t)
    if t >= 1.84 and t < 4.76:
        if t < 2.1:
            r = 90 + 1500 * ei(ramp(t, 1.84, 2.1), 1.5)
            q = skia.Path(); q.addCircle(960, 540, r); c.save(); c.clipPath(q, True); sB(c, t); c.restore()
        else: sB(c, t)
    if 4.62 <= t < 8.25:
        if t < 4.76: q = skia.Path(); q.addCircle(960, 540, 1250 * eo(ramp(t, 4.62, 4.76), 2)); c.save(); c.clipPath(q, True); sC(c, t); c.restore()
        else: sC(c, t)
    if 7.36 < t < 8.0: m = eo(ramp(t, 7.36, 7.62)); dn = es(ramp(t, 7.64, 7.7)) * (1 - ramp(t, 7.74, 7.8)); hand(c, 1900 - 900 * m, 1180 - 600 * m, dn, 3.2); ring(c, 990, 570, ramp(t, 7.70, 8.1), BLK, 700)
    if t > 7.86:
        g = ramp(t, 7.86, 8.25); q = skia.Path(); q.addCircle(980, 560, 1400 * ei(g, 1.7)); c.save(); c.clipPath(q, True) if g < 1 else None; sD(c, t); c.restore()
        if g < 1:
            c.save(); c.clipPath(q, True); sC_over(c, t); c.restore()
def sC_over(c, t): pass
VIG = None
def frame(t, n=11):
    acc = np.zeros((VH, VW, 3), 'f4')
    for k in range(n): s = skia.Surface(VW, VH); draw(s.getCanvas(), min(DUR - .001, t + k / n * .5 / FPS)); acc += s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    a = acc / n; l = cv2.resize(a, (480, 270), interpolation=cv2.INTER_AREA); l = cv2.GaussianBlur(np.clip(l - 150, 0, 255), (0, 0), 12); a = a + cv2.resize(l, (VW, VH)) * .22; fl = max(0, 1 - abs(t - 1.5) / .07) * .25 + max(0, 1 - abs(t - 7.74) / .07) * .35; a = a + (255 - a) * fl; return np.clip(a + np.random.default_rng(int(t * FPS)).normal(0, 2.2, (VH, VW, 1)), 0, 255).astype('u1')
def sound():
    import sound as S; C = S.cue; n = S.nz; TT = S.T; dn = lambda d=.3: np.sin(2 * np.pi * (46 * TT(d) + 90 * .05 * (1 - np.exp(-TT(d) / .05)))) * np.exp(-TT(d) / .12); hat = lambda: S.bp(n(.06), 7000, 15000) * np.exp(-TT(.06) / .014); clap = lambda: S.bp(n(.2), 900, 5000) * np.exp(-TT(.2) / .05)
    def riser(d): e = np.linspace(0, 1, int(d * S.SR)); return S.bp(n(d), 500, 9000) * e ** 2.5
    b = .36; t = 1.86; i = 0
    while t < DUR - .3:
        if not 7.3 < t < 7.8: C(t, dn(), -9 if i % 2 == 0 else -14); C(t + b / 2, hat(), -24, .2); (C(t, clap(), -17) if i % 2 else None)
        t += b; i += 1
    for k in range(18): C(.28 + k * .043, S.click(1100 + 130 * (k % 3)), -23, .2)
    for t in (1.46, 3.22, 7.7): C(t, S.click(1500), -10); C(t + .07, S.click(900), -14); C(t, S.thud(), -10)
    C(1.5, S.air(.6), -11); C(1.0, riser(.85), -17); C(2.22, S.thud(), -12); C(2.0, S.air(1.1), -17, -.4); C(3.3, S.air(.6), -14, .3); C(3.75, S.glass(1200), -19); C(4.0, S.thud(), -14); C(4.3, riser(.32), -16)
    for i, (m, me, t) in enumerate(MSG): C(t + .08, S.pop(520 if me else 760), -9 - (0 if i in (0, 9) else 3), .25 if me else -.25); C(t + .1, S.thud(), -10 if i in (0, 9) else -17)
    C(7.25, riser(.45), -14); C(7.74, S.air(.8), -9); C(8.2, S.thud(), -6); C(8.2, S.glass(900), -20); C(8.66, S.thud(), -12); S.mix(O + 'live.wav', DUR)
if __name__ == '__main__':
    gc.freeze(); N = 4
    def par(f, J):
        K = []
        for w in range(N):
            k = os.fork()
            if not k:
                try: [f(j) for j in J[w::N]]; os._exit(0)
                except BaseException: import traceback; traceback.print_exc(); os._exit(1)
            K.append(k)
        assert not any([os.waitpid(k, 0)[1] for k in K])
    if sys.argv[1] == 'still':
        T = [float(v) for v in sys.argv[2:]]; par(lambda j: np.save(f'{O}st/l{j}.npy', cv2.resize(frame(T[j], 3), (720, 405), interpolation=cv2.INTER_AREA)), list(range(len(T)))); r = [np.load(f'{O}st/l{j}.npy') for j in range(len(T))]; r += [r[0] * 0] * (-len(r) % 4); cv2.imwrite(O + 'live.jpg', np.vstack([np.hstack(r[i:i + 4]) for i in range(0, len(r), 4)])[..., ::-1], [1, 92])
    else:
        os.makedirs(O + 'live', exist_ok=True); par(lambda i: cv2.imwrite(f'{O}live/{i:04d}.jpg', frame(i / FPS)[..., ::-1], [1, 97]), list(range(int(DUR * FPS)))); sound()
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', O + 'live/%04d.jpg', '-i', O + 'live.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', O + 'live_v1.mp4'], check=True)
