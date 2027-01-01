"""Rebuilt working screens for the making-of (the originals were lost): idea chat, image chat, layered file."""
from making import *
G1, G2, G3, TX, MU = (33, 33, 35), (47, 47, 50), (64, 64, 68), (238, 236, 230), (160, 158, 152)
def ar(c, s, x, y, z, k=TX, al='r', f=None):
    w = Word(s, f or SANS, z, None); c.save(); b = w.path().computeTightBounds(); c.translate(x - (b.right() if al == 'r' else b.centerX()), y); c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(k))); c.restore(); return w.width
def window(w, h, draw, bar=70):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(0); r = skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), 26, 26); c.clipRRect(r, True); c.clear(col(G1)); box(c, 0, 0, w, bar, G2, 0)
    for i, k in enumerate(((226, 92, 80), (232, 182, 66), (98, 178, 90))): c.drawCircle(38 + i * 34, bar / 2, 10, skia.Paint(AntiAlias=True, Color=col(k)))
    draw(c, w, h); return s.makeImageSnapshot()
def fitpic(c, n, x, y, w, h, r=14, im=None):
    a = im if im is not None else cv2.imread(f'{O}u/{n}.webp', -1); al = a[..., 3:] / 255. if a.shape[2] == 4 else 1.; a = (a[..., :3] * al + 236 * (1 - al)).astype('u1'); k = max(w / a.shape[1], h / a.shape[0]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); y0 = int((a.shape[0] - h) * .25); x0 = (a.shape[1] - w) // 2; a = a[y0:y0 + h, x0:x0 + w]; c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True); c.drawImage(sk(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), x, y); c.restore()
def chat(c, w, title): ar(c, title, w / 2, 46, 30, MU, 'c')
def ask(c, w, h): box(c, 36, h - 112, w - 72, 78, G2, 39); ar(c, 'اكتب رسالة', w - 84, h - 62, 30, MU); c.drawCircle(78, h - 73, 27, skia.Paint(AntiAlias=True, Color=col(TX))); q = skia.Path(); q.moveTo(78, h - 60); q.lineTo(78, h - 86); q.moveTo(67, h - 75); q.lineTo(78, h - 86); q.lineTo(89, h - 75); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=col(G1)))
def s_idea(c, w, h):
    chat(c, w, 'فكرة الفيديو'); box(c, 250, 104, w - 290, 150, G3, 30); ar(c, 'عايز فكرة فيديو كولاج عن', w - 74, 164, 38); ar(c, 'ابن النفيس والدورة الدموية', w - 74, 220, 38); ar(c, 'نبدأ بجملة تشد:', w - 50, 326, 36, MU); ar(c, 'قلبك كان مخرّم لمدة قرون!', w - 50, 390, 48, (244, 200, 96))
    for i, s in enumerate(('فتحات محدش شافها', 'جالينوس افترضها والكل صدّقه', 'ابن النفيس قال لأ', 'الدم له طريق تاني: الرئة', 'مالبيجي شاف الشعيرات', 'التطاوي لقى المخطوطة', 'الصورة كاملة')): y = 474 + i * 72; c.drawCircle(w - 66, y - 12, 20, skia.Paint(AntiAlias=True, Color=col(RED))); ar(c, str(i + 1), w - 66, y - 2, 27, WHITE, 'c'); ar(c, s, w - 104, y, 38)
    ask(c, w, h)
def s_gen(c, w, h):
    chat(c, w, 'المشاهد والاستوكات'); box(c, 200, 104, w - 240, 150, G3, 30); ar(c, 'اعمل المشهد كولاج ورق مقصوص', w - 74, 164, 36); ar(c, 'ورسم حفر قديم أبيض وأسود', w - 74, 220, 36); g = (w - 72 - 32) // 3
    for i, n in enumerate((9, 5, 7, 16, 25, 17)): fitpic(c, n, 36 + i % 3 * (g + 16), 290 + i // 3 * 356, g, 340)
    ask(c, w, h)
LAY = (('الكلام', None), ('الميكروسكوب', 'micro.png'), ('مالبيجي', 'malp.png'), ('العدسة', 'net.png'), ('دايرة حمرا', RED), ('ورق مقطوع', MUST), ('الخلفية', CREAM))
def s_ps(c, w, h):
    ar(c, 'مالبيجي', w / 2, 46, 30, MU, 'c'); box(c, 0, 70, 74, h, G2, 0); P = lambda k=3.5: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=k, Color=col(TX))
    for i in range(9):
        x, y = 37, 120 + i * 78
        if i == 2: box(c, 8, y - 32, 58, 64, (74, 110, 150), 8)
        (lambda: [c.drawLine(x - 15, y, x + 15, y, P()), c.drawLine(x, y - 15, x, y + 15, P())], lambda: c.drawRect(skia.Rect.MakeXYWH(x - 14, y - 12, 28, 24), P()), lambda: [c.drawLine(x - 13, y + 15, x + 9, y - 14, P(5)), c.drawCircle(x - 11, y + 13, 6, P())], lambda: c.drawOval(skia.Rect.MakeXYWH(x - 15, y - 11, 30, 22), P()), lambda: c.drawLine(x - 12, y + 13, x + 12, y - 13, P(8)), lambda: c.drawCircle(x, y, 13, P()), lambda: box(c, x - 13, y - 13, 26, 26, RED, 3), lambda: box(c, x - 13, y - 13, 26, 26, BLUE, 3), lambda: [c.drawCircle(x - 3, y - 3, 11, P()), c.drawLine(x + 5, y + 5, x + 15, y + 15, P(5))])[i]()
    X0, X1 = 96, w - 372; c.save(); c.clipRect(skia.Rect.MakeLTRB(X0, 92, X1, h - 22)); n = 30
    for i in range(0, X1 - X0, n):
        for j in range(0, h, n): c.drawRect(skia.Rect.MakeXYWH(X0 + i, 92 + j, n, n), skia.Paint(Color=col((255, 255, 255) if (i + j) // n % 2 else (212, 212, 212))))
    cx = (X0 + X1) / 2; k = .50; c.save(); c.translate(cx - 10, 560); c.scale(k, k); c.drawImage(MALP, -MALP.width() / 2, -MALP.height() / 2, SO); c.restore(); q = outline('malp.png'); m = skia.Matrix(); m.setScaleTranslate(k, k, cx - 10, 560); q.transform(m); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=col(WHITE))); c.drawPath(q, dash(4, INK, 1, 0, 12, 10)); c.restore()
    x = w - 350; box(c, x - 22, 70, 400, h, G2, 0); ar(c, 'الطبقات', w - 30, 124, 34)
    for i, (s, v) in enumerate(LAY):
        y = 150 + i * 102; box(c, x - 6, y, 340, 92, (74, 110, 150) if i == 2 else G3, 8); box(c, w - 112, y + 9, 74, 74, WHITE, 4)
        if isinstance(v, str): a = cv2.imread(O + 'assets/' + v, -1); z = 66 / max(a.shape[:2]); a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); c.drawImage(sk(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)), w - 75 - a.shape[1] / 2, y + 46 - a.shape[0] / 2)
        elif v: box(c, w - 106, y + 15, 62, 62, v, 31 if i == 4 else 3)
        else: ar(c, 'ع', w - 75, y + 54, 44, INK, 'c')
        ar(c, s, w - 130, y + 57, 31); c.drawOval(skia.Rect.MakeXYWH(x + 8, y + 34, 34, 22), P(3)); c.drawCircle(x + 25, y + 45, 5, skia.Paint(AntiAlias=True, Color=col(TX)))
def big(p, w, im, y=760): p.put(im, 540, y, 1, -1.5, 30)
def note(p): ar(p.c, 'إعادة بناء للشاشة', 540, 1850, 30, INK if p.k else WHITE, 'c')
if __name__ == '__main__':
    r = []
    for im, b, s1, s2, tool, ttl, n, k, cc in ((window(960, 1120, s_idea), B_MU, S_bl3, None, 'شات جي بي تي', 'الفكرة', 2, 1, RED), (window(960, 1150, s_gen), B_BL, None, S_m2, 'شات جي بي تي', 'المشاهد والاستوكات', 3, 1, RED), (window(1000, 1000, s_ps), B_RD, S_m2, None, 'فوتوشوب', 'تقفيل المشاهد', 4, 0, BLUE)):
        p = sheet(); bg(p, b, s1, s2); p.k = k; big(p, 0, im, 700); c = p.c; q = strip_im(ttl, 180, WHITE, INK, 800 + n); p.put(q, 540, 1430, min(1, 980 / q.width()), -2, 14); p.put(strip_im(tool, 110, cc, WHITE, 820 + n), 540, 1640, 1, 2, 12); note(p); c.drawImage(GRAIN[0], 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.4)); r.append(cv2.resize(p.arr(), (810, 1440), interpolation=cv2.INTER_AREA))
    cv2.imwrite(O + 'making_screens.jpg', np.hstack([np.pad(x, ((30, 30), (15, 15), (0, 0)), constant_values=245) for x in r])[..., ::-1], [1, 92])
