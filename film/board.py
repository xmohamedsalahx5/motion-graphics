"""board.py -> build/board/NN.png: one drawn key frame for each storyboard cell, made with the film's own type, colours and objects."""
import os, sys, math; me = os.path.abspath(__file__); os.chdir(os.path.join(os.path.dirname(me), '..')); sys.path.insert(0, 'engine'); from stage import *
c = S.getCanvas(); BIG = 1e6
def T(small, big='', col=LIME, sc=PAPER, size=250, k=0, y=(352, 610)):   # small: words, *bold*; big: words
    if small: line(c, [(w.strip('*'), TB if '*' in w else TL, 86, sc, 0) for w in small.split()], y[0], 99, 999)
    if big:
        while sum(word(w, SERIF, size).w(k if '\u0640' in w else 0) for w in big.split()) + size * .2 * big.count(' ') > 890: size -= 4; k *= .985
        line(c, [(w, SERIF, size, col, 0) for w in big.split()], y[1], 99, 999, kash=k, gap=.2)
def bg(col, dc, x=640, y=1130, r=620, a=.62): c.clear(col); disc(c, dc, x, y, r, a)
def ob(j, x, y, s=1, rot=0, f=0): sprite(c, j, f, x, y, s, rot=rot)
def sh(x, y, w, col='0A1C9E', a=.7): shadow(c, x, y, w, .15, hx(col), a, 18)
def rr(x, y, w, h, r, col, sw=0, a=1): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, stroke(col, sw, a) if sw else P(col, a))
def tx(s, x, y, size, col=INK, f=TB, al='r'): w = word(s, f, size); c.save(); c.translate(x if al == 'r' else x + w.w() / 2 if al == 'c' else x + w.w(), y); c.drawPath(w.path(), P(col)); c.restore(); return w.w()
def bar(y, text, icon='bubble', x=90, w=900, h=130, caret=True):
    rr(x, y + 8, w, h, h / 2, INK); rr(x, y, w, h, h / 2, skia.ColorWHITE); rr(x, y, w, h, h / 2, INK, 5); c.drawCircle(x + h / 2 + 4, y + h / 2, h * .33, P(LIME)); q = skia.Path(); a, b = x + h / 2 + 4, y + h / 2; q.moveTo(a, b + 20); q.lineTo(a, b - 20); q.moveTo(a - 16, b - 4); q.lineTo(a, b - 20); q.lineTo(a + 16, b - 4); c.drawPath(q, stroke(INK, 7))
    ob(icon, x + w - 72, y + h / 2, .15); e = tx(text, x + w - 140, y + h / 2 + 18, 54, INK, TM) if text else 0
    if caret: rr(x + w - 158 - e, y + 32, 6, h - 64, 3, BLUE)
def eye(x, y, w, h, look=0, pupil=0.42):
    p = skia.Path(); p.moveTo(x - w / 2, y); p.cubicTo(x - w * .28, y - h, x + w * .28, y - h, x + w / 2, y); p.cubicTo(x + w * .28, y + h, x - w * .28, y + h, x - w / 2, y); c.drawPath(p, P(skia.ColorWHITE)); c.save(); c.clipPath(p, True); c.drawCircle(x + look, y, h * .66, P(BLUE)); c.drawCircle(x + look, y, h * pupil, P(INK)); c.restore(); c.drawPath(p, stroke(INK, 11))
def bez_(col=LIME, w=11): q = skia.Path(); q.moveTo(-40, 1560); q.cubicTo(260, 1640, 260, 1130, 540, 1130); q.cubicTo(820, 1130, 820, 1500, 1120, 1330); c.drawPath(q, stroke(col, w))
def anchor(x, y, dx, dy):
    c.drawLine(x - dx, y - dy, x + dx, y + dy, stroke(SKY, 5)); [c.drawCircle(x + s * dx, y + s * dy, 10, P(SKY)) for s in (-1, 1)]; c.drawRect(skia.Rect.MakeXYWH(x - 16, y - 16, 32, 32), P(PAPER)); c.drawRect(skia.Rect.MakeXYWH(x - 16, y - 16, 32, 32), stroke(BLUE, 4))
def swatches(x, y, s=1, n=5, spread=17):
    for i, k in enumerate((INK, TERRA, SKY, LIME, BLUE)[:n]): c.save(); c.translate(x, y); c.rotate((i - (n - 1) / 2) * spread); c.scale(s, s); rr(-75, -430, 150, 470, 26, k); c.drawCircle(0, 0, 14, P(PAPER)); c.restore()
def f01(): bg(BLUE, SKY); sh(540, 1660, 430); ob('bulb', 540, 1240, 1.12); [c.drawLine(540 + 430 * math.cos(a), 1120 + 430 * math.sin(a), 540 + 500 * math.cos(a), 1120 + 500 * math.sin(a), stroke(LIME, 14)) for a in (math.radians(d) for d in (-165, -140, -40, -15, 10, 170))]; T('تخيّل إن عندك', '*فكـرة رهيبة*'.replace('*', ''), k=60, size=214)
def f02(): bg(INK, BLUE, 640, 1130, 620, .55); c.drawLine(560, 660, 560, 850, stroke(SKY, 5)); c.save(); c.rotate(12, 560, 660); ob('bulboff', 560, 1180, 1.0, 180); c.restore(); cursor(c, 760, 1420, 1.5); [c.drawLine(*a, stroke(LIME, 9)) for a in ((740, 1390, 700, 1350), (790, 1385, 800, 1330), (725, 1430, 670, 1430))]; T('بس ما تعرف *كيف*', 'تنفّذهـا !', k=170)
def f03(): bg(PAPER, LIME, 480, 1190, 600, .95); ob('ain', 330, 1330, .82, -6); swatches(790, 1580, .92); ob('pen', 640, 1120, 1.0, 28, 10); T('تحتاج', 'مصمّـم ؟', BLUE, INK, k=200)
def f04():
    bg(PAPER, LIME, 620, 1190, 600, .95); bez_(BLUE); anchor(540, 1130, 130, 0); ob('play', 540, 1180, .42, 0, 90); [(c.save(), c.translate(x, 1660), c.rotate(45), c.drawRect(skia.Rect.MakeXYWH(-24, -24, 48, 48), P(k)), c.restore()) for x, k in ((220, INK), (430, BLUE), (650, INK), (860, INK))]; c.drawLine(160, 1660, 920, 1660, stroke(INK, 4, .35)); T('ولا *موشن*', 'ديزاينـر ؟', BLUE, INK, k=170)
def f05():
    bg(PAPER, LIME, 540, 1190, 600, .95); sh(540, 1790, 900, '5A7300', .35)
    for a in (('cube', 230, 1660, 1.15, 8, 20), ('mic', 800, 1330, .80, 9, 80), ('ring', 520, 1690, 1.15, -8, 44), ('clock', 330, 1280, .50, -12), ('card', 560, 1330, .60, 10), ('pen', 180, 1030, .85, -30, 8), ('play', 860, 980, .32, 14, 90), ('ball', 430, 1520, .7, 0), ('pill', 700, 1690, 1.1, 10, 30), ('ain', 520, 960, .45, -14), ('bulb', 920, 1690, .42, 30), ('cube', 60, 1420, .7, -20, 50)): ob(*a)
    T('ولا فريق', 'إبداعي كامـل ؟', BLUE, INK, k=60, size=188)
def f06():
    bg(INK, BLUE, 540, 1180, 600, .85); [c.drawArc(skia.Rect.MakeXYWH(540 - r, 1180 - r, 2 * r, 2 * r), a, 90, False, stroke(LIME, w)) for r, a, w in ((200, 20, 9), (330, 150, 7), (450, 270, 5), (270, 230, 6))]; c.drawCircle(540, 1180, 60, P(LIME))
    for a in (('cube', 210, 980, .55, 30, 20), ('ring', 850, 1010, .55, 0, 44), ('pen', 810, 1450, .5, 110, 8), ('play', 300, 1450, .2, -40, 90), ('pill', 540, 830, .6, 60, 30), ('card', 560, 1530, .26, 40), ('mic', 160, 1250, .26, -60, 80), ('clock', 930, 1240, .22, 20)): ob(*a)
    T('وش لو قلت لك إن', 'كل هـذا …', k=170)
def f07(): bg(INK, BLUE, 540, 1180, 600, .85); ob('bubble', 540, 1210, 1.22); T('يبدأ', 'بمحادثـة ؟', k=190)
def f08(): bg(PAPER, LIME, 600, 1190, 600, .95); ob('bubble', 540, 1110, .98); bar(1500, 'عندي فكرة فيديو', 'bubble'); T('*مع*', 'شات جي بي تي', BLUE, INK, size=196)
def page(n):
    rr(236, 870, 640, 860, 40, hx('C9CBC4')); rr(220, 850, 640, 860, 40, skia.ColorWHITE); rr(220, 850, 640, 860, 40, INK, 5); y = 950
    for i, w in enumerate((300, 500, 440, 500, 260, 480, 520, 380)[:n]): rr(810 - w, y, w, 34 if i % 4 else 46, 17, BLUE if i % 4 == 0 else hx('B9BCC8')); y += 88
def f09(): bg(PAPER, LIME, 540, 1190, 600, .95); [(c.save(), c.translate(540, 1240), c.scale(s, s), rr(-300, -130, 600, 260, 110, k, 6, a), c.restore()) for s, k, a in ((1.55, BLUE, .25), (1.3, BLUE, .5))]; ob('bubble', 540, 1250, 1.05); ob('bulb', 860, 940, .36, 14); T('تقدر *تطوّر*', 'فكرتـك', BLUE, INK, k=210)
def f10(): bg(PAPER, LIME, 480, 1190, 600, .95); page(7); ob('pen', 385, 1330, .95, 32, 10); T('وتكتب', 'السكربـت', BLUE, INK, k=190)
def f11(): bg(BLUE, SKY); sh(540, 1640, 520); ob('star', 540, 1220, 1.15); [ellipse(c, 540, 1640, w, .19, LIME, s, a) for w, s, a in ((760, 12, 1), (1000, 7, .6))]; T('*ومع*', 'كلـود', k=260, size=280)
def f12(): bg(PAPER, LIME, 480, 1190, 600, .95); ob('ain', 330, 1260, .95, -5); swatches(800, 1520, .95); [c.drawCircle(300 + i * 160, 1700, 52, P(k)) for i, k in enumerate((BLUE, LIME, TERRA, INK))]; T('تحوّل *أفكارك*', 'لتصاميـم', BLUE, INK, k=180)
def f13(): bg(INK, BLUE, 540, 1200, 600, .85); bez_(); anchor(540, 1130, 140, 0); ob('play', 540, 1330, .40, 0, 100); ob('cube', 200, 1230, .8, 10, 20); ob('ring', 860, 1060, .8, 0, 44); ob('pen', 940, 1420, .9, 30, 10); T('', 'وحركـة', k=230, size=280, y=(0, 560))
def f14(): bg(BLUE, SKY, 560, 1130, 620); sh(540, 1420, 820); ob('chrome', 540, 1110, .98)
def f15(): bg(INK, BLUE, 540, 1230, 560, .45); ob('lock', 540, 1260, 1.12); T('بس تدري *وش*', 'السـر ؟', k=240, size=280)
def f16(): bg(PAPER, LIME, 540, 1190, 600, .95); eye(540, 1220, 900, 330, 0, .52); ob('bulb', 540, 1216, .24); T('', 'خيالـك', BLUE, k=230, size=290, y=(0, 590))
def f17(): bg(PAPER, LIME, 540, 1190, 600, .95); swatches(540, 1640, 1.5, 5, 24); T('', 'وذوقـك', BLUE, k=230, size=290, y=(0, 590))
def f18():
    bg(PAPER, LIME, 540, 1190, 600, .95); cx, cy = 540, 1300
    for i, (j, s, f) in enumerate((('pen', .62, 10), ('cube', .72, 20), ('bubble', .30, 0), ('star', .33, 0), ('play', .24, 95), ('ring', .72, 44))):
        a = math.radians(-172 + i * 33); x, y = cx + 400 * math.cos(a), cy + 400 * math.sin(a) + 40; c.drawLine(cx, cy + 150, cx + (x - cx) * .74, cy + 150 + (y - cy - 150) * .74, stroke(BLUE, 5, .8)); ob(j, x, y, s, 0, f)
    cursor(c, cx - 30, cy + 130, 2.6); T('وطريقتك *في*', 'توجيـه هالأدوات', BLUE, INK, k=60, size=178)
def thumbs(): return [skia.Image.open('build/board/%02d.png' % n) for n in (1, 7, 13, 14, 16)]
def f19():
    bg(BLUE, SKY); c.save(); turn(c, -16)
    for i, m in enumerate(thumbs()[:4]): x = -170 + i * 370; q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 900, 340, 604), 36, 36); c.save(); c.clipRRect(q, True); c.drawImageRect(m, skia.Rect.MakeXYWH(x, 900, 340, 604), SMP); c.restore(); c.drawRRect(q, stroke(PAPER, 5))
    for i in range(54): h = 20 + 70 * abs(math.sin(i * 1.7) * math.cos(i * .43)); rr(20 + i * 20, 1640 - h / 2, 9, h, 4, LIME)
    c.restore(); T('الفيديو اللي *قاعد*', 'تشوفـه الحين', k=60, size=200)
def f20(): f19_ = thumbs(); bg(BLUE, SKY); m = f19_[4]; q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(250, 830, 500, 889), 44, 44); c.save(); c.rotate(-5, 500, 1270); c.save(); c.clipRRect(q, True); c.drawImageRect(m, skia.Rect.MakeXYWH(250, 830, 500, 889), SMP); c.restore(); c.drawRRect(q, stroke(PAPER, 6)); c.restore(); ob('star', 800, 1560, .72, 10); T('سوّيته *باستخدام*', 'كلـود', k=250, size=280)
def f21(): bg(INK, BLUE, 540, 1200, 600, .8); ob('clock', 540, 1240, 1.0); T('*وخبرتي* فيه ؟')
def f22():
    c.clear(LIME); disc(c, PAPER, 540, 1190, 620, .75); sh(540, 1690, 520, '5A7300', .4); ob('clock', 540, 1220, .95, 6)
    for a in (('cube', 170, 980, .8, 10, 20), ('ring', 900, 960, .8, 0, 44), ('pill', 930, 1560, .8, 10, 30), ('ball', 150, 1540, .6, 0), ('star', 200, 1290, .22), ('play', 890, 1260, .18, 0, 95)): ob(*a)
    T('', 'ثلاث ساعـات بس !', BLUE, k=50, size=190, y=(0, 560))
def f23(): bg(PAPER, LIME, 600, 1190, 600, .95); ob('bubble', 540, 1230, 1.15); q = skia.Path(); q.moveTo(540, 1260); q.cubicTo(420, 1180, 450, 1080, 540, 1130); q.cubicTo(630, 1080, 660, 1180, 540, 1260); T('الحين أبي *أعرف*', 'رأيـك', BLUE, INK, k=260, size=280)
def f24(): bg(PAPER, LIME, 480, 1190, 600, .95); [(rr(150 + d, y, w, 150, 75, k), tx(s, 150 + d + w - 60, y + 94, 54, h, TM)) for d, y, w, k, h, s in ((230, 860, 550, BLUE, PAPER, 'الفيديو رهيب'), (0, 1050, 470, INK, PAPER, 'كيف سوّيته ؟'), (330, 1240, 450, TERRA, PAPER, 'أبي زيّه'))]; bar(1500, ''); cursor(c, 235, 1600, 1.4); T('*علّمني*', 'بالكومنتـات', BLUE, INK, k=130, size=230)
def f25(): bg(INK, BLUE, 540, 1200, 600, .85); sh(540, 1700, 480, '05082A', .8); ob('card', 540, 1250, 1.12); ob('pen', 190, 1040, .55, -20, 10); ob('star', 900, 1500, .32); ob('ring', 880, 950, .6, 0, 44); T('وإذا تبي الـ', 'سكيـل', k=250, size=280)
def f26(): bg(PAPER, LIME, 480, 1190, 600, .95); bar(1080, 'Skill'); cursor(c, 178, 1172, 1.5); T('اكتب *كلمة*', 'Skill', BLUE, INK, size=300); tx('بالكومنتات', 540, 1360, 86, INK, TB, 'c')
def f27(): bg(BLUE, SKY); ob('card', 540, 1230, 1.35, -8); [c.drawLine(x, y, x + 150, y + 26, stroke(LIME, 12, .8)) for x, y in ((40, 1000), (0, 1230), (50, 1460))]; c.drawCircle(830, 860, 66, P(TERRA)); tx('1', 830, 888, 80, PAPER, TB, 'c'); T('*وبأرسلها*', 'لـك !', k=230, size=290)
if __name__ == '__main__':
    os.makedirs('build/board', exist_ok=True)
    for n in range(1, 28):
        c.save(); globals()['f%02d' % n](); c.restore(); S.makeImageSnapshot().save('build/board/%02d.png' % n, skia.kPNG)
