"""board.py [N ...] -> build/board/NN.png: storyboard frames. Flat ground + one disc, a light line over one big word, the 3D hero from world.py and the designer's hand from ui.py. Only two words carry a kashida."""
import os, sys, re; HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..')); sys.path.insert(0, 'engine'); sys.path.insert(0, HERE); from ui import *; import ui
H = SERIF; GREY = hx('CFCFCC')
def w(text, size, x, y, col, al='c', f=H, k=0, fit=920, dry=0):   # one line; x is its right end, left end or middle; it shrinks until it fits. *word* = bold
    while True:
        W = [word(t.strip('*'), TB if '*' in t else f, size) for t in text.split()]; d = [k if q.tat is not None else 0 for q in W]; L = sum(q.w(e) for q, e in zip(W, d)) + size * .24 * (len(W) - 1)
        if L <= fit: break
        size -= 3
    if dry: return min(y + q.path(e).computeTightBounds().top() for q, e in zip(W, d))
    X = x if al == 'r' else x + L if al == 'l' else x + L / 2
    for q, e in zip(W, d): c.save(); c.translate(X, y); c.drawPath(q.path(e), P(col)); c.restore(); X -= q.w(e) + size * .24
def T(small, big='', size=250, k=0, y=600, col=LIME, sc=PAPER):
    top = w(big, size, 540, y, col, k=k, dry=1) if big else 999
    if small: w(small, 88, 540, min(352, top - 62), sc, f=TL)
    if big: w(big, size, 540, y, col, k=k)
def TP(*a, **k): T(*a, **{'col': BLUE, 'sc': INK, **k})
def bg(col, dc, x=600, y=1130, r=600, a=.62): c.clear(col); disc(c, dc, x, y, r, a)
def paper(x=600, a=.95): bg(PAPER, LIME, x, 1180, 590, a)
def blue(x=620): bg(BLUE, SKY, x)
def ink(x=560): bg(INK, BLUE, x, 1190, 600, .85)
def hero(n, dx=0, dy=0, s=1, cut=1920):   # cut = hide the floor shadow below this height
    c.save(); c.clipRect(skia.Rect.MakeWH(W_, cut)); i = skia.Image.open('build/world/%02d.png' % n); c.drawImageRect(i, skia.Rect.MakeXYWH(dx, dy, W_ * s, H_ * s), SMP); c.restore()
def box_(n, m=26):   # selection frame round the solid part of the 3D picture
    a = skia.Image.open('build/world/%02d.png' % n).toarray()[..., 3] > 200; ys, xs = np.where(a); q = W_ / a.shape[1]; return xs.min() * q - m, ys.min() * q - m, xs.max() * q + m, ys.max() * q + m
def select(l, t, r, b, tag=''):
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), stroke(BLUE, 4)); [(c.drawRect(skia.Rect.MakeXYWH(x - 13, y - 13, 26, 26), P(PAPER)), c.drawRect(skia.Rect.MakeXYWH(x - 13, y - 13, 26, 26), stroke(BLUE, 5))) for x in (l, r) for y in (t, b)]
    if tag: rr(r - 170, b + 34, 170, 62, 31, BLUE); tx(tag, r - 85, b + 79, 40, PAPER, TB, 'c')
def mark(name, x, y, size, col):   # the official logo, unchanged
    from fontTools.svgLib.path import parse_path; from fontTools.pens.recordingPen import RecordingPen
    pen = RecordingPen(); parse_path(re.search(r' d="([^"]+)"', open('film/assets/%s.svg' % name).read())[1], pen); p = skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd)
    for op, a in pen.value: {'moveTo': p.moveTo, 'lineTo': p.lineTo, 'curveTo': p.cubicTo, 'qCurveTo': p.quadTo}.get(op, lambda *_: p.close())(*[v for q in a for v in q])
    c.save(); c.translate(x - size / 2, y - size / 2); c.scale(size / 24, size / 24); c.drawPath(p, P(col)); c.restore()
def cmd(y, text, logo='', **k):
    bar(y, text, 'none', **k); logo and mark(logo, 90 + 900 - 72, y + 65, 70, INK if logo == 'openai' else TERRA)
def waves(y=1530, col=LIME): [ellipse(c, 540, y, q, .19, col, s, a) for q, s, a in ((760, 9, 1), (1010, 5, .55))]
def pill(s, r, y, wd, k, h=PAPER): rr(r - wd, y, wd, 140, 70, k); tx(s, r - wd / 2, y + 89, 56, h, TM, 'c')

def f01(): blue(); waves(); hero(1); T('تخيّل إن *عندك*', 'فكرة رهيبة')
def f02(): ink(); hero(2); T('بس ما تعرف *كيف*', 'تنفّذها !', 270)
def f03(): paper(); swatches(330, 1240, .8); hero(3); ob('pen', 850, 850, .8, 24, 10); TP('تحتاج', 'مصمّم ؟', 270)
def f04(): paper(560); bez_(BLUE); anchor(540, 1130, 150, 0); hero(4, 0, 38); c.drawLine(180, 1690, 900, 1690, stroke(INK, 4, .3)); [(c.save(), c.translate(x, 1690), c.rotate(45), c.drawRect(skia.Rect.MakeXYWH(-24, -24, 48, 48), P(k)), c.restore()) for x, k in ((230, INK), (440, INK), (540, BLUE), (850, INK))]; TP('ولا *موشن*', 'ديزاينر ؟', 270)
def f05(): paper(540); hero(5); TP('ولا *فريق*', 'إبداعي كامل ؟', 230)
def f06(): ink(540); [c.drawArc(skia.Rect.MakeXYWH(540 - r, 1080 - r, 2 * r, 2 * r), a, 95, False, stroke(LIME, q)) for r, a, q in ((260, 20, 8), (390, 190, 6), (470, 300, 5))]; hero(6, 0, 60); T('وش لو *قلت لك* إن', 'كل هذا …', 270)
def f07(): blue(560); hero(7); T('يبدأ', 'بمحادثة ؟', 270)
def f08(): paper(); hero(8, 0, -20); cmd(1590, 'عندي فكرة فيديو', 'openai'); TP('*مع*', 'شات جي بي تي', 220)
def f09():
    paper(); l, t, r, b = box_(9); hero(9); select(l, t, r, b, '278%'); cursor(c, l - 14, b - 6, 1.7); TP('تقدر *تطوّر*', 'فكرتك', 290)
def f10(): paper(480); hero(10); TP('وتكتب', 'السكربت', 270)
def f11(): blue(); waves(1540); hero(11, 0, 50); T('*ومع*', 'كلود', 270, y=530)
def f12(): paper(560); hero(12); rr(690, 760, 270, 40, 20, BLUE); rr(690, 826, 190, 26, 13, INK, 0, .25); rr(690, 876, 230, 26, 13, INK, 0, .25); TP('تحوّل *أفكارك*', 'لتصاميم', 270)
def f13():
    ink(); q = skia.Path(); q.moveTo(-40, 1440); q.cubicTo(300, 1500, 790, 1420, 790, 1140); q.cubicTo(790, 800, 300, 800, 300, 1140); q.cubicTo(300, 1420, 760, 1500, 880, 1330); c.drawPath(q, stroke(LIME, 12)); anchor(545, 885, 150, 0); anchor(790, 1140, 0, 120); anchor(300, 1140, 0, 120)
    hero(13, 0, -10); ob('pen', 925, 1235, .75, 14, 10); ob('ring', 210, 1660, .5, 0, 44); ob('cube', 900, 1640, .55, 12, 20); T('', 'وحركـة', 300, 190, 520)
def f14(): blue(560); hero(14); T('', '')
def f15(): ink(540); hero(15); T('بس تدري *وش*', 'السر ؟', 290)
def f16(): paper(540); eye(540, 1125, 960, 350, 0, 0); hero(16, cut=1310); TP('', 'خيالك', 310, y=560)
def f17(): paper(540); swatches(540, 1330, 1.55, 5, 30); hero(17); TP('', 'وذوقك', 310, y=560)
def f18(): blue(); q = skia.Path(); q.moveTo(250, 1480); q.cubicTo(60, 1380, 420, 1330, 235, 1230); c.drawPath(q, stroke(LIME, 10)); hero(18); T('وطريقتك *في توجيه*', 'هالأدوات', 260)
def f19():
    ink(540); c.save(); turn(c, -14)
    for i, n in enumerate((1, 4, 8, 13)): x = -190 + i * 380; m = skia.Image.open('build/board/%02d.png' % n); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 800, 350, 622), 34, 34); c.save(); c.clipRRect(q, True); c.drawImageRect(m, skia.Rect.MakeXYWH(x, 800, 350, 622), SMP); c.restore(); c.drawRRect(q, stroke(PAPER, 3, .5))
    for i in range(54): h = 20 + 80 * abs(math.sin(i * 1.7) * math.cos(i * .43)); rr(20 + i * 20, 1650 - h / 2, 9, h, 4, LIME)
    c.restore(); hero(19, 0, 235); T('الفيديو اللي *قاعد*', 'تشوفه الحين', 240)
def f20(): paper(); l, t, r, b = box_(20, 10); select(l + 150, t, r, b); hero(20); cursor(c, r - 6, b - 8, 1.7); TP('سوّيته *باستخدام*', 'كلود', 290)
def f21(): c.clear(GREY); hero(21); w('وخبرتي فيه ؟', 110, 540, 700, hx('4A4A48'), f=TL)
def f22(): c.clear(LIME); disc(c, PAPER, 540, 1180, 600, .8); hero(22); T('', 'ثلاث ساعات بس !', 230, y=470, col=BLUE)
def f23(): blue(560); hero(23); rr(700, 740, 260, 150, 75, skia.ColorWHITE); [c.drawCircle(770 + i * 60, 815, 17, P(k)) for i, k in enumerate((BLUE, LIME, TERRA))]; T('الحين أبي *أعرف*', 'رأيك', 310)
def f24(): paper(480); pill('الفيديو رهيب', 700, 940, 560, BLUE); pill('كيف سوّيته ؟', 940, 1110, 500, INK); pill('أبي أسوّي زيّه', 760, 1280, 560, TERRA); hero(24, cut=960); cmd(1500, ''); TP('*علّمني*', 'بالكومنتات', 240)
def f25(): ink(); hero(25); T('وإذا تبي *الـ*', 'Skill', 320)
def f26(): paper(480); cmd(1090, 'Skill'); cursor(c, 178, 1182, 1.6); hero(26, 0, 60, cut=1100); w('بالكومنتات', 92, 540, 1380, INK, f=TB); TP('اكتب *كلمة*', 'Skill', 320)
def f27(): blue(); [c.drawLine(x, y, x + 170, y + 34, stroke(LIME, 11, .8)) for x, y in ((30, 1500), (-20, 1300), (130, 1640))]; hero(27, 0, 40); T('*وبأرسلها*', 'لـك !', 280, 160)
if __name__ == '__main__':
    os.makedirs('build/board', exist_ok=True)
    for n in map(int, sys.argv[1:] or range(1, 28)): c.save(); globals()['f%02d' % n](); c.restore(); S.makeImageSnapshot().save('build/board/%02d.png' % n, skia.kPNG)
