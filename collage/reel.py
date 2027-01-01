"""The making-of reel, 1080x1920, cut to the narration.  reel.py still t.. | render a b | sound | mux"""
import reel_open as RO; from reel_open import *
D1 = 2.7; EXS = [(39.9, 47.8), (61.5, 67.1), (68.4, 73.2)]; EX = round(sum(b - a for a, b in EXS), 3); HOLD_T = 39.8; X_IN = HOLD_T + D1                     # longer chat; then the liveliest 18 s of the film itself
DUR = 48.7 + D1 + EX; GAP0, GAP = 33.80, 3.0 + D1                       # the comic pause is opened after this word
new = lambda T: T if T < 36.7 else T + D1 if T < HOLD_T else T + D1 + EX  # scene clock -> film clock
live.VW, live.VH = VW, VH; WHT, DK, DK2, PINR, GRN = (255, 255, 255), (27, 27, 28), (52, 52, 54), (230, 0, 35), (52, 168, 83)
X0, Y0 = 540, 960
def A_(w, s=1.): return min(1., 960 / w.width()) * s
@functools.lru_cache(200)
def W_(t, z, k, f=None): return word(t, z, k, f)
def slam(c, txt, x, y, t, t0, t1=99., z=300, k=CRM, r=-3., s=1., out=-1, f=None):
    """a word lands hard, breathes, and is thrown away"""
    u = ramp(t, t0, t0 + .13)
    if u <= 0 or t >= t1 + .2: return
    i = W_(txt, z, k, f); q = t - t0 - .13; sh = math.exp(-q * 13) * math.sin(q * 80) if q > 0 else 0; o = ei(ramp(t, t1, t1 + .2), 2)
    im(c, i, x + 10 * sh, y + 8 * sh + out * 900 * o, A_(i, s) * 2.5 ** (1 - eo(u, 2)) * (1 + .025 * min(2.2, max(0, q))), min(1, u * 2) * (1 - o * .6), r * (1 + 2 * o))
def iris(c, x, y, u, f, p=1.8):
    if u <= 0: return
    if u >= 1: f(); return
    q = skia.Path(); q.addCircle(x, y, 2250 * ei(u, p)); c.save(); c.clipPath(q, True); f(); c.restore()
def whip(c, u, fa, fb, dx=0, dy=-1):
    """both scenes slide together, fast"""
    u = eio(u)
    if u < 1: c.save(); c.translate(dx * VW * u, dy * VH * u); c.clipRect(skia.Rect.MakeWH(VW, VH)); fa(); c.restore()
    if u > 0: c.save(); c.translate(dx * VW * (u - 1), dy * VH * (u - 1)); c.clipRect(skia.Rect.MakeWH(VW, VH)); fb(); c.restore()
def cur(c, P, t, clicks=(), s=3.2, k=CRM):
    """P: (time, x, y) stops joined by arcs; clicks: times"""
    if t < P[0][0] or t > P[-1][0]: return
    for (a, x, y), (b, x2, y2) in zip(P, P[1:]):
        if a <= t <= b: m = eio(ramp(t, a, b)); d = math.hypot(x2 - x, y2 - y); X, Y = x + (x2 - x) * m, y + (y2 - y) * m - .12 * d * math.sin(math.pi * m); break
    dn = max([es(ramp(t, q - .07, q)) * (1 - ramp(t, q + .03, q + .13)) for q in clicks] or [0])
    for q in clicks: ring(c, X, Y, ramp(t, q, q + .45), k, 360)
    hand(c, X, Y, dn, s)
def pill(t_, k, tk, z=54, f=None): w = Word(t_, f or SANS, z, None); b = w.path().computeTightBounds(); H_ = z * 2.05; return surf(b.width() + z * 1.6, H_, lambda c: (c.drawRRect(rr(b.width() + z * 1.6, H_, H_ / 2), PT(k)), c.translate(z * .8 - b.left(), H_ / 2 - b.centerY()), c.drawPath(w.path(), PT(tk))))
def png(n): a = cv2.imread(O + n + '.png', -1); return sk(np.dstack([a[..., 3]] * 4).copy()).withDefaultMipmaps()
GPT, PIN = png('openai'), png('pinterest')
def logo(c, i, x, y, r, a=0., k=WHT, op=1.): c.save(); c.translate(x, y); c.rotate(a); c.scale(r / 400, r / 400); c.drawImage(i, -400, -400, LIN, skia.Paint(Alphaf=op, ColorFilter=skia.ColorFilters.Blend(col(k), skia.BlendMode.kSrcIn))); c.restore()
@functools.lru_cache(16)
def full(i): return sk(cv2.cvtColor(cv2.imread(f'{O}film/{i:04d}.jpg'), cv2.COLOR_BGR2RGBA)).withDefaultMipmaps()
def bleed(c, i, x=540., y=960., s=1., r=0., rad=0.): c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); (c.clipRRect(rr(VW, VH, rad, -540, -960), True) if rad else None); m = full(i); c.drawImageRect(m, skia.Rect.MakeXYWH(-540, -960, VW, VH), LIN); c.restore()
def soft(c, x, y, w, h, r, a=.4, b=40): c.drawRRect(rr(w, h, r, x - w / 2, y - h / 2 + 24), PT((0, 0, 0), a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)))
blur = lambda p, s: Pic(surf(p.w, p.h, lambda c: (c.clipRRect(rr(p.w, p.h, 30), True), c.drawImage(p.v[0][0], 0, 0, LIN, skia.Paint(ImageFilter=skia.ImageFilters.Blur(s, s, skia.TileMode.kClamp))))), False)
PINS = [blur(p, 9) for p in WALL]
# ---- 1  the request
def notif(c, x, y, s, r=0., a=1.):
    c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); soft(c, 0, 0, 940, 330, 70, .5 * a); c.drawRRect(rr(940, 330, 70, -470, -165), PT(CRM)); c.drawCircle(360, -10, 74, PT(ORG)); c.drawCircle(360, -32, 25, PT(CRM)); q = skia.Path(); q.addArc(skia.Rect.MakeXYWH(315, 2, 90, 80), 180, 180); c.drawPath(q, PT(CRM)); put_ar(c, 'رسالة جديدة', 255, -64, 42, (120, 112, 98)); put_ar(c, 'الآن', -420, -64, 38, (150, 142, 128), 'l'); put_ar(c, 'عايز فيديو كولاج', 255, 18, 66, BLK); put_ar(c, 'عن ابن النفيس', 255, 104, 66, BLK); c.drawCircle(-410, 90, 17, PT(RED)); c.restore()
def s1(c, t):
    bg(c, (70, 34, 36), (16, 13, 16)); cam = Cam(60 * math.sin(t), -120 * t, -1500 + 90 * t, .08 * math.sin(t * .9), 0, .05); L = [(film2_(s0 + int(t * 24)), (x, y, z), .9, rot(ry, 0, rz)) for s0, x, y, z, ry, rz in ((700, -520, -700, 500, .4, .1), (1300, 560, -520, 800, -.4, -.1), (300, -640, 560, 700, .4, -.08), (2040, 620, 640, 500, -.4, .1), (1560, 0, 1100, 1000, 0, .05), (1950, 40, -1150, 1100, 0, -.04))]; cards(c, cam, L); c.drawRect(skia.Rect.MakeWH(VW, VH), PT((16, 10, 14), .34 + .34 * es(ramp(t, .6, .8))))
    u = spring(ramp(t, -.14, .9), 1.9, 6); bz = sum(math.exp(-max(0, t - q) * 7) * math.sin(max(0, t - q) * 130) * (t > q) for q in (.12, .5)); g = ei(ramp(t, 1.9, 2.16), 2.4); notif(c, 540 + 9 * bz, 700 - 900 * (1 - u), (1.02 + .03 * t) * (1 + .1 * g), 1.6 * bz - 2)
    slam(c, 'فيديو كولاج', 540, 1080, t, .70, 1.86, 190, CRM, -3, out=1); slam(c, 'ابن النفيس', 540, 1330, t, 1.44, 1.86, 290, YEL, -3, out=1)
    cur(c, [(1.05, 1150, 1800), (1.72, 620, 760), (2.3, 620, 760)], t, (1.84,))
# ---- 2  Claude gets the prompt (the approved opening, run faster)
def tau(t): return float(np.interp(t, [1.98, 2.34, 2.62, 3.40, 3.72, 3.98, 4.0, 4.33], [.25, .75, 1.25, 2.45, 3.12, 3.62, 4.55, 5.0]))
def s2(c, t): RO.draw(c, tau(t))
# ---- 3  "you think I'm serious?" and the tape runs back
def s3(c, t):
    c.drawRect(skia.Rect.MakeWH(VW, VH), PT(ORG)); burst(c, 540, 900, 1250 + 60 * (t - 4.3), t, 1.2, .5 * (t - 4.3), .07, (203, 102, 70)); slam(c, 'فاكرني', 540, 560, t, 4.36, 5.42, 330, BG_, -4); slam(c, 'بتكلم', 540, 850, t, 4.72, 5.42, 300, INK, 3); slam(c, 'بجد؟', 540, 1250, t, 5.04, 5.42, 520, BG_, -4, out=1)
    if t > 5.42:
        p = eio(ramp(t, 5.45, 6.98)) * 9.; u = back(ramp(t, 5.42, 5.72), 1.2); cam = Cam(0, 0, -1500 - 500 * (1 - u), .0, 0, -.05 * u)
        for i in range(-3, 13): x = (p - i) * 760; d = abs(x) / 760; card(c, cam, film(int(2440 - i * 250 - p * 20) % 2500), (x, 150 + 1400 * (1 - u), 260 * min(d, 2)), .92, rot(-.35 * max(-1, min(1, x / 760)))) if d < 2.6 else None
        slam(c, 'عملته إزاي', 540, 330, t, 6.1, 6.95, 250, BG_, -3)
        for i in range(3): e = ramp(t, 5.7 + i * .06, 5.85 + i * .06); d = (t * 3 - i * .33) % 1; x = 640 - i * 100; q = skia.Path(); q.addPoly([skia.Point(x - 40, 540), skia.Point(x + 40, 485), skia.Point(x + 40, 595)], True); c.drawPath(q, PT(INK, e * (.35 + .65 * (1 - d)))) if t < 6.95 else None
# ---- 4  the idea and the script
def gpt_top(c, t, t0, y1=250, r1=62): u = back(ramp(t, t0, t0 + .32), 1.5); m = eio(ramp(t, t0 + .42, t0 + .85)); logo(c, GPT, 540, 860 + (y1 - 860) * m, (270 + (r1 - 270) * m) * u, 200 * eo(ramp(t, t0, t0 + .9)) + 14 * t)
CAP = ROOT + '/build/cap/'; capt = lambda n: sk(cv2.cvtColor(cv2.imread(CAP + n), cv2.COLOR_BGR2RGBA)).withDefaultMipmaps()
CHAT, PAGE, ASK = capt('chat.jpg'), Pic(capt('pins.jpg'), False), capt('ask.png')                       # the designer's own recordings, stitched into pages
def chatwin(t):
    """the real conversation in a clean window, scrolled smoothly"""
    W, H = 1040, 1290; y = 250 + 60 * (t - 7.8) + 900 * eio(ramp(t, 8.55, 9.1)) + 760 * eio(ramp(t, 9.72, 10.16)); k = W / 980
    def f(c):
        c.clipRRect(rr(W, H, 54), True); c.drawRect(skia.Rect.MakeWH(W, H), PT((24, 24, 24))); c.save(); c.translate(0, 120); c.scale(k, k); c.drawImage(CHAT, 0, -y, LIN); c.restore(); c.drawRect(skia.Rect.MakeWH(W, 120), PT((44, 44, 46))); logo(c, GPT, W - 74, 60, 34, 120 * t); put_ar(c, 'شات جي بي تي', W - 130, 76, 46, WHT)
        for i, q in enumerate(((237, 106, 94), (245, 191, 79), (98, 197, 84))): c.drawCircle(60 + i * 44, 60, 13, PT(q))
        c.drawRRect(rr(W - 4, H - 4, 52, 2, 2), PT(WHT, .25, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    return Pic(surf(W, H, f), False)
def s4(c, t):
    bg(c, (76, 76, 82), DK, .5, .55); m = ei(ramp(t, 7.62, 7.86), 2); gpt_top(c, t, 7.02, 860, 270) if m <= 0 else logo(c, GPT, 540, 860 - 1600 * m, 270, 200 + 14 * t + 200 * m)
    u = back(ramp(t, 7.64, 8.02), 1.15)
    if u > 0: cam = Cam(0, 0, -1500 + 60 * es(ramp(t, 8.6, 9.5)) + 20 * (t - 7.7), 0); card(c, cam, chatwin(t), (0, 190 + 1700 * (1 - u), 60), .93, rot(.11 * math.sin(t * 2.1) + .5 * (1 - u), -.5 * (1 - u), -.025 + .02 * math.sin(t * 2)))
    slam(c, 'شات جي بي تي', 540, 290, t, 8.46, 9.48, 300, WHT, -3); slam(c, 'الفكرة', 540, 290, t, 9.62, 9.92, 340, YEL, -3); slam(c, 'الاسكريبت', 540, 290, t, 10.0, 99, 330, WHT, -3)
# ---- 5  the hunt for a reference
def wall(c, t, dim, hunt=True):
    """the real board"""
    u = ramp(t, 10.45, 13.1); z = 1.62 + .5 * eio(ramp(t, 11.0, 11.4)) - .42 * eio(ramp(t, 11.5, 11.85)); cx = 1530 - 190 * eio(ramp(t, 10.95, 11.4)) + 110 * eio(ramp(t, 11.5, 11.9)); cy = 640 + 110 * u + 200 * eio(ramp(t, 11.45, 11.95)); cam = Cam(0, 0, -1500, .012 * math.sin(t * 1.5), 0, .02 * math.sin(t * 1.1)); c.drawRect(skia.Rect.MakeWH(VW, VH), PT(WHT)); card(c, cam, PAGE, ((945 - cx) * z, (806 - cy) * z, 0), z); c.drawRect(skia.Rect.MakeWH(VW, VH), PT((70, 4, 12), dim)) if dim > 0 else None
def s5a(c, t): bg(c, (200, 24, 36), (96, 8, 16)); wall(c, t, .72 * es(ramp(t, 11.75, 12.0)) * (1 - ramp(t, 12.9, 13.1))); cur(c, [(10.75, 1100, 1500), (11.1, 330, 700), (11.4, 780, 1100), (11.7, 380, 1350), (12.0, 900, 1700), (12.3, 1300, 2100)], t); slam(c, 'الريفرنس', 540, 860, t, 11.98, 12.68, 380)
def s5b(c, t):
    m = eio(ramp(t, 13.42, 13.78)); u = back(ramp(t, 12.9, 13.2), 1.5); wall(c, t, 0); c.drawRect(skia.Rect.MakeWH(VW, VH), PT(PINR, .9 - .12 * ramp(t, 13.5, 14.0))); y = 900 - 120 * m; R = (300 + (76 - 300) * m) * u; w = 940 * back(ramp(t, 13.5, 13.85), 1.1); z = 1 + .05 * ramp(t, 13.8, 14.9)
    c.save(); c.translate(540, y); c.scale(z, z)
    if w > 10: soft(c, 0, 0, w, 190, 95, .35); c.drawRRect(rr(w, 190, 95, -w / 2, -95), PT(WHT)); n = int(10 * ramp(t, 13.98, 14.62)); X = 400 - (put_ar(c, 'كولاج آرت'[:n], 400, 30, 84, BLK) + 18 if n else 0); c.drawRRect(rr(7, 96, 3, X - 7, -48), PT(PINR)) if t > 13.85 and (t % .4 < .25 or n < 9) else None
    x = -375 * m; c.drawCircle(x, 0, R * 1.0, PT(WHT)); logo(c, PIN, x, 0, R * 1.02, -360 * (1 - eo(ramp(t, 12.9, 13.5))), PINR); c.restore(); cur(c, [(14.0, 1150, 1700), (14.6, 200, 810), (15.2, 200, 810)], t, (14.72,))
import soundfile as _sf; _x = _sf.read(O + 'film2.wav', dtype='float32')[0].mean(1)[:12 * 48000]; ENV = np.sqrt((_x[:len(_x) // 800 * 800].reshape(-1, 800) ** 2).mean(1)); ENV = ENV / np.percentile(ENV, 97); STX = (0, 1500, 3000)
def s5c(c, t):
    g = (es(ramp(t, 15.0, 16.2)) * .05 + eio(ramp(t, 16.18, 16.6)) * .95) * 1. + (eio(ramp(t, 17.28, 17.7))); X = 1500 * g; z = 1 - .22 * (math.sin(math.pi * ramp(t, 16.18, 16.6)) + math.sin(math.pi * ramp(t, 17.28, 17.7))); bg(c, (252, 246, 232), (238, 226, 200)); c.save(); c.translate(540, 960); c.scale(z, z); c.rotate(-2 * math.sin(math.pi * ramp(t, 16.18, 16.6)) * 3); c.translate(-X, 0)
    for i in range(-1, 9): c.drawCircle(i * 520 + 90, 790 - (i % 2) * 1210, 190, PT((246, 186, 44) if i % 3 else RED, .9))                     # dots of colour give the pan its speed
    # 1 transitions: a real cut of the film plays, the move is traced over it
    a = back(ramp(t, 14.95, 15.25), 1.3); c.save(); c.translate(0, 130); c.scale(a, a); c.rotate(-2); soft(c, 0, 0, 760, 1350, 50); f = int(np.interp(t, [15.0, 15.45, 15.8, 16.5], [950, 962, 974, 994])); p = film(f).v[0][0]; c.scale(1.17, 1.17); c.drawImage(p, -324, -576, LIN); c.restore()
    for s in (-1, 1):
        u = es(ramp(t, 15.45, 15.85)); q = skia.Path(); q.moveTo(-470 * s, 560 * s + 130); q.cubicTo(-200 * s, 700 * s + 130, 380 * s, 330 * s, 440 * s, -40 * s + 130); m = skia.PathMeasure(q, False); d = skia.Path(); m.getSegment(0, m.getLength() * u, d, True); c.drawPath(d, PT(RED if s > 0 else BLU, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=16, StrokeCap=skia.Paint.kRound_Cap)) if u > 0 else None
        if u > 0:
            pt, tg = m.getPosTan(m.getLength() * u); c.save(); c.translate(pt.x(), pt.y()); c.rotate(math.degrees(math.atan2(tg.y(), tg.x()))); h = skia.Path(); h.addPoly([skia.Point(46, 0), skia.Point(-22, -40), skia.Point(-22, 40)], True); c.drawPath(h, PT(RED if s > 0 else BLU)); c.restore()
    slam(c, 'الترانزيشنز', 0, -690, t, 15.28, 99, 220, BLK, -2)
    # 2 framing: thirds, a box on the face, a camera path
    c.save(); c.translate(1500, 130); c.rotate(1.5); soft(c, 0, 0, 760, 1350, 50); p = film(min(1010, 984 + int((t - 16.3) * 14)) if t > 16.3 else 984).v[0][0]; c.save(); c.scale(1.17, 1.17); c.drawImage(p, -324, -576, LIN); c.restore(); c.drawRRect(rr(758, 1348, 52, -379, -674), PT(BLK, .28 * ramp(t, 16.5, 16.7)))
    for i, (x0, y0, x1, y1) in enumerate(((-126, -674, -126, 674), (126, 674, 126, -674), (-379, -225, 379, -225), (379, 225, -379, 225))): u = es(ramp(t, 16.55 + i * .07, 16.8 + i * .07)); line(c, x0, y0, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 5, WHT) if u > 0 else None
    u = back(ramp(t, 16.95, 17.15), 2); 
    if u > 0:
        for sx in (-1, 1):
            for sy in (-1, 1): x, y = -70 + sx * 210 * (2 - u), -290 + sy * 220 * (2 - u); line(c, x, y, x - sx * 90, y, 15, YEL); line(c, x, y, x, y - sy * 90, 15, YEL)
    c.restore(); slam(c, 'الكادرات', 1500, -690, t, 16.58, 99, 260, BLK, 2)
    # 3 sound: the film's own track as bars, which then swallow the frame
    gr = ei(ramp(t, 18.95, 19.36), 2); n = 11
    for i in range(n): h = 120 + 620 * min(1.4, ENV[int((t * 60 + i * 9) % (len(ENV) - 1))]) * (.55 + .45 * math.sin(i * 1.7 + t * 9) ** 2) * ramp(t, 17.3 + i * .02, 17.6 + i * .02) + 2600 * gr; w = 56 + 60 * gr; c.drawRRect(rr(w, h, 28 * (1 - gr), 3000 + (i - 5) * 92 * (1 + .1 * gr) - w / 2, 140 - h / 2), PT(RED if gr > .0 or i % 3 else BLU if i % 2 else YEL))
    slam(c, 'الساوند إفكت', 3000, -690, t, 17.84, 18.95, 240, BLK, -2); c.restore()
# ---- 6  the look clears up, the scenes come out
def s6a(c, t):
    bg(c, RED, (120, 12, 16)); u = back(ramp(t, 19.36, 19.7), 1.3); b = 26 * (1 - es(ramp(t, 20.28, 20.55))); s = (1.5 + .06 * (t - 19.4)) * u; c.save(); c.translate(540, 1030); c.rotate(-3 + 2 * (t - 19.4)); soft(c, 0, 0, 630 * u, 900 * u, 50); c.scale(s, s); c.clipRRect(rr(420, 600, 30, -210, -300), True); c.drawImage(WALL[0].v[0][0], -210, -300, LIN, skia.Paint(ImageFilter=skia.ImageFilters.Blur(b / 1.5, b / 1.5, skia.TileMode.kClamp)) if b > .3 else None); c.restore()
    f = max(0, 1 - abs(t - 20.45) / .1); c.drawRect(skia.Rect.MakeWH(VW, VH), PT(WHT, .35 * f)) if f else None
    for i, k in enumerate((CRM, BLK, YEL, BLU, (222, 60, 50))): u = back(ramp(t, 19.95 + i * .05, 20.2 + i * .05), 2); c.drawCircle(540 + (i - 2) * 170, 1610, 66 * max(0, u), PT(k)); c.drawCircle(540 + (i - 2) * 170, 1610, 66 * max(0, u), PT(CRM, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=7))
    slam(c, 'الستايل', 540, 380, t, 19.86, 20.75, 340)
def mosaic(p, n): a = p.v[0][0].toarray(colorType=skia.kRGBA_8888_ColorType); h, w = a.shape[:2]; b = cv2.resize(cv2.resize(a, (n, int(n * h / w)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST); b[..., 3] = a[..., 3]; return Pic(sk(b), False)
GEN = [(mosaic(p, 5), mosaic(p, 14), p) for p in WALL]
def s6b(c, t):
    bg(c, DK2, DK, .5, .3); cam = Cam(0, 90, -1500 - 250 * es(ramp(t, 20.9, 22.5)), .035 * math.sin(t * 1.9), 0, .04 - .04 * (t - 20.8)); L = []; fl = ei(ramp(t, 22.62, 22.98), 2)
    for n in range(12):
        t0 = 21.36 + n * .092; u = back(ramp(t, t0, t0 + .2), 1.3)
        if u <= 0: continue
        i, j = (1, 0, 2)[n % 3] - 1, n // 3; q = t - t0; p = GEN[n][0 if q < .16 else 1 if q < .3 else 2]; pu = .06 * max(0, 1 - abs(q - .32) / .1); L.append((p, (i * 352 * (1 - fl), (j * 408 - 110) * (1 - fl) + 60 * fl, 0 - 250 * fl * (n % 4)), (.9 * (420 / p.w) * min(1, 560 / p.h)) * u * (1 + pu) * (1 - .0 * fl) * .74, rot(.5 * (1 - min(1, u)), 0, (n - 6) * .03 * fl)))
    o = ei(ramp(t, 21.28, 21.48), 2); q = back(ramp(t, 20.8, 20.98), 1.5)
    if q > 0 and o < 1: c.save(); c.translate(540, 900 - 900 * o); c.rotate(-2); c.scale(1.5 * q, 1.5 * q); c.clipRRect(rr(652, 80, 24, -311, -39), True); c.drawImage(ASK, -344, -53, LIN); c.restore()
    cards(c, cam, L); c.drawRect(skia.Rect.MakeWH(VW, 560), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 300), skia.Point(0, 560)], [col(DK), col(DK, 0.)]))); logo(c, GPT, 540, 190, 62 * back(ramp(t, 20.84, 21.1), 1.6), 90 * t); slam(c, 'المشاهد', 540, 385, t, 21.5, 22.7, 300, WHT, -2)
# ---- 7  moving it
KF = [(130, 1500), (380, 1500), (380, 700), (560, 700), (760, 700), (700, 1180), (960, 1180)]
def s7a(c, t):
    bg(c, BLU, (8, 34, 54)); q = skia.Path(); q.moveTo(*KF[0]); q.cubicTo(*KF[1], *KF[2], *KF[3]); q.cubicTo(*KF[4], *KF[5], *KF[6])
    for i in range(1, 8): line(c, 0, i * 240, VW, i * 240, 2, WHT, .12); line(c, i * 135, 0, i * 135, VH, 2, WHT, .12)
    fd = 1 - ramp(t, 24.2, 24.35); m = skia.PathMeasure(q, False); u = es(ramp(t, 23.05, 24.2)); d = skia.Path(); m.getSegment(0, m.getLength() * u, d, True); c.drawPath(d, PT(YEL, fd, Style=skia.Paint.kStroke_Style, StrokeWidth=14, StrokeCap=skia.Paint.kRound_Cap)); pt, tg = m.getPosTan(m.getLength() * u)
    for a, b in ((0, 1), (3, 2), (3, 4), (6, 5)):
        e = back(ramp(t, 23.0 + a * .15, 23.25 + a * .15), 1.5); x, y = KF[a]; x2, y2 = KF[b]; line(c, x, y, x + (x2 - x) * e * .7, y + (y2 - y) * e * .7, 5, WHT, .7 * fd); c.drawCircle(x + (x2 - x) * e * .7, y + (y2 - y) * e * .7, 16 * max(0, e), PT(WHT, fd)); c.save(); c.translate(x, y); c.rotate(45); k = 34 * max(0, e); c.drawRect(skia.Rect.MakeXYWH(-k, -k, 2 * k, 2 * k), PT(CRM, fd)); c.restore()
    p = WALL[4]; c.save(); c.translate(pt.x(), pt.y() - 40); c.rotate(math.degrees(math.atan2(tg.y(), tg.x())) * .28); k = (.72 + .1 * math.sin(t * 9)) * (1 + 1.9 * ei(ramp(t, 24.1, 24.3))) ; c.scale(k, k); c.drawImage(p.v[0][0], -p.w / 2, -p.h / 2, LIN, skia.Paint(Alphaf=1 - ramp(t, 24.16, 24.3))); c.restore(); slam(c, 'التحريك', 540, 900, t, 24.22, 24.95, 420, CRM, -4)
GULP = [(26.05 + i * .2, k, v) for i, (k, v) in enumerate((('p', 'الفكرة'), ('i', 0), ('p', 'الاسكريبت'), ('i', 2), ('i', 7), ('p', 'الريفرنس'), ('i', 4), ('i', 9), ('p', 'المشاهد'), ('i', 1)))]
def s7b(c, t):
    bg(c, BG_, (236, 230, 214)); got = sum(1 for g in GULP if t > g[0] + .58); pu = sum(math.exp(-(t - g[0] - .58) * 9) for g in GULP if t > g[0] + .58); R = 150 * back(ramp(t, 24.98, 25.3), 1.6) + 9 * got + 26 * min(1.5, pu); R *= 1 - .5 * es(ramp(t, 28.72, 28.92)); ex = ei(ramp(t, 28.92, 29.16), 1.6)
    for n, (t0, k, v) in enumerate(GULP):
        u = ramp(t, t0, t0 + .62)
        if not 0 < u < 1: continue
        a = n * 2.4 + .6 + 1.5 * ei(u, 2); r = 760 * (1 - ei(u, 2.6)); x, y = 540 + r * .42 * math.cos(a), 1000 + r * math.sin(a) * (1 if math.sin(a) > 0 else .3); s = (1.25 if k == 'p' else .8) * (1 - .88 * ei(u, 4)) * back(ramp(u, 0, .28), 1.6); im(c, pill(v, (RED, BLU, YEL, BLK)[n % 4], CRM if n % 4 != 2 else BLK, 76) if k == 'p' else WALL[v].v[0][0], x, y, s, 1, 14 * math.sin(n * 2) + 60 * ei(u, 3))
    burst(c, 540, 1000, R if ex <= 0 else 80 * math.exp(4.9 * ex), t, 1.3, 2.2 * t if t > 25.3 else 2.2 * t - 3 * (1 - eo(ramp(t, 24.98, 25.4))), .06 + .05 * min(1, pu)); slam(c, 'كل الداتا', 540, 400, t, 26.42, 28.6, 300, INK, -3)
    if ex > .6: c.drawCircle(540, 1000, 2200 * ramp(ex, .6, 1), PT(ORG))
def moving(t): return 1000 + int((t - 29.86) * 24) if t < 30.9 else int(760 + (t - 30.9) * 24) if t < 31.9 else int(1182 + (t - 31.9) * 24)
def s7c(c, t):
    """layers fall into place, then the same picture starts to move; it becomes version one"""
    fx = ramp(t, 30.35, 30.6); bg(c, ORG if fx < .5 else (40, 40, 46), (176, 74, 46) if fx < .5 else BLK) if fx in (0., 1.) else bg(c, tuple(a + (b - a) * fx for a, b in zip(ORG, (40, 40, 46)))); ex = 1 - eio(ramp(t, 29.2, 29.82)); R = rot(-.62 * ex + .05 * math.sin(t * 1.4), .10 * ex, 0); cam = Cam(0, -60, -1500 - 200 * ex - 20 * (t - 29.8)); P = np.array([0, 90., 0])
    if t < 29.86: [card(c, cam, p, P + R @ np.array([0, -900 * (1 - back(ramp(t, 29.0 + i * .045, 29.28 + i * .045), 1.2)) * (1 if i % 2 else -1), -(i - 3) * 190 * ex]), .74, R) for i, p in enumerate(LAY) if t > 29.0 + i * .045]
    else: pop_ = 1 + .05 * math.exp(-(t - 29.86) * 9) * math.cos((t - 29.86) * 30); card(c, cam, film(moving(t)), P, 1.233 * pop_, R)
    slam(c, 'الموشن', 540, 260, t, 29.84, 30.4, 300, BG_, -3); slam(c, 'أول نسخة', 540, 260, t, 31.0, 32.5, 290, YEL, -3)
    for i, (x, y, w, h, tx, t0) in enumerate(((430, 700, 210, 190, 'كبّر ده', 32.1), (640, 1290, 250, 150, 'أسرع شوية', 32.45), (330, 1080, 170, 170, 'لأ مش كده', 32.8))):
        u = es(ramp(t, t0, t0 + .24)); 
        if u > 0: q = skia.Path(); q.addPoly([skia.Point(x + (w + 16 * a / 400) * math.cos(math.radians(a - 100)), y + (h - 12 * a / 400) * math.sin(math.radians(a - 100))) for a in np.linspace(0, 400 * u, 60)], False); c.drawPath(q, PT(RED, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=16, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)); v = back(ramp(t, t0 + .14, t0 + .34), 1.8); im(c, pill(tx, RED, CRM, 60), (760, 330, 760)[i], y + (h + 30) * (-1 if i == 0 else 1), max(0, v), 1, (-4, 3, 4)[i]) if v > 0 else None
    slam(c, 'التعديلات', 540, 260, t, 33.08, 99, 330, CRM, -3); cur(c, [(33.0, 1150, 1700), (33.45, 560, 960), (34.2, 560, 960)], t, (33.62,))
# ---- 8  hours of talking: the designer's own words
MS = [(('جميل اللي انت عملته', 'بس الكادرات تتظبط'), 1, 33.86), (('القلب يبقى أكبر',), 1, 34.56), (('سرعة الدم تبقى أسرع',), 1, 35.12), (('تمام هيتعمل',), 0, 35.72), (('يا عم بطل غباء بقى', 'واعمل اللي بقولك عليه!'), 2, 36.36), (('خلاص دي آخر مرة',), 0, 37.3), (('فكك من أول مرة', 'نشوف الأوبشن التاني'), 1, 37.95), (('ظبط الساوند إفكت', 'اللي في الدقيقة 52:1'), 1, 38.75)]
def bubble2(L, me, z=74):
    g = [Word(l, SANS, z, None) for l in L]; B = [w.path().computeTightBounds() for w in g]; W_ = max(b.width() for b in B) + 92; lh = z * 1.42; H_ = lh * len(L) + 62; k, tk = ((CRM, BLK), (BLK, CRM), (RED, CRM))[me]
    def f(c):
        c.drawRRect(rr(W_, H_, 50, 22, 4), PT(k)); x = 22 + W_ if me else 22; s = 1 if me else -1; q = skia.Path(); q.moveTo(x - s * 50, H_ - 40); q.quadTo(x - s * 6, H_ - 12, x + s * 18, H_ + 4); q.quadTo(x - s * 40, H_ + 12, x - s * 84, H_ - 2); q.close(); c.drawPath(q, PT(k))
        for i, (w, b) in enumerate(zip(g, B)): c.save(); c.translate(22 + W_ - 46 - b.right(), 4 + 31 + lh * i + z * 1.0); c.drawPath(w.path(), PT(tk)); c.restore()
    return Pic(surf(W_ + 44, H_ + 18, f), False)
MB = [bubble2(l, me, 86 if me == 2 else 74) for l, me, _ in MS]; MY = np.cumsum([0] + [p.h + 30 for p in MB]); OKT = 39.94
def s8(c, t):
    bg(c, (252, 200, 66), (236, 160, 26)); hit = lambda m: m[2] + .1; sh = sum(math.exp(-(t - hit(m)) * 15) * math.sin((t - hit(m)) * 95) * (3.2 if m[1] == 2 else 1) for m in MS if 0 <= t - hit(m) < .6); out = ei(ramp(t, 40.98, 41.4), 2.2)
    slam(c, 'ساعات من الرغي', 540, 300 + 6 * sh, t, 33.78, OKT - .14, 260, BLK, -2); slam(c, 'خلصنا!', 540, 300, t, OKT, 41.0, 300, BLK, -3); up = 0.
    for i, m in enumerate(MS): n = max(0, MY[i + 1] - 1290); p = max(0, MY[i] - 1290); up += (n - p) * eo(ramp(t, m[2] - .06, m[2] + .2), 2)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 452 if out == 0 else 0, VW, VH)) if t > 34 else None; c.translate(9 * sh, 9 * sh)
    for i, (L, me, t0) in enumerate(MS):
        p = MB[i]; y = 480 + MY[i] + p.h / 2 - up; x = 1046 - p.w / 2 if me else 150 + p.w / 2
        if not me and t0 - .34 < t < t0 + .05:                                                     # the logo is typing
            v = back(ramp(t, t0 - .34, t0 - .22), 1.5); yy = 480 + MY[i] + 60 - up + (MY[i + 1] - max(MY[i], 1290) if 0 else 0); c.save(); c.translate(260, yy); c.scale(v, v); c.drawRRect(rr(190, 104, 52, -95, -52), PT(CRM)); [c.drawCircle((j - 1) * 46, -12 * max(0, math.sin(t * 14 - j)), 13, PT(ORG)) for j in range(3)]; c.restore()
        if not me and t > t0 - .34: burst(c, 78, 480 + MY[i] + 62 - up, 56 * back(ramp(t, t0 - .34, t0 - .16), 1.5) * (1 - out), t, 1.2, 1.5 * t, .07)
        if t < t0: continue
        a = ramp(t, t0, t0 + .12); q = max(0, t - t0 - .12); s = (4.5 if me == 2 else 1.9) ** (1 - eo(a, 2)) * (1 - .06 * math.exp(-q * 12) * math.sin(q * 40)); dr = (1.6 if me else -1.4) * math.sin(i * 2.3) + 9 * (1 - a) * (1 if me else -1)
        if i == 1: s *= 1 + .16 * math.exp(-max(0, t - 34.95) * 3.2) * (1 - math.cos(min(1, max(0, t - 34.85) / .14) * math.pi)) * (t > 34.85)   # "bigger" grows
        if i == 1: x -= (s - 1) * p.w / 2 if t > 34.8 else 0
        if i == 2: x += 1500 * (1 - eo(ramp(t, t0, t0 + .26), 4)); s = 1                              # "faster" shoots in
        if out: g = np.random.default_rng(i); x += ((x - 540) * 2 + g.uniform(-600, 600)) * out; y += ((y - 1000) * 2 - 200) * out; s *= 1 + 2.4 * out; dr += g.uniform(-90, 90) * out
        if y > 2400 or y < 100: continue
        c.save(); c.translate(x, y); c.rotate(dr); c.scale(s, s)
        if me and i == 1: c.translate(p.w / 2, 0); c.translate(-p.w / 2, 0)
        c.drawImage(p.v[0][0], -p.w / 2, -p.h / 2, LIN, skia.Paint(Alphaf=min(1, a * 3))); tk = back(ramp(t, 39.62 + (i - 2) * .14, 39.82 + (i - 2) * .14), 2)
        if tk > 0: X = (-p.w / 2 + 18) if me else (p.w / 2 - 18); Y = -p.h / 2 + 16; c.drawCircle(X, Y, 50 * tk, PT(GRN)); line(c, X - 22 * tk, Y, X - 5 * tk, Y + 18 * tk, 12, WHT); line(c, X - 5 * tk, Y + 18 * tk, X + 24 * tk, Y - 18 * tk, 12, WHT)
        c.restore()
    c.restore()
# ---- the film itself, full frame, with its own sound
def teaser(c, t):
    q = t - X_IN; u = q / EX
    for a, b in EXS:
        if q < b - a - 1e-6: break
        q -= b - a
    bleed(c, min(2507, int((a + q) * 24 + 1e-3)), 540, 960, 1 + .12 * (1 - eo(ramp(q, 0, .4)))); c.drawRRect(rr(880, 10, 5, 100, 150), PT(BLK, .28)); c.drawRRect(rr(880 * u, 10, 5, 980 - 880 * u, 150), PT(CRM)); c.drawCircle(980 - 880 * u, 155, 15, PT(RED))
CUTS = [X_IN + sum(b - a for a, b in EXS[:k]) for k in range(len(EXS))]
# ---- 9  the result, then its place on the profile
CT = [(38.5, 2380), (38.78, 740), (39.0, 330), (39.2, 1290), (39.4, 1545), (39.6, 2140), (39.8, 2470)]; PX, PY, PW = 540, 1215, 330
def prof(c, t):
    c.drawRect(skia.Rect.MakeWH(VW, VH), PT((250, 248, 244))); u = lambda a: back(ramp(t, a, a + .25), 1.3); G = (226, 221, 210); c.save(); c.translate(850, 300); c.scale(max(0, u(39.95)), max(0, u(39.95))); c.drawCircle(0, 0, 138, PT(ORG)); c.drawCircle(0, 0, 124, PT((250, 248, 244))); c.drawCircle(0, 0, 112, PT(BLK)); c.drawCircle(0, -28, 38, PT(CRM)); q = skia.Path(); q.addArc(skia.Rect.MakeXYWH(-66, 22, 132, 120), 180, 180); c.drawPath(q, PT(CRM)); c.restore()
    for i, (x, w) in enumerate(((560, 150), (340, 150), (120, 150))): e = max(0, u(40.0 + i * .05)); c.drawRRect(rr(w * .55 * e, 44, 14, x - w * .275 * e, 240), PT(BLK)); c.drawRRect(rr(w * e, 28, 14, x - w * .5 * e, 304), PT(G))
    e = max(0, u(40.1)); c.drawRRect(rr(420 * e, 40, 18, 990 - 420 * e, 480), PT(BLK)); c.drawRRect(rr(620 * e, 30, 15, 990 - 620 * e, 545), PT(G)); e = max(0, u(40.18)); c.drawRRect(rr(960 * e, 110, 30, 540 - 480 * e, 620), PT(BLU)); put_ar(c, 'متابعة', 540, 694, 56, CRM, 'c') if e > .6 else None
    for n in range(9):
        i, j = n % 3 - 1, n // 3
        if (i, j) == (0, 0): continue
        e = back(ramp(t, 40.05 + n * .035, 40.3 + n * .035), 1.2)
        if e > 0: bleed(c, (200, 806, 330, 1300, 1560, 1800, 2000, 2150, 1180)[n] + int((t - 40) * 24), PX + i * 352, 1080 + j * 610, PW / VW * e, 0, 60)
def s9(c, t):
    k = eio(ramp(t, 39.84, 40.32)); z2 = eio(ramp(t, 40.7, 41.3)); z3 = ei(ramp(t, 42.45, 42.85), 2); c.save(); Z = 1 + .28 * z2 + 1.9 * z3; fy = 960 + 60 * z2 + 60 * z3; c.translate(540, 960); c.rotate(-2.2 * z2 * (1 - z3) + .6 * math.sin(t * 2) * z2 * (1 - z3)); c.scale(Z, Z); c.translate(-540, -fy)
    if k > 0: prof(c, t)
    a, f0 = [q for q in CT if q[0] <= max(t, 38.5)][-1]; f = f0 + int((t - a) * 24); f = min(2507, f) if t < 39.8 else int(2470 + (t - 39.8) * 24) if t < 41.3 else int(20 + (t - 41.3) * 24); s = (1.05 + .25 * (t - a)) if k == 0 else 1 + (PW / VW - 1) * k; bleed(c, min(2507, f), 540, 960 + (1080 - 960) * k, s, -5 * math.sin(math.pi * k), 60 * (k > 0))
    if k > 0: w = PW + 22; c.drawRRect(rr(w, PW * 16 / 9 + 22, 30, 540 - w / 2, 1080 - PW * 8 / 9 - 11), PT(RED, ramp(t, 40.75, 40.95), Style=skia.Paint.kStroke_Style, StrokeWidth=12))
    c.restore()
    if t < 39.9: c.drawRect(skia.Rect.MakeWH(VW, VH), PT(BLK, .6 * ramp(t, 38.8, 38.9) * (1 - ramp(t, 39.6, 39.78)))); slam(c, 'هي دي', 540, 660, t, 38.84, 39.6, 300, CRM, -3); slam(c, 'النتيجة', 540, 960, t, 39.24, 39.6, 440, YEL, -3)
    u = back(ramp(t, 41.0, 41.25), 1.8); im(c, pill('الفيديو كامل هنا', RED, CRM, 74), 540, 590, u * (1 - ramp(t, 42.4, 42.5)), 1, -4) if u > 0 and t < 42.5 else None; cur(c, [(41.0, 1150, 1900), (41.6, 590, 1180), (42.1, 570, 1150), (42.6, 570, 1150)], t, (42.38,))
# ---- 10  write the word
def box3(c, x, y, s, a, gl=0.):
    """the package: the logo in a parcel that turns"""
    w = 300; R = rot(a, -.32, 0); cam = Cam(540 - x, 960 - y, -1500); F = []
    for n, (rx, k) in enumerate(((rot(0), ORG), (rot(math.pi / 2), (190, 92, 62)), (rot(math.pi), ORG), (rot(-math.pi / 2), (190, 92, 62)), (rot(0, math.pi / 2), (240, 158, 128)))):
        M = R @ rx; nn = M @ np.array([0, 0, -1.])
        if nn[2] < 0: F.append((M @ np.array([0, 0, -w * s]), M, n))
    for P, M, n in sorted(F, key=lambda f: -f[0][2]): card(c, cam, FACE[n], P, s * 2 * w / 600, M)
def face(k, lg): return Pic(surf(600, 600, lambda c: (c.drawRRect(rr(600, 600, 26), PT(k)), burst(c, 300, 300, 190, 0, 1.2, 0, 0, BG_) if lg else c.drawRect(skia.Rect.MakeXYWH(250, 0, 100, 600), PT(BG_, .85)))), False)
FACE = [face(ORG, 1), face((190, 92, 62), 1), face(ORG, 1), face((190, 92, 62), 1), face((240, 158, 128), 0)]
SK = [(f, 46.95 + .055 * n) for n, f in enumerate([(180, 1500), (820, 1610), (300, 1330), (880, 1350), (520, 1700), (150, 1720), (700, 1500)])]
def s10(c, t):
    bg(c, (70, 46, 110), (18, 14, 34)); burst(c, 540, 800, 1150, t, 1.2, .3 * t, .05, (92, 64, 140)); up = eio(ramp(t, 45.0, 45.4)); u = back(ramp(t, 42.9, 43.3), 1.4); fly = ei(ramp(t, 47.1, 47.62), 2.2); y = 1090 - 450 * up + 20 * math.sin(t * 3); s = (.86 - .18 * up) * u * (1 + 2.6 * fly); a = .5 + 1.1 * (t - 43) + 5 * (1 - eo(ramp(t, 42.9, 43.7))) + 2.5 * fly
    c.drawCircle(540, y, 420 * s, PT((255, 190, 150), .35, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120))); box3(c, 540, y, s, a) if u > 0 and fly < 1 else None
    slam(c, 'السكيل', 540, 430, t, 43.52, 44.98, 420, CRM, -3); slam(c, 'بتاعة الفيديو', 540, 1590, t, 44.1, 44.98, 190, YEL, -2, out=1)
    v = back(ramp(t, 45.1, 45.4), 1.2); o = ei(ramp(t, 47.5, 47.75), 2)
    if v > 0 and o < 1:
        c.save(); c.translate(540, 1180 + 900 * (1 - v) + 900 * o); z = 1 + .06 * es(ramp(t, 45.6, 46.5)); c.scale(z, z); soft(c, 0, 0, 980, 210, 105); c.drawRRect(rr(980, 210, 105, -490, -105), PT(WHT)); c.drawCircle(385, 0, 66, PT(BLK)); c.drawCircle(385, -16, 22, PT(CRM)); q = skia.Path(); q.addArc(skia.Rect.MakeXYWH(347, 12, 76, 66), 180, 180); c.drawPath(q, PT(CRM)); n = int(4 * ramp(t, 46.0, 46.36) + .01); sent = t > 46.78
        if n and not sent: X = 290 - put_ar(c, 'سكيل'[:n], 290, 40, 120, BLK, 'r') - 16
        else: X = 290; put_ar(c, 'اكتب كومنت', 270, 20, 62, (160, 156, 148))
        c.drawRRect(rr(8, 110, 4, X - 8, -55), PT(RED)) if t % .4 < .25 or 0 < n < 4 else None; dn = es(ramp(t, 46.7, 46.77)) * (1 - ramp(t, 46.8, 46.92)); c.scale(1, 1); c.save(); c.translate(-385, 0); c.scale(1 - .15 * dn, 1 - .15 * dn); c.drawCircle(0, 0, 74, PT(RED if n else (214, 208, 198))); line(c, 0, 28, 0, -26, 11, WHT); line(c, -24, -4, 0, -28, 11, WHT); line(c, 24, -4, 0, -28, 11, WHT); c.restore(); c.restore()
    for (x, y_), t0 in SK:
        w = ramp(t, t0, t0 + 1.0)
        if 0 < w < 1: im(c, pill('سكيل', (CRM, YEL, RED)[int(x) % 3], BLK if int(x) % 3 != 2 else CRM, 74), x + 30 * math.sin(t * 5 + x), y_ - 900 * eo(w, 2), back(ramp(w, 0, .2), 1.6) * (1 - ei(ramp(w, .6, 1))), 1, 8 * math.sin(t * 4 + x))
    cur(c, [(45.9, 1150, 1900), (46.5, 150, 1210), (47.3, 150, 1210)], t, (46.77,))
    if t > 47.4:
        k = spring(ramp(t, 47.42, 48.4), 1.8, 6); c.drawRect(skia.Rect.MakeWH(VW, VH), PT((18, 14, 34), .6 * ramp(t, 47.4, 47.6))); c.save(); c.translate(540, 760 - 1000 * (1 - k)); z = 1 + .05 * (t - 47.4); c.rotate(-2 + 1.3 * math.sin(t * 5)); c.scale(z, z); soft(c, 0, 0, 940, 330, 70, .5); c.drawRRect(rr(940, 330, 70, -470, -165), PT(CRM)); c.drawRRect(rr(190, 190, 44, 240, -95), PT(ORG)); burst(c, 335, 0, 66, t, 1.2, t * 2, .08, BG_); put_ar(c, 'رسالة جديدة', 195, -48, 46, (120, 112, 98)); put_ar(c, 'السكيل وصلتك', 195, 60, 88, BLK); c.drawCircle(-410, -100, 17, PT(RED)); c.restore(); slam(c, 'اكتب سكيل', 540, 1180, t, 47.62, 99, 290, YEL, -3)
# ---- joins
def draw(c, tn):
    if X_IN <= tn < X_IN + EX: teaser(c, tn); return
    t = tn if tn < 33.94 else 34. if tn < 38.42 + D1 else tn - D1 if tn < X_IN else tn - D1 - EX
    F = lambda f: (lambda: f(c, t))
    if t < 2.16:
        s1(c, t); g = ei(ramp(t, 1.9, 2.14), 2.2)
        if g > 0: w, h = 960 + 400 * g, 336 + 1900 * g; c.save(); c.clipRRect(rr(w, h, 70 * (1 - g), 540 - w / 2, 700 + 260 * g - h / 2), True); c.saveLayerAlpha(None, int(255 * min(1, g * 5 + .1))); s2(c, max(t, 1.98)); c.restore(); c.restore()
    elif t < 4.33: s2(c, t)
    elif t < 7.25: s3(c, t); iris(c, 540, 1060, ramp(t, 6.94, 7.24), F(s4))
    elif t < 10.45: s4(c, t)
    elif t < 10.8: whip(c, ramp(t, 10.45, 10.8), F(s4), F(s5a))
    elif t < 13.1: s5a(c, t); iris(c, 540, 900, ramp(t, 12.74, 13.06), F(s5b))
    elif t < 15.2: s5b(c, t); iris(c, 190, 780, ramp(t, 14.84, 15.18), F(s5c))
    elif t < 19.36: s5c(c, t)
    elif t < 20.78: s6a(c, t)
    elif t < 21.02: whip(c, ramp(t, 20.78, 21.02), F(s6a), F(s6b), -1, 0)
    elif t < 23.14: s6b(c, t); iris(c, 540, 1020, ramp(t, 22.86, 23.14), F(s7a))
    elif t < 24.95: s7a(c, t)
    elif t < 25.2: s7a(c, t); iris(c, 540, 1000, ramp(t, 24.92, 25.18), F(s7b))
    elif t < 29.16: s7b(c, t)
    elif t < 33.66: s7c(c, t)
    elif t < 33.94: s7c(c, t); iris(c, 560, 960, ramp(t, 33.66, 33.94), lambda: s8(c, tn), 1.5)
    elif t < 38.72: s8(c, tn); iris(c, 540, 1000, ramp(t, 38.42, 38.72), F(s9), 1.6)
    elif t < 42.72: s9(c, t)
    elif t < 43.0: s9(c, t); iris(c, 540, 1000, ramp(t, 42.72, 43.0), F(s10), 1.5)
    else: s10(c, t)
def sound():
    import sound as S; from scipy.ndimage import uniform_filter1d, maximum_filter1d; raw = S.cue; C = lambda t, *a: raw(new(t), *a); n = S.nz; TT = S.T
    kick = lambda d=.28: np.sin(2 * np.pi * (48 * TT(d) + 4.6 * (1 - np.exp(-TT(d) / .05)))) * np.exp(-TT(d) / .11); hat = lambda: S.bp(n(.06), 7000, 15000) * np.exp(-TT(.06) / .013); clap = lambda: S.bp(n(.2), 900, 5000) * np.exp(-TT(.2) / .045); bass = lambda f, d=.34: (np.sin(2 * np.pi * f * TT(d)) + .35 * np.sin(4 * np.pi * f * TT(d))) * np.exp(-TT(d) / .16)
    def riser(d): e = np.linspace(0, 1, int(d * S.SR)); return S.bp(n(d), 500, 9000) * e ** 2.5
    Q = .375; i = 0; t = 2.0; R = (55, 55, 65.4, 49); M = (440, 523, 659, 784, 659, 523)
    while t < DUR - .5:
        if X_IN - .7 < t < X_IN + EX: t += Q; i += 1; continue
        quiet = 3.95 < t < 5.4 or 33.6 < t < 39.5; f = R[(i // 8) % 4]
        if not quiet:
            raw(t, kick(), -11 if i % 2 == 0 else -17); raw(t + Q / 2, hat(), -25, .25); raw(t, bass(f), -15) if i % 2 == 0 else raw(t + Q / 2, bass(f * 1.5), -19)
            if i % 2: raw(t, clap(), -19)
            if t > 7: raw(t + Q / 2 * (i % 2), S.marimba(M[(i * 5) % 6] * (f / 55)), -25, .5 * math.sin(i))
        elif t > 33.6: raw(t, S.wood(200 + 60 * (i % 2)), -19, .3 - .6 * (i % 2))
        t += Q; i += 1
    for t in (.1, .48): C(t, bass(150, .28) * np.sign(np.sin(2 * np.pi * 27 * TT(.28))), -18); C(t, S.glass(1560), -20)
    SL = (.70, 1.44, 4.36, 4.72, 5.04, 6.1, 11.98, 13.0, 15.28, 16.58, 17.84, 19.86, 21.5, 24.22, 26.42, 29.84, 31.0, 33.08, 33.78, 37.24, 38.84, 39.24, 43.52, 44.1, 47.62)
    for t in SL: C(t + .11, S.thud(), -7 if t in (5.04, 39.24, 24.22) else -11); C(t, S.air(.22, peak=.5), -21)
    for t in (1.84, 3.72, 14.72, 33.62, 42.38, 46.77): C(t, S.click(1500), -9); C(t + .06, S.click(900), -14)
    for t, d in ((1.9, .4), (3.98, .5), (5.42, .5), (6.9, .45), (10.42, .5), (12.72, .5), (14.84, .5), (16.16, .5), (17.26, .5), (20.76, .4), (22.6, .6), (24.9, .45), (28.9, .5), (33.64, .4), (38.3, .6), (39.84, .6), (42.45, .6), (45.0, .5), (47.1, .6)): C(t, S.air(d), -14, .4 * math.sin(t * 9))
    for a, b, k in ((2.62, 3.40, 30), (13.98, 14.62, 10), (46.0, 46.36, 4)):
        for j in range(k): C(a + j * (b - a) / k, S.click(1050 + 140 * (j % 3)), -19, .2)
    C(8.55, S.air(.5), -16); C(9.72, S.air(.4), -16); C(11.0, S.air(.4), -17, .3); C(11.5, S.air(.45), -17, -.3); C(20.84, S.pop(560), -13); C(8.57, S.thud(), -12); C(9.73, S.thud(), -11); C(10.11, S.thud(), -10)
    for j in range(22): C(5.5 + 1.4 * (j / 22) ** .8, S.click(500 + 45 * j), -18, .5 * math.sin(j))
    C(7.05, S.glass(880), -19); C(7.64, S.air(.4), -15); C(25.0, S.glass(988), -18); C(20.4, S.glass(1320), -15); C(18.95, riser(.42), -14); C(29.1, riser(.74), -15); C(38.0, riser(.45), -17)
    for j in range(5): C(19.95 + j * .05, S.pop(420 + 70 * j), -19)
    for j in range(12): C(21.36 + j * .092, S.pop(500 + 50 * (j % 5)), -19, .5 * math.sin(j * 2))
    for g in GULP: C(g[0] + .58, S.pop(300 + 30 * GULP.index(g)), -13); C(g[0] + .1, S.air(.5, peak=.9), -24)
    for j in range(7): C(29.0 + j * .045, S.wood(180 + 25 * j), -17)
    for t in (32.1, 32.45, 32.8): C(t, S.rubber(.24, 300, 500), -20); C(t + .16, S.pop(360), -14)
    for j, (m, me, t) in enumerate(MS):
        raw(t + .08, S.pop(520 if me else 760), -9 if me == 2 else -12, .3 if me else -.3); raw(t + .1, S.thud(), -4 if me == 2 else -14)
        if not me: [raw(t - .32 + k * .1, S.wood(420 + 50 * k), -24, -.4) for k in range(3)]
    raw(34.86, S.rubber(.3, 120, 260), -17); raw(35.1, S.air(.3, 900, 8000), -12, .5); raw(35.96, riser(.45), -16)
    for j in range(6): raw(39.62 + j * .14, S.glass(1200 + 110 * j), -21)
    raw(X_IN - .55, riser(.55), -14); [(raw(q, S.thud(), -7), raw(q - .12, S.air(.4, peak=.35), -12)) for q in CUTS]; raw(X_IN + EX - .1, S.air(.5), -13)
    for a, _ in CT[1:]: C(a, S.click(700), -14)
    for _, t in SK: C(t, S.pop(600), -17)
    C(47.46, S.glass(1560), -14); C(47.56, S.glass(2080), -16); S.mix(O + 'reel_bed.wav', DUR)
    bed, sr = _sf.read(O + 'reel_bed.wav'); v = _sf.read(ROOT + '/build/vo/voice_v1.wav')[0]; k = int(GAP0 * sr); k2 = int(36.9 * sr); v = np.concatenate([v[:k], np.zeros(int(GAP * sr)), v[k:k2], np.zeros(int(EX * sr)), v[k2:]]); V = np.zeros(len(bed)); V[:min(len(v), len(V))] = v[:len(V)]
    e = uniform_filter1d(maximum_filter1d(np.abs(V), int(.12 * sr)), int(.1 * sr)); d = 1 - .62 * np.clip(e / .12, 0, 1); x = V[:, None] + bed * (d * .62)[:, None]; w_ = _sf.read(O + 'film2.wav')[0]
    for q, (a, b) in zip(CUTS, EXS): m = w_[int(a * sr):int((b + .05) * sr)]; n_ = len(m); f_ = np.minimum(1, np.minimum(np.arange(n_) / (.03 * sr), (n_ - np.arange(n_)) / ((.25 if b == EXS[-1][1] else .05) * sr))); k = int(q * sr); x[k:k + n_] += 1.3 * m * f_[:, None]
    for _ in range(4):
        p = O + 'reel_mix.wav'; _sf.write(p, x, sr, subtype='PCM_24'); L = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]); x = np.tanh(x * 10 ** ((-14 - L) / 20) / .84) * .84
    on = e > .05; r_ = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean())); print('LUFS', L, 'voice over bed dB', r_(V[on]) - r_((bed * (d * .62)[:, None]).mean(1)[on]), 'gap silent', np.abs(V[int((GAP0 + .05) * sr):int((GAP0 + GAP) * sr)]).max())
FL = ((20.45, .0), (29.86, .5), (38.72, .3), (47.6, .25))
def frame(t, n=9):
    if X_IN < t < X_IN + EX - .03 and min(abs(t - q - .22) for q in CUTS) > .24: n = 1
    acc = np.zeros((VH, VW, 3), 'f4')
    for k in range(n): s = skia.Surface(VW, VH); draw(s.getCanvas(), min(DUR - .001, t + k / n * .5 / FPS)); acc += s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    a = acc / n; fl = sum(max(0, 1 - abs(t - new(q)) / .08) * g for q, g in FL) + max(.55 * max(0, 1 - abs(t - q) / .1) for q in CUTS); a = a + (255 - a) * min(.7, fl); return np.clip(a + np.random.default_rng(int(t * FPS)).normal(0, 1.6, (VH, VW, 1)), 0, 255).astype('u1')
if __name__ == '__main__':
    gc.collect(); gc.freeze(); N = 4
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
        T = [float(v) for v in sys.argv[3:]]; par(lambda j: np.save(f'{O}st/r{j}.npy', cv2.resize(frame(T[j], 2), (288, 512), interpolation=cv2.INTER_AREA)), list(range(len(T)))); r = [cv2.putText(np.load(f'{O}st/r{j}.npy').copy(), f'{T[j]:g}', (6, 22), 0, .6, (255, 0, 255), 2) for j in range(len(T))]; r += [r[0] * 0] * (-len(r) % 9); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(r[i:i + 9]) for i in range(0, len(r), 9)])[..., ::-1], [1, 90])
    elif sys.argv[1] == 'sound': sound()
    else: a, b = (int(float(v) * FPS) for v in (sys.argv[2:4] or (0, DUR))); os.makedirs(O + 'reel', exist_ok=True); par(lambda i: cv2.imwrite(f'{O}reel/{i:04d}.jpg', frame(i / FPS)[..., ::-1], [1, 95]), list(range(a, b)))
