"""Making-of, clean screen-showcase look: floating app windows, the finished video always beside them.  Style frames."""
from screens import *
WW, HH = 1920, 1080; AC = (226, 62, 52)
def stage(dark=0):
    p = Page.__new__(Page); p.w, p.h = WW, HH; p.sf = skia.Surface(WW, HH); p.c = p.sf.getCanvas(); a, b = (((52, 50, 54), (20, 20, 23)) if dark else ((247, 246, 243), (214, 212, 207))); p.c.drawRect(skia.Rect.MakeWH(WW, HH), skia.Paint(Shader=skia.GradientShader.MakeRadial((WW * .42, HH * .3), 1300, [col(a), col(b)]))); return p
def soft(p, im, x, y, persp=0., tilt=0., sc=1., r=26, sh=.38):
    """floating window; persp > 0 turns it round a vertical axis"""
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType) if hasattr(im, 'toarray') else im; h, w = a.shape[:2]; pad = 60; a = np.pad(a, ((pad, pad), (pad, pad), (0, 0))); c, s = math.cos(persp), math.sin(persp); D = 2600; P = []
    for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)): X, Z = u * c, u * s; Y = v; X, Y = X * math.cos(tilt) - Y * math.sin(tilt), X * math.sin(tilt) + Y * math.cos(tilt); k = D / (D + Z) * sc; P.append((x + X * k, y + Y * k))
    M = cv2.getPerspectiveTransform(np.float32([(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)]), np.float32(P)); b = a.astype('f4'); b[..., :3] *= b[..., 3:] / 255; b = cv2.warpPerspective(b, M, (WW, HH), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC); A = np.clip(b[..., 3:], 0, 255); b[..., :3] = b[..., :3] / np.maximum(A, 1) * 255; im2 = sk(np.dstack([np.clip(b[..., :3], 0, 255), A]).astype('u1'))
    for o, bl, k in ((46, 44, sh), (10, 9, sh * .6)): p.c.drawImage(im2, 0, o, SO, skia.Paint(Alphaf=k, ColorFilter=skia.ColorFilters.Blend(col((18, 14, 12)), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(bl, bl)))
    p.c.drawImage(im2, 0, 0)
def win(w, h, draw, title, light=0):
    def d(c, w, h): ar(c, title, w / 2, 40, 25, MU, 'c'); draw(c, w, h)
    return window(w, h, d, 60)
def player(im, f=0., w=430):
    """the vertical video, its progress bar under it"""
    h = w * 16 // 9; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(0); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), 34, 34), True); c.clear(col((236, 234, 228))); c.drawImageRect(im, skia.Rect.MakeWH(w, h), SO); box(c, 28, h - 30, w - 56, 7, WHITE, 4, .45); box(c, 28, h - 30, (w - 56) * f, 7, AC, 4); return s.makeImageSnapshot()
def cursor(p, x, y, k=1.5): q = skia.Path(); q.addPoly([skia.Point(x + a * k, y + b * k) for a, b in ((0, 0), (0, 27), (6.5, 21), (11, 31), (15.5, 29), (11, 19.5), (19.5, 19))], True); p.c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((0, 0, 0), .35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))); p.c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((20, 20, 22)))); p.c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, StrokeJoin=skia.Paint.kRound_Join, Color=col(WHITE)))
def label(p, n, ttl, tool, dark=0, x=1840): k = WHITE if dark else INK; ar(p.c, ttl, x, 108, 62, k, 'r', DISPLAY); ar(p.c, tool, x, 166, 34, (150, 146, 140) if dark else (112, 106, 98))
def steps(p, n, dark=0):
    N = 6; x0 = 960 - (N - 1) * 24
    for i in range(N): box(p.c, x0 + i * 48 - (22 if i == n else 7), 1032, 44 if i == n else 14, 14, AC if i == n else (128, 124, 118), 7, 1 if i == n else .5)
def note(p, dark=0): ar(p.c, 'شاشة معاد بناؤها', 80, 1046, 24, (140, 136, 130), 'l2')
_ar = ar
def ar(c, s, x, y, z, k=TX, al='r', f=None): w = Word(s, f or SANS, z, None); b = w.path().computeTightBounds(); c.save(); c.translate(x - (b.right() if al == 'r' else b.centerX() if al == 'c' else b.left()), y); c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(k))); c.restore()
def raw(n): a = cv2.imread(f'{O}u/{n}.webp', -1); return sk(cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2RGBA))
def small(draw): q = sheet(); q.c.clear(0); draw(q); return q.sf.makeImageSnapshot()
def checker(c, w, h, n=45): c.clear(col(WHITE)); [c.drawRect(skia.Rect.MakeXYWH(i * n, j * n, n, n), skia.Paint(Color=col((218, 218, 218)))) for i in range(w // n + 1) for j in range(h // n + 1) if (i + j) % 2]
LAYERS = ((lambda q: q.c.drawImage(BG[1], -610, -690, SO)), (lambda q: (q.put(S_re3, 900, 1400, 1, -10, 10), q.put(S_m2, 60, 330, 1, 20, 10))), (lambda q: (q.put(RAYS, 540, 700, 1, 0, 0), q.put(D_blue, 540, 700, 1, 0, 10))), (lambda q: q.put(LOOK, 540, 900, .6, 0, 16)), (lambda q: q.put(t2('طريق تاني', 230, RED, WHITE, 6), 540, 1500, 1, -2, 12)))
def side(c, h, act):
    box(c, 940, 60, 300, h, G2, 0)
    for i, s in enumerate(('فكرة الفيديو', 'المشاهد والاستوكات', 'كتابة الاسكريبت')): (box(c, 956, 92 + i * 66, 268, 54, G3, 12) if i == act else None); ar(c, s, 1208, 128 + i * 66, 25, TX if i == act else MU)
def w_idea(c, w, h):
    side(c, h, 0); box(c, 330, 92, 574, 130, G3, 28); ar(c, 'عايز فكرة فيديو كولاج عن', 876, 145, 34); ar(c, 'ابن النفيس والدورة الدموية', 876, 196, 34); ar(c, 'نبدأ بجملة تشد:', 896, 288, 30, MU); ar(c, 'قلبك كان مخرّم لمدة قرون!', 896, 346, 44, (244, 200, 96))
    for i, s in enumerate(('فتحات محدش شافها', 'جالينوس افترضها والكل صدّقه', 'ابن النفيس قال لأ', 'الدم له طريق تاني: الرئة', 'مالبيجي شاف الشعيرات')): y = 402 + i * 49; c.drawCircle(880, y - 11, 17, skia.Paint(AntiAlias=True, Color=col(AC))); ar(c, str(i + 1), 880, y - 2, 22, WHITE, 'c'); ar(c, s, 846, y, 30)
    box(c, 36, h - 92, 868, 64, G2, 32); ar(c, 'اكتب رسالة', 872, h - 50, 26, MU)
def w_gen(c, w, h):
    side(c, h, 1); box(c, 330, 88, 574, 120, G3, 28); ar(c, 'اعمل المشهد كولاج ورق مقصوص', 876, 138, 31); ar(c, 'ورسم حفر قديم أبيض وأسود', 876, 184, 31); fitpic(c, 9, 560, 230, 344, 452)
    for i, n in enumerate((5, 7, 16, 25)): fitpic(c, n, 36 + i % 2 * 262, 230 + i // 2 * 232, 246, 220)
    box(c, 556, 226, 352, 460, AC, 16, 0); c.drawRoundRect(skia.Rect.MakeXYWH(556, 226, 352, 460), 17, 17, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=col(AC)))
def w_ps(c, w, h):
    box(c, 0, 60, 66, h, G2, 0); P = lambda k=3.2: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=k, Color=col(TX)); box(c, 7, 212, 52, 56, (74, 110, 150), 8)
    for i, f in enumerate((lambda y: (c.drawLine(19, y, 47, y, P()), c.drawLine(33, y - 14, 33, y + 14, P())), lambda y: c.drawRect(skia.Rect.MakeXYWH(20, y - 11, 26, 22), P()), lambda y: (c.drawLine(21, y + 13, 41, y - 12, P(4.5)), c.drawCircle(23, y + 11, 5, P())), lambda y: c.drawOval(skia.Rect.MakeXYWH(19, y - 10, 28, 20), P()), lambda y: c.drawLine(22, y + 12, 44, y - 12, P(7)), lambda y: box(c, 21, y - 12, 24, 24, AC, 3), lambda y: box(c, 21, y - 12, 24, 24, BLUE, 3))): f(104 + i * 68)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(88, 80, 876, h - 20)); c.translate(88, 80); checker(c, 790, h, 30); c.translate(-88, -80); k = .40; c.save(); c.translate(482, 440); c.scale(k * 1.0, k * 1.0); c.drawImage(LOOK, -LOOK.width() / 2, -LOOK.height() / 2, SO); c.restore(); q = outline('look.png'); m = skia.Matrix(); m.setScaleTranslate(k, k, 482, 440); q.transform(m); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=col(WHITE))); c.drawPath(q, dash(4, INK, 1, 0, 12, 10)); c.restore()
    box(c, 896, 60, 400, h, G2, 0); ar(c, 'الطبقات', w - 26, 108, 29)
    for i, (s, v) in enumerate((('الكلام', None), ('ابن النفيس', 'look.png'), ('دايرة زرقا', BLUE), ('ورق أصفر', MUST), ('ورق أحمر', RED), ('الخلفية', CREAM))):
        y = 130 + i * 92; box(c, 908, y, w - 920, 82, (74, 110, 150) if i == 1 else G3, 8); box(c, w - 88, y + 8, 66, 66, WHITE, 4)
        if isinstance(v, str): a = cv2.imread(O + 'assets/' + v, -1); z = 60 / max(a.shape[:2]); a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); c.drawImage(sk(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)), w - 55 - a.shape[1] / 2, y + 41 - a.shape[0] / 2)
        elif v: box(c, w - 82, y + 14, 54, 54, v, 27 if i == 2 else 3)
        else: ar(c, 'ع', w - 55, y + 48, 38, INK, 'c')
        ar(c, s, w - 104, y + 51, 27); c.drawOval(skia.Rect.MakeXYWH(922, y + 31, 30, 20), P(2.6)); c.drawCircle(937, y + 41, 4, skia.Paint(AntiAlias=True, Color=col(TX)))
CD = [('# 0:41', 0), ('p.put(D_blue, 500, 620, rot=J(.3))', 1), ('p.put(LOOK, 480, 860, sc=.6,', 1), ('      rot=.9 * sin(d * 1.4))', 1), ('slap(p, "طريق تاني", at=41.48)', 1), ('cam = CAM((40.6, 1.02, 570, 950),', 1), ('          (41.9, 1.12, 600, 1000))', 1)]
def w_cc(c, w, h):
    box(c, 36, 92, w - 72, 92, G2, 14); c.drawString('>', 64, 150, skia.Font(MONO, 34), skia.Paint(AntiAlias=True, Color=col(AC))); ar(c, 'ركّب المشهد وحرّك الكلام على صوتي', w - 66, 150, 34)
    for i, (s, k) in enumerate(CD):
        y = 250 + i * 56; mono(c, str(i + 1), 44, y, 24, (100, 98, 94))
        if 'طريق' in s: mono(c, 'slap(p, TXT["way"], at=41.48)', 92, y, 28, (244, 200, 96))
        else: mono(c, s, 92, y, 28, (130, 128, 122) if not k else (230, 226, 214))
    box(c, 36, h - 108, w - 72, 76, (38, 58, 44), 14); ar(c, 'المشهد جاهز', w - 66, h - 58, 30, (150, 214, 160))
def w_tl(c, w, h):
    a, b = 30, 54; L = 30; R = w - 190; X = lambda t: L + (t - a) / (b - a) * (R - L); T = 41.9
    for i, (s, y) in enumerate((('المشاهد', 196), ('الكلام', 322), ('المؤثرات', 432), ('الصوت', 556))): box(c, w - 176, y - 46, 160, 74, G2, 8); ar(c, s, w - 36, y + 2, 28)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(L, 60, R, h))
    for k in range(a, b, 2): mono(c, f'0:{k:02d}', X(k) + 5, 100, 20, MU); box(c, X(k), 76, 2, h, G2, 0)
    for u, v in ((28.84, 32.04), (32.04, 37.95), (37.95, 42.2), (42.2, 47.7), (47.7, 51.9), (51.9, 56.6)):
        x0, x1 = X(u) + 2, X(v) - 2; r = skia.Rect.MakeLTRB(x0, 124, x1, 244); c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, 8, 8), True); x = x0
        while x < x1: c.drawImage(FR(u + (v - u) * min(.95, (x - x0) / (x1 - x0) + .15), 68), x, 124); x += 68
        c.restore()
    j = 0
    for im, _, _, _, u, v, _ in TXT:
        if u < b and v > a and u > 32: y = 270 + (j % 2) * 42; box(c, X(u), y, max(16, X(min(v, b)) - X(u) - 4), 36, MUST if j % 3 else AC, 6); j += 1
    for i, t in enumerate(CUES):
        if a < t < b: box(c, X(t), 376 + i % 3 * 30, 20, 24, (88, 150, 186), 4)
    wave(c, L, 556, R - L, 130, a, b, (126, 190, 140), 300); c.restore(); box(c, X(T) - 2, 70, 5, h, AC, 2); q = skia.Path(); q.addPoly([skia.Point(X(T) - 15, 66), skia.Point(X(T) + 16, 66), skia.Point(X(T), 92)], True); c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(AC)))
def main():
    fin = FR(41.9, 1080); rw = raw(9); nd = small(lambda q: (q.c.drawImage(rw, skia.Rect.MakeWH(rw.width(), rw.height()).makeOffset(0, 0), skia.Rect.MakeWH(W, H), SO) if 0 else q.c.drawImageRect(rw, skia.Rect.MakeWH(rw.width(), rw.height()), skia.Rect.MakeWH(W, H), SO))); ck = small(lambda q: (checker(q.c, W, H, 60), q.put(LOOK, 540, 960, .64, 0, 0)))
    blank = small(lambda q: (q.c.clear(col((30, 30, 32))), ar(q.c, 'قلبك كان مخرّم', 540, 900, 130, (244, 200, 96), 'c', DISPLAY), ar(q.c, 'لمدة قرون!', 540, 1060, 130, WHITE, 'c', DISPLAY))); F_ = []; PX_ = 300
    p = stage(1); soft(p, player(FR(104.2, 1080), 1, 500), 500, 530, .22); ar(p.c, 'كواليس فيديو', 1790, 470, 92, (170, 166, 158), 'r', DISPLAY); ar(p.c, 'ابن النفيس', 1790, 640, 170, WHITE, 'r', DISPLAY); box(p.c, 1650, 720, 140, 9, AC, 4); F_.append(p)
    for i, (d_, ttl, tt, tool, sc, rd, f, cur) in enumerate(((w_idea, 'فكرة الفيديو', 'الفكرة', 'شات جي بي تي', blank, 0, .1, (760, 880)), (w_gen, 'المشاهد والاستوكات', 'المشاهد والاستوكات', 'شات جي بي تي', nd, 0, .3, (1330, 640)), (w_ps, 'ابن النفيس', 'تقفيل المشهد', 'فوتوشوب', ck, 0, .5, (1120, 420)))):
        p = stage(); soft(p, win(1240, 720, d_, ttl), 1210, 590, -.10, 0, 1.0); soft(p, player(sc, f, 430), PX_, 540, .12); label(p, i, tt, tool); cursor(p, *cur); steps(p, i); note(p); F_.append(p)
    p = stage(1); fr = []
    for i, f in enumerate(LAYERS):
        im = small(f); s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(W, H), 70, 70), True); c.drawImage(im, 0, 0); c.drawRoundRect(skia.Rect.MakeWH(W, H), 70, 70, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, Color=col(WHITE, .55))); soft(p, s.makeImageSnapshot(), 720 + i * 225, 585, .95, 0, .355, sh=.5 if i == 0 else .25)
    soft(p, player(fin, .7, 430), PX_, 540, .12); label(p, 3, 'بناء المشهد طبقات', 'كلود كود', 1); steps(p, 3, 1); F_.append(p)
    p = stage(1); soft(p, win(1240, 760, w_cc, 'كلود كود'), 1210, 600, -.10); soft(p, player(fin, .8, 430), PX_, 540, .12); label(p, 4, 'التحريك', 'كلود كود', 1); steps(p, 4, 1); note(p); F_.append(p)
    p = stage(1); soft(p, win(1760, 640, w_tl, 'التايم لاين'), 960, 738, 0, 0, .87); soft(p, player(fin, .4, 232), 760, 232, 0); ar(p.c, 'التايم لاين', 1840, 150, 76, WHITE, 'r', DISPLAY); ar(p.c, 'مشاهد وكلام ومؤثرات وصوت', 1840, 210, 32, (150, 146, 140)); steps(p, 5, 1); F_.append(p)
    p = stage(); soft(p, player(nd, 0, 450), 480, 540, .18); soft(p, player(fin, 1, 490), 1040, 540, -.12); ar(p.c, 'من صورة', 1840, 480, 100, (120, 114, 106), 'r', DISPLAY); ar(p.c, 'لفيديو', 1840, 630, 150, INK, 'r', DISPLAY); F_.append(p)
    for i, p in enumerate(F_): cv2.imwrite(f'{O}show{i + 1}.jpg', p.arr()[..., ::-1], [1, 93])
    R = [np.pad(cv2.resize(p.arr(), (1120, 630), interpolation=cv2.INTER_AREA), ((12, 12), (12, 12), (0, 0)), constant_values=255) for p in F_]; cv2.imwrite(O + 'show_board.jpg', np.vstack([np.hstack(R[i:i + 2]) for i in range(0, 8, 2)])[..., ::-1], [1, 92])
if __name__ == '__main__':
    import making; CUES = json.load(open(O + 'cues.json')); main()
