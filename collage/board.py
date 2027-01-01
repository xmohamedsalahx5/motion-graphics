"""Storyboard: eight frames. python collage/board.py N draws one, python collage/board.py sheet joins them."""
from art import *
OUT = ROOT + '/build/collage/'; AS = OUT + 'assets/'; os.makedirs(AS, exist_ok=True)
def hp(x, y, cx, cy, s, r=0):
    a = np.radians(r); X, Y = (x - 530) * s, (y - 630) * s; return cx + X * np.cos(a) - Y * np.sin(a), cy + X * np.sin(a) + Y * np.cos(a)
def asset(n):
    f = AS + n + '.png'; return cv2.cvtColor(cv2.imread(f, -1), cv2.COLOR_BGRA2RGBA) if os.path.exists(f) else None
def bust(kind):
    """faceless figure: nobody knows what either man looked like"""
    s = (1000, 900); o = np.zeros(s + (4,), 'u1'); add = lambda p, **k: over(o, engrave(mask(s, p), **k)); nafis = kind == 'nafis'
    o = add([[(450,560),(250,640),(110,760),(60,1040),(840,1040),(790,760),(650,640)]], tint=(96,124,132) if nafis else (226,214,188), r=150, ang=.9, pitch=10)
    if not nafis: o = add([[(300,640),(420,760),(640,1040),(500,1040),(330,840),(230,700)]], tint=(190,80,66), r=60, ang=-.6, pitch=9)
    o = add([[(380,480),(385,640),(450,690),(520,640),(525,480)]], tint=(222,176,142), r=70, ang=.1); o = add([[(450,170),(330,230),(310,380),(345,510),(450,590),(555,510),(590,380),(570,230)]], tint=(226,182,148), r=130, ang=.7, pitch=8)
    o = add([[(325,400),(330,520),(375,640),(450,720),(525,640),(570,520),(575,400),(530,470),(450,490),(370,470)]], tint=(92,76,66) if nafis else (206,196,178), r=60, ang=1.3, pitch=7)
    if nafis:
        o = add([[(450,60),(310,100),(250,210),(290,310),(450,340),(610,310),(650,210),(590,100)]], tint=(240,232,212), r=120, ang=.3, pitch=9); o = add([[(262,225),(440,190),(640,255),(630,320),(450,275),(285,320)]], tint=(240,232,212), r=40, ang=.9, pitch=8)
    else: o = add([[(450,110),(330,150),(290,260),(300,390),(350,290),(450,250),(550,290),(600,390),(610,260),(570,150)]], tint=(200,188,168), r=50, ang=1.4, pitch=7)
    return o
def page_lines(w, h, seed, title=None):
    """a manuscript page without real words: ruled ink strokes"""
    im = torn(w, h, (238,220,180), seed, rough=6); r = np.random.default_rng(seed); k = np.zeros(im.shape[:2], 'u1')
    for y in range(130, h - 40, 46):
        x = w - 30
        while x > 100:
            l = r.integers(30, 90); n = 8; xs = np.linspace(x, x - l, n); ys = y + r.normal(0, 5, n); cv2.polylines(k, [np.stack([xs, ys], 1).astype('i4')], False, 210, 4, cv2.LINE_AA); x -= l + 16
    for _ in range(w * h // 5000): cv2.circle(k, (int(r.integers(90, w - 20)), int(r.integers(110, h - 40))), 2, 190, -1)
    return over(im, np.dstack([np.full(k.shape, v, 'u1') for v in (70,42,28)] + [np.minimum(k, im[..., 3])]))
def tag(p, t, y=1500, size=104, **k): p.strip(t, 540, y, size, **{**dict(rot=-2), **k})

def f1():
    p = Page(BONE, 1); p.put(torn(900, 1250, OCHRE, 7), 560, 900, 1, 3, 12); cx, cy, s, r = 520, 930, .98, -4; p.put(cut(heart()), cx, cy, s, r, 26)
    hs = [(330,560),(430,700),(330,800),(560,840),(640,620),(520,980),(700,780)]
    for x, y in hs: p.hole(*hp(x, y, cx, cy, s, r), 31)
    x, y = hp(480, 590, cx, cy, s, r); p.hole(x, y, 33); p.put(cut(punch()), x + 62, y - 410, .95, 8, 34)
    for i, (x, y, a) in enumerate([(180,1480,20),(300,1560,50),(820,1420,10),(900,1180,40),(120,1290,0)]): p.dot(x, y, 30, 12, (214,150,126), i, a)
    p.thread([(-30,1700),(120,1640),(260,1690),(420,1650)], 15); tag(p, 'قلبك لازم يبقى مخرّم!', 1580, 120, bg=INK, c=WHITE); return p
def septum(p, holes, real=True, x=540):
    p.put(torn(620, 2000, (122,146,154), 11, rough=5), 140, 960, 1, 0, 0); p.put(torn(620, 2000, (206,108,94), 12, rough=5), 950, 960, 1, 0, 0); p.put(cut(wall(), 12, 8, 2), x, 960, 1, 0, 26)
    for i, (a, b) in enumerate(holes): p.hole(a, b, 40) if real else p.dot(a, b, 40, 3, seed=i)
def f2():
    p = Page(BONE, 2); hs = [(520,520),(580,760),(500,1000),(560,1250)]; septum(p, hs)
    p.thread([(-40,420),(120,640),(260,520),(400,560),(520,520)], 20, t=1); p.thread([(580,760),(700,700),(830,620),(960,760),(760,960),(660,990),(500,1000)], 20, lift=14); p.thread([(560,1250),(660,1260),(720,1235)], 20); p.needle(1010, 1190, -12, 330, 24, 22); p.thread([(520,520),(470,640),(580,760)], 20, lift=3)
    p.strip('البطين الأيمن', 190, 300, 62, WHITE, INK, -4); p.strip('البطين الأيسر', 880, 300, 62, WHITE, INK, 3); tag(p, 'فتحات دقيقة', 1540, 124); return p
def f3():
    p = Page(BONE, 3); septum(p, [(530,430)], False, 600); e = p.needle(408, 930, 8, 330, 24, 20); p.thread([(-40,1330),(90,1180),(40,1010),(170,1060),(210,930),(90,840),(e[0]-60,790),e], 20, lift=16)
    for i, (x, y, a, l) in enumerate([(590,700,20,18),(480,1140,60,30),(720,1290,10,36),(330,1400,45,30),(840,1080,30,40)]): p.dot(x, y, 40, l, seed=i + 4, rot=a)
    for a in range(-60, 61, 30): q = np.radians(180 + a); p.c.drawLine(425 + 50*np.cos(q), 900 + 60*np.sin(q) - 20, 425 + 115*np.cos(q), 900 + 130*np.sin(q) - 20, skia.Paint(AntiAlias=True, Color=col(INK), StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap))
    tag(p, 'مش موجودة', 1560, 150, bg=BLOOD, c=WHITE); return p
def f4():
    p = Page((206,190,160), 4); p.put(torn(820, 1150, SLATE, 21), 500, 760, 1, -3, 12); g = asset('galen'); p.put(cut(g if g is not None else bust('galen')), 400, 850, 1. if g is None else 1, -2, 26)
    p.put(cut(wall()[:1300, :], 11, 8), 900, 900, .8, 3, 30)
    for i, (x, y) in enumerate([(880,560),(930,760),(870,960)]): p.dot(x, y, 34, 3, seed=i)
    p.dot(800, 1190, 36, 30, seed=8, rot=20); a = p.path([(560,1290),(700,1330),(790,1240)]); pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=12, Color=col(BLOOD), StrokeCap=skia.Paint.kRound_Cap); p.c.drawPath(a, pt); p.c.drawLine(790, 1240, 735, 1250, pt); p.c.drawLine(790, 1240, 795, 1296, pt)
    p.thread([(-30,1480),(200,1420),(420,1470),(700,1420),(1110,1480)], 15); tag(p, 'جالينوس', 1340, 150, x0=0) if 0 else p.strip('جالينوس', 330, 1340, 150, WHITE, INK, -4); p.strip('افترضها… وماشافهاش', 560, 1600, 92, INK, WHITE, 2); return p
def f5():
    p = Page((120,84,56), 5); m = asset('manuscript')
    for i, (x, y, r) in enumerate([(430,1130,-9),(660,1050,7),(480,960,-3),(600,880,5)]): p.put(page_lines(700, 950, 30 + i) if m is None else m, x, y, 1, r, 16 + i * 3)
    p.thread([(70,1720),(160,1420),(330,1300),(520,1080),(700,900),(800,640),(960,420),(1010,250)], 17, lift=14)
    for t, x, y, r in (('القرن ٢', 250, 1390, -5), ('القرن ٦', 430, 1130, 4), ('القرن ١٠', 660, 850, -3), ('القرن ١٣', 830, 520, 5)): p.strip(t, x, y, 84, WHITE if t != 'القرن ١٣' else BLOOD, INK if t != 'القرن ١٣' else WHITE, r)
    tag(p, 'قرون ومحدش راجع', 1620, 116, bg=INK, c=WHITE); return p
def f6():
    p = Page((222,204,166), 6); p.put(torn(900, 1300, BLOOD, 41), 560, 800, 1, 2, 14); g = asset('nafis'); p.put(cut(bust('nafis') if g is None else g), 520, 900, 1.08, 1, 30)
    p.strip('لا.', 850, 420, 300, WHITE, INK, 8, lift=26); p.strip('ابن النفيس', 440, 1400, 170, WHITE, INK, -3, lift=18); p.strip('القرن ١٣', 800, 1590, 80, INK, WHITE, 3); p.thread([(-30,1690),(260,1740),(540,1700),(840,1760),(1110,1700)], 15); return p
def f7():
    p = Page(BONE, 7); septum(p, [], x=540); p.put(torn(360, 620, (218,150,126), 51, rough=16), 820, 1180, 1, 24, 44)
    for i, (x, y) in enumerate([(780,1000),(880,1150),(790,1330)]): p.dot(x, y, 36, 2, seed=i, rot=24)
    c = p.c; c.save(); c.translate(500, 800); c.rotate(-11); q = lambda w: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=col(BLOOD)); c.drawRoundRect(skia.Rect.MakeLTRB(-400, -190, 400, 190), 26, 26, skia.Paint(Color=col(WHITE, .93), AntiAlias=True)); c.drawRoundRect(skia.Rect.MakeLTRB(-400, -190, 400, 190), 26, 26, q(20)); c.drawRoundRect(skia.Rect.MakeLTRB(-368, -158, 368, 158), 14, 14, q(6)); c.restore(); p.text('مصمت', 482, 872, 290, BLOOD, rot=-11)
    e = p.needle(300, 1330, -24, 300, 24, 16); p.thread([(-30,1660),(40,1560),e], 20); tag(p, 'سميك… ومفيش ولا فتحة', 1600, 104); return p
def f8():
    p = Page(BONE, 8); p.put(torn(1000, 800, SLATE, 61), 540, 540, 1, -2, 10); p.put(cut(lungs()), 540, 560, .94, 0, 18); cx, cy, s = 530, 1180, .74; p.put(cut(heart(True)), cx, cy, s, 0, 30); h = lambda x, y: hp(x, y, cx, cy, s); dk = (112, 24, 40)
    p.thread([h(330,740), h(430,860), h(500,820), h(470,680), h(545,520), h(600,400), h(540,300), h(420,262), (330,820), (250,640)], 19, dk, 10)
    p.thread([h(600,400), h(660,310), h(760,265), (800,830), (850,640)], 19, dk, 10)
    p.thread([(850,640), (940,760), (930,930), h(930,400), h(780,470), h(660,530), h(670,640), h(690,800), h(670,930)], 19, (226,26,30), 12); p.needle(*h(655,985), 104, 170, 16, 14)
    p.strip('الشريان الرئوي', 230, 1000, 54, WHITE, INK, -5); p.strip('الأوردة الرئوية', 900, 1290, 54, WHITE, INK, 4); p.strip('الرئة', 540, 200, 120, WHITE, INK, -2); tag(p, 'الطريق الحقيقي', 1690, 130, bg=BLOOD, c=WHITE); return p
T = [('0:00','مكبس بيخرّم القلب على الكلمة'),('0:05','الإبرة بتعدّي الخيط من الفتحات'),('0:08','الفتحات طلعت ورق ملزوق، والإبرة بتخبط'),('0:12','جالينوس هو اللي لزقها'),('0:23','ورق القرون بيتكوّم والخيط هو الزمن'),('0:28','ابن النفيس يظهر، وكل حاجة تهدى'),('0:33','يتقطع الورق وينزل الختم'),('0:39','الإبرة تلف من الرئة وتقفل الدايرة')]
if sys.argv[1] != 'sheet': n = sys.argv[1]; globals()['f' + n]().save(OUT + f'f{n}.jpg')
else:
    w, h, g = 540, 960, 50; P = Page((36,30,28), 9, 4 * w + 5 * g, 2 * (h + 190) + 220)
    P.text('ابن النفيس — ستوري بورد', P.w / 2, 130, 110, WHITE)
    for i, (t, d) in enumerate(T):
        x = P.w - (i % 4 + 1) * (w + g) ; y = 200 + (i // 4) * (h + 190); im = cv2.cvtColor(cv2.resize(cv2.imread(OUT + f'f{i+1}.jpg'), (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA); P.c.drawImage(sk(im), x, y); P.text(t, x + w, y + h + 58, 46, (232,70,66), SANS, 'r'); P.text(d, x + w, y + h + 112, 31, WHITE, SANS, 'r')
    P.save(OUT + 'storyboard.jpg')
