"""Moodboard: the agreed look as four vertical frames. python collage/mood.py 1..4 | sheet"""
import sys; A = sys.argv[1]; sys.argv = ['', 'x']
from art import *
OUT = ROOT + '/build/collage/'; CREAM, BLUE, RED, MUST = (240, 222, 190), (47, 98, 128), (176, 28, 30), (214, 152, 38)
def hp(x, y, cx, cy, s): return cx + (x - 530) * s, cy + (y - 630) * s
def mono(im, warm=(246, 236, 214)):
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY).astype('f4') / 255; g = np.clip((g - .1) * 1.42, 0, 1)[..., None]; return np.dstack([(g * np.array(warm) + (1 - g) * np.array((26, 22, 20))).clip(0, 255), im[..., 3:]]).astype('u1')
def asset(n): return cv2.cvtColor(cv2.imread(OUT + f'assets/{n}.png', -1), cv2.COLOR_BGRA2RGBA)
def disc(p, x, y, r, c, half=True, lift=5):
    n = int(r * 2 + 20); yy, xx = np.mgrid[:n, :n].astype('f4') - n / 2; d = np.hypot(xx, yy); a = np.clip(r - d + noise(n, n, 9, 3) * 3, 0, 1); f = np.array(c, 'f4') * (1 + noise(n, n, 3, 5) * .14 + noise(n, n, 160, 6) * .16)[..., None]
    if half: q = 11; u, v = (xx + yy) / 1.414, (xx - yy) / 1.414; dot = np.hypot((u / q % 1) - .5, (v / q % 1) - .5); t = .1 + .34 * np.clip((yy + r) / (2 * r), 0, 1); k = np.clip((t - dot) * q + .5, 0, 1)[..., None] * .5; f = f * (1 - k * .55)
    p.put(np.dstack([f, a * 255]).clip(0, 255).astype('u1'), x, y, 1, 0, lift)
def rays(p, x, y, r0, r1, n=34, a0=180, a1=360):
    for i in range(n + 1): t = np.radians(a0 + (a1 - a0) * i / n); R = r1 if i % 2 else r1 * .9; p.c.drawLine(x + np.cos(t) * r0, y + np.sin(t) * r0, x + np.cos(t) * R, y + np.sin(t) * R, skia.Paint(AntiAlias=True, StrokeWidth=4, Color=col(MUST)))
H_ = lambda s=False: cut(mono(heart(s)), 12, 7)
def m1():
    p = Page(CREAM, 1); rays(p, 540, 860, 480, 640, 60, 0, 360); disc(p, 540, 860, 460, BLUE); cx, cy, s = 540, 900, .98; p.put(H_(), cx + 20 * s, cy + 20 * s, s, 0, 30)
    for x, y in [(330,560),(430,700),(330,800),(560,840),(640,620),(520,980),(700,780)]: p.hole(*hp(x, y, cx, cy, s), 31)
    p.thread([(-30,1640),(140,1560),(200,1330),(300,1180), hp(330,800,cx,cy,s)], 18); p.thread([hp(560,840,cx,cy,s), (700,1080), (820,1230), (980,1290), (1110,1230)], 18); p.strip('قلبك مخرّم', 540, 1540, 190, INK, WHITE, -3, lift=16); return p
def m2():
    p = Page(CREAM, 2); disc(p, 430, 820, 470, RED); p.put(torn(300, 2100, MUST, 9, rough=12), 965, 960, 1, 2, 8); p.put(cut(asset('u_galen'), 12, 6), 470, 930, .93, 0, 30); p.put(cut(mono(wall()[:1150]), 11, 8), 930, 860, .62, 2, 26)
    for i, (x, y) in enumerate([(915,640),(945,830),(910,1010)]): p.dot(x, y, 27, 4, seed=i)
    p.put(torn(1200, 620, CREAM, 14, rough=16), 520, 1700, 1, -3, 16); p.strip('جالينوس', 420, 1460, 210, INK, WHITE, -3, lift=18); p.thread([(-30,1690),(260,1740),(560,1680),(820,1740),(1110,1660)], 18); return p
def m3():
    p = Page(CREAM, 3); disc(p, 560, 800, 500, BLUE); p.text('لأ', 790, 760, 900, WHITE); p.put(cut(asset('u_nafis'), 12, 6), 420, 900, 1.22, 0, 34); p.put(torn(1250, 640, CREAM, 24, rough=16), 520, 1740, 1, 3, 18); p.strip('ابن النفيس', 540, 1490, 200, INK, WHITE, 2, lift=18); p.thread([(-30,1730),(300,1690),(620,1760),(1110,1700)], 18); return p
def m4():
    p = Page(CREAM, 4); disc(p, 540, 620, 480, MUST, True); p.put(cut(mono(lungs()), 12, 7), 540, 600, .92, 0, 20); cx, cy, s = 520, 1180, .72; p.put(H_(True), cx + 20 * s, cy + 20 * s, s, 0, 30); h = lambda x, y: hp(x, y, cx, cy, s)
    p.thread([h(330,740), h(430,860), h(500,820), h(470,680), h(545,520), h(600,400), h(540,300), h(420,262), (320,830), (250,640)], 20, (120,20,30), 10); p.thread([h(600,400), h(660,310), h(760,265), (800,830), (850,640)], 20, (120,20,30), 10); p.thread([(850,640), (950,770), (935,930), h(930,400), h(780,470), h(660,530), h(670,640), h(690,800), h(670,930)], 20, (220,26,30), 12); p.needle(*h(655,985), 104, 170, 16, 14); p.strip('طريق تاني', 540, 1640, 180, RED, WHITE, -2, lift=18); return p
if A != 'sheet': globals()['m' + A]().save(OUT + f'm{A}.jpg')
else:
    w, h, g = 540, 960, 48; P = Page((34,29,27), 9, 4 * w + 5 * g, 2400); P.text('مود بورد: ابن النفيس', P.w - g, 130, 110, WHITE, None, 'r'); I = lambda f, W_, H_: sk(cv2.cvtColor(cv2.resize(cv2.imread(f), (W_, H_), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA))
    for i, (t, c) in enumerate([('البطل وسط دايرة', 1), ('خلفية ولون لكل شخصية', 2), ('الكلمة ورا الشخصية', 3), ('الخيط الأحمر بيحكي', 4)]): x = P.w - (i + 1) * (w + g); P.c.drawImage(I(OUT + f'm{c}.jpg', w, h), x, 200); P.text(t, x + w, 1230, 46, WHITE, SANS, 'r')
    y = 1340; P.text('الألوان', P.w - g, y + 30, 80, WHITE, None, 'r')
    for i, (c, n, q) in enumerate([(CREAM,'ورق','الأرضية'),(INK,'حبر','الحفر والكلام'),(BLUE,'أزرق','ابن النفيس'),(MUST,'خردلي','الرئة والطريق'),(RED,'أحمر','الخيط وجالينوس')]): x = P.w - g - 210 - i * 232; P.put(torn(200, 240, c, 60 + i, rough=6), x + 105, y + 210, 1, (-2, 2)[i % 2], 10); P.text(n, x + 205, y + 400, 42, WHITE, SANS, 'r'); P.text(q, x + 205, y + 450, 28, (190,178,160), SANS, 'r')
    P.text('الخامات', P.w - g, y + 590, 80, WHITE, None, 'r')
    for i, (f, b, n) in enumerate([(1,(300,620,720,1040),'حفر قديم'),(2,(60,1380,480,1800),'ورق مقطوع'),(3,(540,300,960,720),'تنقيط طباعة'),(4,(560,820,980,1240),'خيط')]): im = cv2.imread(OUT + f'm{f}.jpg')[b[1]:b[3], b[0]:b[2]]; x = P.w - g - 262 - i * 290; P.c.drawImage(sk(cv2.cvtColor(cv2.resize(im, (262, 262), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA)), x, y + 630); P.text(n, x + 262, y + 950, 34, WHITE, SANS, 'r')
    u = cv2.imread(OUT + 'user1.webp')[20:, :495]; hh = 900; ww = int(u.shape[1] * hh / u.shape[0]); P.c.drawImage(sk(cv2.cvtColor(cv2.resize(u, (ww, hh), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGBA)), 330, 1330); P.text('صورتك: أصل الستايل', 330 + ww, 2290, 44, WHITE, SANS, 'r'); P.save(OUT + 'moodboard.jpg')
