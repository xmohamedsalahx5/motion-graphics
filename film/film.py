"""film.py thumbs | stills 1.2,3.4 [scale] | film  -> the 41.2 s film. Voice is the clock: every word appears at its own time from words.json; objects are the pictures made by objects.py."""
import os, sys, json; me = os.path.abspath(__file__); HERE = os.path.dirname(me); os.chdir(os.path.join(HERE, '..')); sys.path[:0] = ['engine', HERE]
from ui import *; import ui; import soundfile as sf
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
Q = json.load(open('film/words.json'))['words']; U = 219.6; PX = U / 230; WHITE = skia.ColorWHITE; GREY = hx('CFCFCC')
ANG = [*range(-62, -30, 4), *[-30 + 1.5 * i for i in range(41)], *range(34, 63, 4)]
X = lambda x: 540 + U * x
Y = lambda z: 960 - U * (z - 2.5)
def lerp(a, b, u): return a + (b - a) * u
def pin(t, t0, d=.34): return kf(t, (t0, 0), (t0 + d, 1, 'back'))   # pop in with a little overshoot
def ring_(t, t0, f=4.5, tau=.13): d = t - t0; return 0 if d < 0 else sin(2 * pi * f * d) * math.exp(-d / tau)
# ---- pictures
def pic(i, x, y, s=1., rot=0, sx=1., sy=1., a=1., blend=None):
    if i is None or s <= .002: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * sx, s * sy); p = P(INK, a)
    if blend: p.setBlendMode(blend)
    c.drawImage(i, -i.width() / 2, -i.height() / 2, SMP, p); c.restore()
def ob3(name, yaw, x, y, s=1., rot=0, sx=1., sy=1.):   # a 3D object from any side: the two nearest pictures are mixed, so slow turns stay smooth
    if s <= .002: return
    yaw = max(ANG[0], min(ANG[-1], yaw)); k = max(0, min(len(ANG) - 2, next(i for i in range(len(ANG)) if ANG[i] >= yaw) - 1)); f = (yaw - ANG[k]) / (ANG[k + 1] - ANG[k]); s *= PX; j = 'o_' + name
    if f < .02 or f > .98: pic(img(j, k + round(f)), x, y, s, rot, sx, sy); return
    i = img(j, k)
    if i is None or img(j, k + 1) is None: return
    r = max(i.width() * s * sx, i.height() * s * sy) * .75; c.saveLayer(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)); pic(i, x, y, s, rot, sx, sy, 1 - f); pic(img(j, k + 1), x, y, s, rot, sx, sy, f, skia.BlendMode.kPlus); c.restore()
def spin(name, t, x, y, s=1., rate=40, ph=0, rot=0): pic(img('o_' + name, int(t * rate + ph) % 96 // 2 * 2), x, y, s * PX, rot)
def still(name, x, y, s=1., rot=0, sx=1., sy=1., a=1.): pic(img('o_' + name, 0), x, y, s * PX, rot, sx, sy, a)
SHC = {BLUE: '0A1690', INK: '000006', PAPER: '39460C', LIME: '4B6400', GREY: '4A4A48'}
def gsh(on, x, y, r, up=0, a=.5):   # shadow on the ground: tight under the object, wider and paler as it goes up
    k = max(0, 1 - up / 900); shadow(c, x + .34 * r + up * .22, y + r * .05, r * (2.1 + up / 420), .2, hx(SHC[on]), a * k * k, 10 + up / 16)
def hero(x, y, r, look=(0, 0), sq=1., rot=0, blink=0., wide=1., body='hero', wink=0.):   # y = centre when round; he squashes onto his own floor
    if r < 2: return
    y += r * (1 - sq); sx = 1 / max(sq, .2) ** .5; base = 1.3 if body == 'hero' else .8; pic(img('o_' + body, 0), x, y, r / (base * 230), 0, sx, sq)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx * r, sq * r)
    for s in (-1, 1):
        az, el = rad(look[0] + 17 * s), rad(look[1] + 7); z = cos(az) * cos(el)
        if z < .12: continue
        ex, ey = sin(az) * cos(el), -sin(el); b = max(blink, wink if s == 1 else 0); w, h = .112 * max(.25, cos(az)), .2 * wide * max(.3, cos(el)) * (1 - b)
        if b > .86: c.drawArc(skia.Rect.MakeXYWH(ex - .13, ey - .06, .26, .15), 200, 140, False, P(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=.05, StrokeCap=skia.Paint.kRound_Cap)); continue
        c.drawOval(skia.Rect.MakeXYWH(ex - w, ey - h, 2 * w, 2 * h), P(hx('1E1A17'))); c.drawCircle(ex + .035, ey - h * .5, .036 * min(1, 1.6 * (1 - b)), P(WHITE)); c.drawCircle(ex - .03, ey + h * .45, .018 * (1 - b), P(WHITE, .5))
    c.restore()
def blinks(t, *T): return max([0] + [kf(t, (a - .06, 0), (a, 1, 'linr'), (a + .03, 1), (a + .11, 0, 'linr')) for a in T])
LAND = lambda d: kf(d, (0, 1.10), (.045, .74, 'linr'), (.16, 1.09, 'out'), (.28, .965, 'out'), (.42, 1, 'out'))
def hop(t, K):   # K = [(time, x, y, h)]: he leaves the last place and arrives at this one at `time`, flying h px high (0 = waits). -> x, y, squash, lean
    if t <= K[0][0]: return K[0][1], K[0][2], 1, 0
    for i, (a, b) in enumerate(zip(K, K[1:])):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); h = b[3]
            if not h:
                q = LAND(t - a[0]) if a[3] else 1; n = i + 2 < len(K) and K[i + 2][3]
                return lerp(a[1], b[1], E['expo'](u)), lerp(a[2], b[2], u), q - (.16 * E['out']((t - b[0] + .09) / .09) if n else 0), 0
            return lerp(a[1], b[1], u), lerp(a[2], b[2], u) - 4 * h * u * (1 - u), 1 + .12 * abs(1 - 2 * u) ** 1.5, (b[1] - a[1]) * .03 * (1 - u)
    a = K[-1]; return a[1], a[2], LAND(t - a[0]) if a[3] else 1, 0
# ---- words
def fit(words, size, k=0, mx=920):
    while True:
        W = [word(a, SERIF, size) for a in words]; L = sum(q.w(k if q.tat is not None else 0) for q in W) + size * .24 * (len(W) - 1)
        if L <= mx: return size, W
        size -= 3
def T(t, small='', ts=(), big='', tb=(), size=250, y=600, col=LIME, sc=PAPER, kash=None, t1=99):   # light line above, one big word below; kash = (start, px)
    top = 999
    if big:
        km = kash[1] if kash else 0; z, W = fit(big.split(), size, km); top = min(y + q.path(km if q.tat is not None else 0).computeTightBounds().top() for q in W)
        line(c, [(a, SERIF, z, col, q) for a, q in zip(big.split(), tb)], y, t, t1, kash=kf(t, (kash[0], 0), (kash[0] + .42, km, 'kash')) if kash else 0, gap=.24)
    if small: line(c, [(a.strip('*'), TB if '*' in a else TL, 88, sc, q) for a, q in zip(small.split(), ts)], min(352, top - 62), t, t1, gap=.24)
def TP(*a, **k): T(*a, **{'col': BLUE, 'sc': INK, **k})
# ---- grounds
def bg(t, t0, col, dc, x=600, y=1130, r=600, a=.62): c.clear(col); g = kf(t, (t0 - .2, .72), (t0 + .5, 1)); disc(c, dc, x + 16 * sin(t * .9), y - 10 * (t - t0), r * g, a)
def paper(t, t0, x=600): bg(t, t0, PAPER, LIME, x, 1180, 590, .95)
def blue(t, t0, x=620): bg(t, t0, BLUE, SKY, x)
def ink(t, t0, x=560): bg(t, t0, INK, BLUE, x, 1190, 600, .85)
def cam(t, t0, z0=1.07, rot=0, drift=.012, hit=()):   # starts close, settles, never fully stops; hit = moments that shake it
    q = E['out']((t - t0) / .55); s = sum(ring_(t, h, 9, .07) for h in hit); camera(c, lerp(z0, 1, q) + drift * max(0, t - t0 - .3), rot * (1 - q), 540, 960, 540, 960 + 13 * s)
def wave(t, t0, y, col=LIME, w=1050, n=2):
    for i in range(n): u = (t - t0 - i * .09) / .75; 0 < u < 1 and ellipse(c, 540, y, w * (.35 + .75 * E['out'](u)), .19, col, 10 * (1 - u) + 1, (1 - u) ** .7)
def rays(t, t0, x, y, r, n=9, a0=-200, a1=20, col=LIME):
    u = (t - t0) / .45
    if 0 < u < 1: [c.drawLine(x + (r + 190 * E['out'](u)) * cos(a), y + (r + 190 * E['out'](u)) * sin(a), x + (r + 60 + 190 * E['out'](u) ** 2.2) * cos(a), y + (r + 60 + 190 * E['out'](u) ** 2.2) * sin(a), stroke(col, 13 * (1 - u) + 1)) for a in (rad(lerp(a0, a1, i / (n - 1))) for i in range(n))]
def select(l, t, r, b, tag='', a=1.):
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), stroke(BLUE, 4, a)); [(c.drawRect(skia.Rect.MakeXYWH(x - 13, y - 13, 26, 26), P(PAPER, a)), c.drawRect(skia.Rect.MakeXYWH(x - 13, y - 13, 26, 26), stroke(BLUE, 5, a))) for x in (l, r) for y in (t, b)]
    if tag: rr(r - 170, b + 34, 170, 62, 31, BLUE); tx(tag, r - 85, b + 79, 40, PAPER, TB, 'c')
_m = {}
def mark(name, x, y, size, col):   # the official logo, unchanged
    if name not in _m:
        import re; from fontTools.svgLib.path import parse_path; from fontTools.pens.recordingPen import RecordingPen
        pen = RecordingPen(); parse_path(re.search(r' d="([^"]+)"', open('film/assets/%s.svg' % name).read())[1], pen); p = skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd); _m[name] = p
        for op, a in pen.value: {'moveTo': p.moveTo, 'lineTo': p.lineTo, 'curveTo': p.cubicTo, 'qCurveTo': p.quadTo}.get(op, lambda *_: p.close())(*[v for q in a for v in q])
    c.save(); c.translate(x - size / 2, y - size / 2); c.scale(size / 24, size / 24); c.drawPath(_m[name], P(col)); c.restore()
def cmd(t, y, s, t0, t1, logo='', send=99, k=1.):   # command bar: s is typed letter by letter from t0 to t1
    n = int(len(s) * min(1, max(0, (t - t0) / (t1 - t0))) + 1e-6); typing = t0 <= t <= t1; c.save(); c.translate(540, y + 65); c.scale(k, k); c.translate(-540, -y - 65); p = ring_(t, send, 5, .08); rr(76, y - 12, 928, 156, 78, BLUE, 0, .18 * max(0, 1 - abs(t - send - .05) / .15))
    bar(y, s[:n], 'none', caret=typing or int(t * 3.2) % 2 == 0); logo and mark(logo, 918, y + 65, 70, INK); c.restore()
def pill(s, r, y, wd, k, sc=1., h=PAPER): c.save(); c.translate(r - wd / 2, y + 140); c.scale(sc, sc); c.translate(-r + wd / 2, -y - 140); sc > .01 and (rr(r - wd, y, wd, 140, 70, k), tx(s, r - wd / 2, y + 89, 56, h, TM, 'c')); c.restore()
def trim(p, a, b, col, w): m = skia.PathMeasure(p, False); L = m.getLength(); d = skia.Path(); m.getSegment(max(0, a) * L, min(1, b) * L, d, True); c.drawPath(d, stroke(col, w))
def along(p, u): m = skia.PathMeasure(p, False); q, v = m.getPosTan(max(0, min(1, u)) * m.getLength()); return q.x(), q.y(), v.x(), v.y()
def eyepath(x, y, w, h): p = skia.Path(); p.moveTo(x - w / 2, y); p.cubicTo(x - w * .28, y - h, x + w * .28, y - h, x + w / 2, y); p.cubicTo(x + w * .28, y + h, x - w * .28, y + h, x - w / 2, y); return p

# ---- shots. Each one can be drawn a little before it starts and after it ends, because the transitions show both
def f01(t):
    blue(t, 0); cam(t, 0, 1.12, -3, hit=(.40, 1.42)); wave(t, .40, 1470); wave(t, 1.42, 1470, n=3); x, y, q, r = hop(t, [(-.12, 540, -260, 0), (.40, 540, 1180, 1), (1.12, 540, 1180, 0), (1.42, 540, 1180, 210), (2.6, 540, 1180, 0)])
    if t < .40: y = lerp(-420, 1180, ((t + .12) / .52) ** 2); q = 1.1
    gsh(BLUE, x, 1462, 274, max(0, 1180 - y)); T(t, 'تخيّل إن *عندك*', Q[0], 'فكرة رهيبة', Q[0][3:]); rays(t, 1.42, 540, 1180, 330)
    hero(x, y, 274, (kf(t, (.7, 0), (.95, -14), (1.2, 0)), kf(t, (.6, 4), (1.05, 22), (1.45, 6))), q, r, blink=max(kf(t, (.52, 1), (.66, 0)), blinks(t, 1.85)), wide=kf(t, (1.1, 1), (1.3, 1.25), (1.9, 1.1)))
def f02(t):
    ink(t, 2.1); cam(t, 2.1, hit=(3.06,))
    for i in (3, 2, 1): h = 1.35 * i; still('step%d' % i, X(1.1 + .75 * i) + 8 * ring_(t, 3.06, 6, .1) * (i == 1), lerp(1509 + 220 * h, 1509 - U * h / 2, kf(t, (2.12 + .1 * i, 0), (2.5 + .1 * i, 1, 'back'))))
    x, y, q, r = hop(t, [(2.0, 215, 1388, 0), (2.80, 235, 1388, 0), (3.06, 448, 1330, 190), (3.34, 285, 1388, 90), (3.50, 235, 1388, 26), (4.5, 235, 1388, 0)]); gsh(INK, x, 1509, 121, max(0, 1388 - y), .8)
    if 3.06 < t < 3.34: r = -60 * (t - 3.06) / .28
    if 3.34 <= t: r = kf(t, (3.34, -16), (3.55, 0))
    u = (t - 3.06) / .3; 0 < u < 1 and [c.drawLine(566 - (20 + 60 * u) * cos(a), 1290 + (20 + 60 * u) * sin(a), 566 - (50 + 90 * u) * cos(a), 1290 + (50 + 90 * u) * sin(a), stroke(LIME, 10 * (1 - u) + 1)) for a in (-.9, -.3, .3, .9)]
    T(t, 'بس ما تعرف *كيف*', Q[1], 'تنفّذها !', (Q[1][4], Q[1][4] + .12), 270); hero(x, y, 121, (kf(t, (2.2, 0), (2.4, 34), (3.1, 30), (3.45, 0), (3.6, 26)), kf(t, (2.2, 0), (2.4, 34), (3.35, 5), (3.6, 34))), q, r, blinks(t, 2.62, 3.12, 3.44), 1.05)
def f03(t):
    paper(t, 3.85); cam(t, 3.85, 1.06, 2, hit=(4.27,)); swatches(330, 1240, .8 * pin(t, 3.92), 5, kf(t, (3.95, 0), (4.35, 17, 'back')))
    gsh(PAPER, X(.55), 1500, 190, 0, .4); ob3('ain', kf(t, (3.85, 60), (4.35, -22), (5.4, -34, 'linr')), X(.55), kf(t, (3.85, 200), (4.10, Y(1.75), 'fall')) , 1, 0, 1, 1 + .06 * ring_(t, 4.10))
    e = kf(t, (4.18, 0), (4.5, 1, 'out')); sprite(c, 'pen', 10 + int(t * 12) % 80, lerp(1250, 850, e), lerp(420, 850, e) + 14 * sin(t * 9), .8, rot=lerp(60, 24, e))
    x, y, q, r = hop(t, [(3.8, -160, 1355, 0), (4.05, 90, 1355, 70), (4.27, 265, 1355, 90), (6, 265, 1355, 0)]); gsh(PAPER, x, 1509, 150, 1355 - y); hero(x, y, 150, (kf(t, (4.2, 30), (4.5, 34), (4.75, 20)), kf(t, (4.2, 6), (4.45, 26))), q, r, blinks(t, 4.7), 1.1); TP(t, 'تحتاج', Q[2], 'مصمّم ؟', (Q[2][1], Q[2][1] + .14), 270)
B4 = skia.Path(); B4.moveTo(-160, 1560); B4.cubicTo(260, 1640, 260, 1130, 540, 1130); B4.cubicTo(820, 1130, 820, 1500, 1240, 1330)
def f04(t):
    paper(t, 4.97, 560); cam(t, 4.97, 1.05); trim(B4, 0, kf(t, (4.74, 0), (5.22, 1, 'expo')), BLUE, 12); u = kf(t, (4.80, .06), (5.56, .478, 'expo'), (5.98, .50, 'linr'), (6.45, .95, 'inn')); x, y, a, b = along(B4, u); r = 158 * kf(t, (4.95, .6), (5.4, 1)); a_ = pin(t, 5.50); a_ > .01 and anchor(540, 1130, 150 * a_, 0)
    dk = kf(t, (5.05, 0), (5.3, 1)); c.drawLine(180, 1690, 180 + 720 * dk, 1690, stroke(INK, 4, .3))
    for i, dx in enumerate((230, 440, 640, 850)):
        s = pin(t, 5.1 + .07 * i, .25); hot = abs(180 + 720 * u * 1.02 - dx) < 60; s > .01 and (c.save(), c.translate(dx, 1690), c.rotate(45), c.scale(s * (1.25 if hot else 1), s * (1.25 if hot else 1)), c.drawRect(skia.Rect.MakeXYWH(-24, -24, 48, 48), P(BLUE if hot else INK)), c.restore())
    c.drawLine(180 + 720 * u, 1635, 180 + 720 * u, 1740, stroke(BLUE, 6, dk)); hero(x + b * r, y - a * r, r, (kf(t, (5.0, 24), (5.55, 14), (5.7, 0), (6.1, 26)), kf(t, (5.0, 0), (5.6, 16), (6.0, -6))), 1 - .12 * ring_(t, 5.56, 3.5, .14), math.degrees(math.atan2(b, a)), blinks(t, 5.8), 1.08); TP(t, 'ولا *موشن*', Q[3], 'ديزاينر ؟', (Q[3][2], Q[3][2] + .2), 270)
TEAM = [(540, 1040, 165, 'clay', 'cone', 6.62), (226, 1130, 147, 'sky', 'top', 6.80), (854, 1115, 145, 'white', 'ber', 6.95), (385, 1378, 118, 'white', 'top', 7.08), (727, 1384, 113, 'sky', 'bert', 7.18), (159, 1388, 121, 'blue', 'conew', 7.28), (913, 1384, 125, 'dark', 'bert', 7.38)]
def f05(t):
    paper(t, 6.28, 540); cam(t, 6.28, 1.05, hit=(7.50,)); z = 1 - .035 * E['out']((t - 6.6) / .9); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    for i, (x, y, r, b, h, a) in enumerate(TEAM):
        if t < a - .3: continue
        fl = y + r * 1.0; X_, Y_, q, w = hop(t, [(a - .3, x, y - 900, 0), (a, x, y, 1), (7.50 + .02 * i, x, y, 0), (7.74 + .02 * i, x, y, 70), (9, x, y, 0)])
        if t < a: Y_ = lerp(y - 1100, y, ((t - a + .3) / .3) ** 2)
        if i < 3: g_ = pin(t, a - .25, .22); h_ = (1500 - y - r + 14) * g_; still('cyl', x, 1500 - h_ / 2, r / 150 * .95, 0, 1, h_ / 248 / (r / 150 * .95)); gsh(PAPER, x, 1500, r * .8, 0, .3)
        else: gsh(PAPER, x, y + r, r, max(0, y - Y_), .45)
        hero(X_, Y_, r, (8 * sin(i * 2.1) + (540 - x) * .03, 4 + 6 * sin(i * 1.3)), q, w, blinks(t, 7.2 + .13 * i, 8.05), 1, 'body_' + b); up = kf(t, (8.06 + .02 * i, 0), (8.40, 1, 'inn')); top = Y_ + r * (1 - q) - r * q * .8; hs = r / U * .86
        still('hat_' + h, X_, top - .55 * U * hs - 14 * max(0, ring_(t, a + .03, 4, .12)) - 1500 * up, hs, 200 * up * (-1) ** i)
    x, y, q, w = hop(t, [(6.1, 540, 1250, 0), (6.45, 540, 1448, 60), (6.75, 540, 1448, 0)]); s = 122 * kf(t, (6.3, 1.3), (6.6, 1.25), (7.4, 1)); gsh(PAPER, x, 1570, s, max(0, 1448 - y)); hero(x, y + 122 - s, s, (kf(t, (6.5, 0), (6.66, 0), (6.82, -34), (6.98, 34), (7.12, -20), (7.3, -36), (7.42, 36), (7.62, 0)), kf(t, (6.55, 6), (6.65, 34), (7.05, 10), (7.6, 4))), q - .06 * E['out']((t - 6.9) / .5), w, blinks(t, 7.66), kf(t, (6.6, 1), (7.4, 1.3))); TP(t, 'ولا *فريق*', Q[4], 'إبداعي كامل ؟', (Q[4][2], Q[4][3], Q[4][3] + .16), 230)
def f06(t):
    ink(t, 8.3, 540); cam(t, 8.3); hx_, hy = 540, 1086; v = kf(t, (8.3, 0), (9.2, 40, 'linr'), (10.05, 330, 'inn')); g = kf(t, (8.32, 2.2), (8.8, 1), (9.72, 1), (10.10, 0, 'inn')); T(t, 'وش لو *قلت لك* إن'.replace('*قلت لك*', '*قلت* *لك*'), Q[5], 'كل هذا …', (Q[5][5], Q[5][6], Q[5][6] + .18), 270)
    for r, a, w in ((260, 20, 8), (390, 190, 6), (470, 300, 5)): k = r * min(1, g) ** .8; k > 4 and c.drawArc(skia.Rect.MakeXYWH(hx_ - k, hy - k, 2 * k, 2 * k), a + v * 1.4 + t * 30, 95, False, stroke(LIME, w, min(1, max(0, (t - 8.35) / .3))))
    ps = kf(t, (10.02, 1), (10.12, .82), (10.24, 1.35, 'back')); it = []
    for i in range(6): a = rad(i * 60 + v - 90); it.append((sin(a), i, hx_ + 365 * g * cos(a), hy + 400 * g * sin(a), min(1, .35 + .65 * g) * (g > .02)))
    for z, i, x, y, s in it: (lambda: spin('cube_lime', t, x, y, .5 * s), lambda: spin('ring_sky', t, x, y, .55 * s), lambda: ob3('ain', 30 * sin(t * 3), x, y, .34 * s), lambda: still('hat_conet', x, y, .6 * s, 40 * sin(t * 2.2)), lambda: ob3('card', 26 * sin(t * 2.5), x, y, .3 * s, 14), lambda: sprite(c, 'pen', int(t * 30) % 96, x, y, .42 * s, rot=t * 60))[i]()
    hero(hx_, hy, 136 * ps, (30 * sin(v / 57), 14 * cos(v / 57)) if t < 10 else (0, 4), 1 + .05 * sin(t * 7) * (t < 10), 0, blinks(t, 8.9, 9.6), kf(t, (9.4, 1), (9.9, 1.35)))
def f07(t):
    blue(t, 10.28, 560); cam(t, 10.28, hit=()); s = kf(t, (10.24, .2), (10.62, 1, 'back')); gsh(BLUE, 560, 1500, 340 * s, 120, .5); ob3('bubble', kf(t, (10.25, 52), (10.75, 14), (12, 4, 'linr')), 540, 1062, s)
    for x, k, i in ((309, 'blue', 0), (760, 'clay', 2)): y = 1066 - 62 * max(0, sin(2 * pi * (t * 1.7 - i * .15))) ** 1.2; z = pin(t, 10.42 + .06 * i, .25); pic(img('o_body_' + k, 0), x, y, 66 / 184 * z)
    y = 1010 - 62 * max(0, sin(2 * pi * (t * 1.7 - .15))) ** 1.2; hero(540, lerp(1086, y, E['out']((t - 10.25) / .3)), kf(t, (10.24, 184), (10.55, 104)), (kf(t, (10.6, 0), (10.8, -10), (11.2, 12), (11.5, 0)), kf(t, (10.5, 4), (10.8, 24), (11.3, 0))), 1, 0, blinks(t, 11.15), 1.1); T(t, 'يبدأ', Q[6], 'بمحادثة ؟', (Q[6][1], Q[6][1] + .3), 270)
def f08(t):
    paper(t, 11.75); cam(t, 11.75, hit=(12.33,)); o = 1300 * kf(t, (12.80, 0), (13.05, 1, 'inn')); d = 26 * max(0, ring_(t, 12.33, 3, .12)); gsh(PAPER, 560, 1500 + o, 270, 0, .45); ob3('tile', kf(t, (11.7, 62), (12.2, -16), (13, -10, 'linr')), 540, kf(t, (11.68, 1900), (12.08, Y(1.3) - 20, 'back')) + d + o, 1, 0, 1 + .02 * ring_(t, 12.33), 1 - .05 * max(0, ring_(t, 12.33)))
    TP(t, '*مع*', Q[7], 'شات جي بي تي', Q[7][1:], 220, t1=12.86); y = lerp(-200, 826, min(1, max(0, (t - 11.98) / .35)) ** 2); q = LAND(t - 12.33) if t > 12.33 else 1.1
    cmd(t, 1590 + 500 * (1 - kf(t, (11.9, 0), (12.25, 1, 'back'))) + o, 'عندي فكرة فيديو', 12.14, 12.62, 'openai', 12.74); hero(584, y + d, 123, (kf(t, (12.4, 0), (12.6, -14)), kf(t, (12.35, 0), (12.55, -30), (12.85, 0))), q, 0, blinks(t, 12.5), 1.05)
R9 = lambda t: kf(t, (12.97, 123), (13.46, 123), (13.62, 178, 'out'), (13.76, 178), (13.98, 290, 'back'))
def f09(t):
    paper(t, 11.75); r = R9(t); f = 1442; y0 = lerp(826, f - 123, min(1, max(0, (t - 12.95) / .20)) ** 2); y = y0 if t < 13.15 else f - r; q = LAND(t - 13.15) if t > 13.15 else 1.08; gsh(PAPER, 560, f + 6, r, max(0, f - r - y)); k = pin(t, 13.22, .2)
    TP(t, 'تقدر *تطوّر*', Q[8], 'فكرتك', Q[8][2:], 290); hero(lerp(584, 540, E['out']((t - 12.95) / .2)), y, r, (kf(t, (13.15, 0), (13.35, -26), (13.75, -20), (14.1, 0)), kf(t, (13.15, 0), (13.35, -14), (14.0, 6))), q + .05 * ring_(t, 13.62) + .06 * ring_(t, 13.98), 0, blinks(t, 14.1), kf(t, (13.4, 1), (13.9, 1.25)))
    if k > .01: g = r + 26 + 60 * (1 - k); select(540 - g, y - g, 540 + g, y + g, '%d%%' % round(r / 1.23) if t > 13.4 else '', min(1, k)); e = kf(t, (13.05, 0), (13.32, 1)); cursor(c, lerp(-80, 540 - g - 14, e), lerp(1800, y + g - 6, e), 1.7, press=t > 13.4)
def f10(t):
    paper(t, 11.75, 600 - 120 * E['out']((t - 14.32) / .5)); u = kf(t, (14.30, 0), (14.62, 1, 'kash')); g = 316; a = (540 - g, 1152 - g, 540 + g, 1152 + g); b = (255, 718, 891, 1487); L, Tp, R_, B_ = (lerp(p, q, u) for p, q in zip(a, b)); shadow(c, lerp(560, 660, u), B_ + 8, R_ - L + 60, .11, hx('39460C'), .42 * u, 16)
    rr(L, Tp, R_ - L, B_ - Tp, 34 * u, WHITE, 0, u); u < .98 and select(L, Tp, R_, B_, '', 1 - u); wd = (300, 540, 470, 560, 380, 260, 430, 350, 410)
    for i, q in enumerate(wd): e = E['out']((t - 14.58 - i * .082) / .16); e > 0 and rr(848 - q * e, 790 + i * 74, q * e, 30, 15, BLUE if i in (0, 5) else SKY)
    x, y, q, r = hop(t, [(14.28, 540, 1152, 0), (14.62, 268, 1373, 160), (16, 268, 1373, 0)]); s = lerp(290, 136, E['out']((t - 14.28) / .34)); gsh(PAPER, x, 1509, s, max(0, 1373 - y)); li = min(8, max(0, (t - 14.58) / .082)); hero(x, y, s, (kf(t, (14.6, 0), (14.75, 34)), lerp(36, 0, li / 8)), q, r, blinks(t, 15.36), 1.08); TP(t, 'وتكتب', Q[9], 'السكربت', Q[9][1:], 270)
def f11(t):
    blue(t, 15.5); cam(t, 15.5, 1.1, 2, hit=(15.86, 16.12)); wave(t, 15.86, 1540, n=3); y = 1175 if t > 15.86 else lerp(-500, 1175, ((t - 15.45) / .41) ** 2 if t > 15.45 else 0); gsh(BLUE, 560, 1530, 300, 1175 - y, .6); s = ring_(t, 15.86, 4, .1)
    ob3('burst', kf(t, (15.45, 60), (16.1, 14), (17, -4, 'linr')), 540, y, 1, kf(t, (15.45, -150), (16.0, 0), (16.5, 10, 'linr')), 1 + .05 * s, 1 - .07 * s); T(t, '*ومع*', Q[10], 'كلود', Q[10][1:], 270, 530)
    hy = 742 if t > 16.12 else lerp(-300, 742, ((t - 15.84) / .28) ** 2 if t > 15.84 else 0); hero(540, hy, 121, (0, kf(t, (16.1, -10), (16.3, 4))), LAND(t - 16.12) if t > 16.12 else 1.1, 0, blinks(t, 16.3), 1.15)
def f12(t):
    paper(t, 16.43, 560); cam(t, 16.43, 1.06, -2, hit=(16.70, 16.84, 17.0, 17.45))
    def fall(a, y): return y if t > a else lerp(-500, y, ((t - a + .3) / .3) ** 2) if t > a - .3 else -900
    for a, x, y, nm, s in ((16.70, 276, 1256, 'ring_blue', 1), (16.84, 551, 1388, 'cyl', 1), (17.0, 836, 1388, 'cube_clay', 1.1)):
        y_ = fall(a, y); q = 1 - .1 * max(0, ring_(t, a)); gsh(PAPER, x, 1500, 130, max(0, y - y_), .42 if t > a - .3 else 0); nm == 'cyl' and still(nm, x, y_ + (1 - q) * 120, s, 0, 1, q)
        nm == 'ring_blue' and spin(nm, 0, x, y_, 1.05, 0, 8 + 6 * E['out']((t - a) / .5)); nm == 'cube_clay' and spin(nm, 0, x, y_, s, 0, 24)
    still('cone', 836, fall(17.12, 1158), 1, 0, 1, 1 - .1 * max(0, ring_(t, 17.12)))
    for i, (w_, h) in enumerate(((270, 40), (190, 26), (230, 26))): e = E['out']((t - 17.5 - .06 * i) / .25); e > 0 and rr(690, (760, 826, 876)[i], w_ * e, h, h / 2, BLUE if i == 0 else INK, 0, 1 if i == 0 else .25)
    y = fall(17.45, 1128); hero(551, y, 140, (kf(t, (17.5, 0), (17.62, -28), (17.76, 28), (17.9, 0)), 4), LAND(t - 17.45) if t > 17.45 else 1.1, 0, 0, 1.15); TP(t, 'تحوّل *أفكارك*', Q[11], 'لتصاميم', Q[11][2:], 270)
B13 = skia.Path(); B13.moveTo(-140, 1440); B13.cubicTo(300, 1500, 790, 1420, 790, 1140); B13.cubicTo(790, 800, 300, 800, 300, 1140); B13.cubicTo(300, 1420, 760, 1500, 1200, 1250)
def f13(t):
    ink(t, 18.0); cam(t, 17.98, 1.08, 3); u = kf(t, (17.93, .12), (18.62, .92, 'linr')); trim(B13, 0, u + .10, LIME, 13); x, y, a, b = along(B13, u + .10); sprite(c, 'pen', 10, x + 30, y - 100, .7, rot=24); x, y, a, b = along(B13, u)
    for dx, dy, f, at in ((790, 1140, 1, .42), (545, 885, 0, .53), (300, 1140, 1, .64)): s = pin(t, 17.93 + (at - .16) * .86, .2); s > .01 and anchor(dx, dy, 0 if f else 140 * s, 120 * s if f else 0)
    spin('cube_clay', t, 900, 1660, .55, 60); spin('ring_sky', t, 200, 1650, .5, 60)
    for k in (3, 2, 1): X_, Y_, A, B = along(B13, u - .035 * k); u > .035 * k + .1 and pic(img('o_hero', 0), X_ + B * 100, Y_ - A * 100, (110 - 18 * k) / 299, a=.26 - .06 * k)
    hero(x + b * 110, y - a * 110, 110, (22, 0), 1.05, math.degrees(math.atan2(b, a)), 0, 1.2); T(t, big='وحركـة', tb=Q[11][3:], size=300, y=520, kash=(18.22, 190))
def f14(t):
    blue(t, 18.68, 560); cam(t, 18.68, 1.14, -3, .03, hit=(18.98,)); gsh(BLUE, 560, 1500, 430, 120, .55); ob3('word', kf(t, (18.62, 58), (19.05, -8), (20, 14, 'linr')), 540, 1150 + 10 * max(0, ring_(t, 18.98)), kf(t, (18.62, .5), (18.95, 1.0, 'back')))
    x, y, q, r = hop(t, [(18.7, 760, 200, 0), (18.98, 720, 830, 1), (19.24, 350, 820, 170), (19.52, 560, 830, 170), (20, 560, 830, 0)])
    if t < 18.98: y = lerp(-250, 830, ((t - 18.68) / .30) ** 2 if t > 18.68 else 0); x = 720
    hero(x, y, 112, (kf(t, (19, -24), (19.24, -20), (19.4, 24), (19.6, 0)), -6), q, r, 0, 1.2); wave(t, 18.98, 1530)
def f15(t):
    bg(t, 19.75, INK, BLUE, 540, 1190, 600, .85 * kf(t, (19.62, 0), (20.1, 1))); cam(t, 19.62, 1.0, 0, .05); g = kf(t, (19.66, 0), (20.1, 1)); up = kf(t, (20.80, 0), (21.05, 1, 'inn')); ob3('q', kf(t, (19.62, -50), (20.25, 16), (21, 26, 'linr')), 540, 1048 - 1300 * up, g)
    x, y, q, r = hop(t, [(19.95, -120, 1250, 0), (20.14, 160, 1250, 120), (20.36, 560, 1250, 190), (20.80, 560, 1250, 0)]); s = kf(t, (20.78, 90), (21.0, 162, 'expo')); m = kf(t, (20.78, 0), (21.0, 1, 'expo')); gsh(INK, x, 1400, 90, 100, .7 * (1 - m)); T(t, 'بس تدري *وش*', Q[12], 'السر ؟', (Q[12][3], Q[12][3] + .16), 290, t1=20.80)
    hero(lerp(x, 540, m), lerp(y, 1125, m), s, (kf(t, (20.0, 24), (20.4, 0), (20.55, -20), (20.7, 20), (20.9, 0)), kf(t, (20.3, 0), (20.45, 34), (20.85, 4))), q, r, blinks(t, 20.62), 1.1)
def f16(t):
    paper(t, 20.9, 540); h = 350 * kf(t, (20.8, .55), (21.12, 1, 'back'), (21.60, 1), (21.72, .0, 'inn')); w_ = 960; dx = kf(t, (21.15, 0), (21.28, -110), (21.42, -110), (21.52, 90), (21.6, 0)); TP(t, big='خيالك', tb=Q[13], size=310, y=560, t1=21.62)
    if h > 6: p = eyepath(540, 1125, w_, h); c.drawPath(p, P(WHITE)); c.save(); c.clipPath(p, True); c.drawCircle(540 + dx, 1125, 226, P(BLUE)); hero(540 + dx, 1125, 162, (dx * .16, 4), 1, 0, 0, 1.15); c.restore(); c.drawPath(p, stroke(INK, 12))
    else: c.drawLine(75, 1125, 1005, 1125, stroke(INK, 12))
    k = kf(t, (21.0, 0), (21.2, 1)) * (t < 21.66); [c.drawLine(540 + 430 * sin(a), 1125 - 330 * cos(a), 540 + (430 + 70 * k) * sin(a), 1125 - (330 + 70 * k) * cos(a), stroke(INK, 12)) for a in (-.95, -.6, .6, .95) if k > .05]
def f17(t):
    paper(t, 20.9, 540); u = kf(t, (21.70, 0), (22.0, 1, 'back')); swatches(540, 1330 + 100 * (1 - u), 1.55 * max(.02, u), 5, 30 * u); l = kf(t, (21.70, 1), (21.84, 0)); l > .01 and c.drawLine(540 - 465 * l, 1125, 540 + 465 * l, 1125, stroke(INK, 12)); s = kf(t, (21.70, .05), (21.92, 1, 'back')); q = s * (LAND(t - 22.17) if t > 22.17 else 1); gsh(PAPER, 550, 1512, 225, 0, .45 * s)
    hero(540, 1279, 231, (kf(t, (22.2, 0), (22.35, 14)), kf(t, (21.8, 4), (21.95, 32), (22.17, 26), (22.3, 4))), q, 0, max(blinks(t, 22.18), kf(t, (22.3, 0), (22.4, .38))), 1.05); y = 964 if t > 22.17 else lerp(-200, 964, ((t - 21.9) / .27) ** 2 if t > 21.9 else 0); still('hat_bert', 566, y + 462 * (1 - q) * (t > 22.17) , 1.15, lerp(-40, 12, min(1, max(0, (t - 21.9) / .27)))); TP(t, big='وذوقك', tb=Q[14], size=310, y=560)
E['sin'] = lambda x: .5 - .5 * cos(pi * min(max(x, 0), 1))
AN = lambda t: kf(t, (22.92, 0), (23.20, -20, 'sin'), (23.55, 22, 'sin'), (23.88, -15, 'sin'), (24.18, 11, 'sin'), (24.42, 0, 'sin'))
def P18(t): a = AN(t - .05); return 300 + a * 7.2, 1130 - 95 * sin(2 * pi * (t - 22.92) / .75) * (22.92 < t < 24.42)
def f18(t):
    blue(t, 22.55); cam(t, 22.55); e = kf(t, (22.5, 700), (22.85, 0, 'back')); gsh(BLUE, 740 + e, 1510, 230, 0, .6); still('pad', 727 + e, 1410); c.save(); c.translate(727 + e, 1348); c.rotate(AN(t)); still('stick', 0, -.85 * U); c.restore(); q = skia.Path()
    for i in range(26):
        s = t - i * .022
        if s < 22.9: break
        x, y = P18(s); (q.moveTo if i == 0 else q.lineTo)(x, y + 60)
    c.drawPath(q, stroke(LIME, 11)); x, y = P18(t); x0, _ = P18(t - .03); k = kf(t, (22.45, -500), (22.85, 0)); gsh(BLUE, x + k, 1500, 110, 1370 - y, .7); hero(x + k, y, 132, (kf(t, (22.7, 0), (22.9, 30)) if t < 23 else max(-30, min(30, (x - x0) * 1.4)), 4), 1, max(-22, min(22, (x - x0) * .9)), blinks(t, 22.9, 24.45), 1.12)
    T(t, 'وطريقتك *في* *توجيه*', Q[15], 'هالأدوات', Q[15][3:], 260)
THUMB = (1.75, 4.75, 5.8, 7.9, 9.3, 11.4, 12.62, 14.15, 16.35, 17.75, 18.5, 19.55)
_v, _sr = sf.read('build/vo_48k.wav'); ENV = np.sqrt(np.convolve(_v ** 2, np.ones(1920) / 1920, 'same'))[::480]; ENV = ENV / ENV.max()
def f19(t):
    ink(t, 24.57, 540); cam(t, 24.57); sc = 2050 - kf(t, (24.4, 0), (26.6, 2300, 'linr'), (26.85, 2560, 'linr'), (27.3, 3700, 'inn')); T(t, '*وبالمناسبة*', Q[16], t1=25.40); T(t, 'الفيديو اللي *قاعد*', Q[17], 'تشوفه الحين', Q[17][3:], 240)
    c.save(); turn(c, -14)
    for i in range(12):
        x = -1500 + i * 380 + sc
        if -500 < x < 1300 and _t(i): y = 780 + 8 * sin(t * 2 + i); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, 350, 622), 34, 34); c.save(); c.clipRRect(q, True); c.drawImageRect(_t(i), skia.Rect.MakeXYWH(x, y, 350, 622), SMP); c.restore(); c.drawRRect(q, stroke(PAPER, 3, .5))
    def bh(x): k = int((t + (x - 420) / 420) * 100); return 16 + 170 * (ENV[k] if 0 <= k < len(ENV) else 0) ** .8
    g = 21; o = (t * 420) % g
    for i in range(-6, 64): x = i * g - o; h = bh(x); rr(x, 1650 - h / 2, 10, h, 5, LIME)
    m = max(bh(330 + 12 * i) for i in range(-3, 4)); m = np.mean([max(bh(330 + d) for d in (-30, 0, 30))] + [m]); X_ = 330 + kf(t, (24.6, -500), (25.2, 0)); hero(X_, 1650 - m / 2 - 92 - 26 * abs(sin(t * 9)), 92, (kf(t, (25.4, 24), (25.7, 10), (26.3, 0), (26.6, 26)), kf(t, (25.5, 0), (25.8, 34), (26.5, 26), (26.8, 4))), 1 - .08 * cos(t * 18), 6 * sin(t * 9), blinks(t, 25.3, 26.45), 1.1); c.restore()
_th = {}
def _t(i):
    n = 'build/thumb/%02d.png' % i
    if i not in _th: _th[i] = skia.Image.open(n) if os.path.exists(n) else None
    return _th[i]
def f20(t):
    paper(t, 27.12); cam(t, 27.12); s = kf(t, (27.05, .2), (27.35, .52, 'back'), (27.66, .52), (27.92, .97, 'back')); bx, by = 610, 1500 - 398 * s - 20; gsh(PAPER, bx + 10, 1500, 330 * s, 0, .42); ob3('burst', kf(t, (27.1, 40), (27.6, -12), (29, -26, 'linr')), bx, by, s, (t - 27.1) * 14); g = 372 * s; k = pin(t, 27.36, .2); TP(t, 'سوّيته *باستخدام*', Q[18], 'كلود', Q[18][2:], 290)
    if k > .01: select(bx - g, by - g, bx + g, by + g, '', min(1, k)); e = kf(t, (27.2, 0), (27.55, 1)); cursor(c, lerp(1200, bx + g - 6, e), lerp(1850, by + g - 8, e), 1.7, press=27.62 < t < 27.95)
    x, y, q, r = hop(t, [(27.1, -150, 1388, 0), (27.4, 235, 1388, 140), (28.02, 235, 1388, 0), (28.24, 235, 1388, 150), (30, 235, 1388, 0)]); gsh(PAPER, x, 1509, 121, 1388 - y); hero(x, y, 121, (kf(t, (27.4, 30), (28.2, 30), (28.45, 0)), kf(t, (27.4, 10), (27.9, 26), (28.45, 4))), q, r, blinks(t, 28.5), 1.12)
def f21(t):
    c.clear(GREY); gsh(GREY, 540, 1505, 187, 0, .45); hero(540, 1322, 187, (kf(t, (29.0, 0), (29.12, -26), (29.4, -26), (29.52, 0)), kf(t, (29.0, 6), (29.15, -8), (29.4, -8), (29.55, 4))), .97 - .03 * E['out']((t - 29) / .5) + (-.12 * E['out']((t - 29.74) / .1)), 0, blinks(t, 28.95, 29.60, 29.76), 1.2, 'body_grey')
    line(c, [('وخبرتي', TL, 110, hx('4A4A48'), Q[19][0]), ('فيه', TL, 110, hx('4A4A48'), Q[19][1]), ('؟', TL, 110, hx('4A4A48'), Q[19][1] + .12)], 700, t)
def f22(t):
    c.clear(LIME); disc(c, PAPER, 540, 1180 - 8 * (t - 30), 600 * kf(t, (29.85, .3), (30.3, 1, 'back')), .8); cam(t, 29.86, 1.1, 0, hit=(30.06, 30.98)); e = kf(t, (29.88, 0), (30.16, 1, 'back')); wave(t, 30.98, 1530, BLUE, n=3); gsh(LIME, 560, 1500, 210, 0, .45); y3 = 1191 + 700 * (1 - e)
    for i, (nm, x, y, s, a) in enumerate((('cube_white', 155, 1399, .75, 30.41), ('cube_clay', 925, 1417, .65, 30.49), ('ring_white', 925, 1048, .6, 30.57), ('cube_sky', 166, 1004, .5, 30.65))): k = pin(t, a - .1, .3); j = 90 * max(0, sin(pi * (t - 30.98 - .03 * i) / .4)) if 30.98 < t < 31.5 else 0; k > .01 and (spin(nm, t, lerp(540, x, k), lerp(1190, y, k) - j - 60 * sin(pi * min(1, k)), s * k, 34, 20 * i))
    c.save(); c.clipRect(skia.Rect.MakeWH(1080, 1900)); ob3('three', kf(t, (29.88, -58), (30.4, 16), (32, 0, 'linr')), 540, y3, 1, 0, 1, 1 - .05 * max(0, ring_(t, 30.98))); c.restore()
    r = kf(t, (29.88, 187), (30.1, 121)); x, y, q, w = hop(t, [(30.16, 540, 758, 1), (30.70, 540, 758, 0), (30.98, 540, 758, 170), (33, 540, 758, 0)]); y = y if t > 30.16 else min(1322, y3 - 312 - r); rays(t, 30.98, 540, 1100, 380, 13, -190, 10, BLUE); hero(x, y, r, (kf(t, (30.2, 0), (30.41, -24), (30.6, 24), (30.75, 0)), kf(t, (30.1, -20), (30.4, 4))), q, w, blinks(t, 29.95, 31.25), 1.25); T(t, big='ثلاث ساعات بس !', tb=(*Q[20], Q[20][2] + .1), size=230, y=470, col=BLUE)
def f23(t):
    blue(t, 31.58, 560); cam(t, 31.58, 1.04); u = kf(t, (31.50, 0), (31.86, 1, 'out')); r = lerp(121, 318, u); y = lerp(758, 1157, u); gsh(BLUE, 560, 1492, r, max(0, 1157 - y)); ln = kf(t, (32.72, 0), (33.0, 1)); T(t, 'الحين أبي *أعرف*', (*Q[21], *Q[22]), 'رأيك', Q[22][2:], 310)
    hero(540 - 14 * ln, y, r, (kf(t, (31.9, 0), (32.3, 0), (32.55, -12), (32.75, -8), (32.95, 26)), kf(t, (31.9, 4), (32.4, 18), (32.95, 22))), (LAND(t - 31.86) if t > 31.86 else 1.06) + .012 * sin(t * 5), -5 * ln, blinks(t, 32.15, 33.3), kf(t, (32.7, 1.1), (33, 1.3))); s = pin(t, 32.86, .3)
    if s > .01: c.save(); c.translate(840, 800); c.scale(s, s); rr(-150, -86, 300, 172, 86, WHITE); [c.drawCircle(-70 + i * 70, -26 * max(0, sin(2 * pi * (t * 1.9 - i * .15))), 20, P(k)) for i, k in enumerate((BLUE, LIME, TERRA))]; c.restore()
def f24(t):
    paper(t, 33.64, 480); cam(t, 33.64, 1.05); A = (33.84, 34.08, 34.32); D = [10 * max(0, ring_(t, a + .16, 4, .1)) for a in A]; [pill(s, r, y + D[i], w_, k, pin(t, A[i] - .02, .26)) for i, (s, r, y, w_, k) in enumerate((('الفيديو رهيب', 700, 940, 560, BLUE), ('كيف سوّيته ؟', 940, 1110, 500, INK), ('أبي أسوّي زيّه', 760, 1280, 560, TERRA)))]
    x, y, q, r = hop(t, [(33.72, 80, 500, 0), (34.0, 250, 848, 120), (34.24, 830, 1018, 200), (34.48, 300, 1188, 200), (36, 300, 1188, 0)]); hero(x, y, 92, (kf(t, (33.9, 20), (34.05, 30), (34.3, -30), (34.55, 10)), kf(t, (34.0, 0), (34.5, 0), (34.65, -30))), q, r, blinks(t, 34.6), 1.15); k = kf(t, (34.36, 0), (34.62, 1, 'back')); k > .01 and cmd(t, 1500, '', 99, 100, k=k); TP(t, '*علّمني*', Q[23], 'بالكومنتات', Q[23][1:], 240)
def f25(t):
    ink(t, 34.95); cam(t, 34.95, hit=(35.47,)); s = kf(t, (34.95, .3), (35.47, 1, 'back')); gsh(INK, 590, 1505, 250, 40, .8); ob3('card', kf(t, (34.95, -60), (35.6, 20), (36.6, -16, 'expo'), (37.4, 24, 'expo')), 584, 1125 + 8 * sin(t * 3), s); spin('ring_sky', t, 935 + 400 * (1 - pin(t, 35.6)), 1399, .62, 30); u = kf(t, (35.75, 0), (36.0, 1)); 
    for nm, x0, a in (('cube_clay', 1250, 35.85), ('cube_white', -200, 36.05), ('cube_sky', 1250, 36.25)):   # the tools fly into the card
        k = (t - a) / .42
        if 0 < k < 1: spin(nm, t, lerp(x0, 600, k), lerp(1500, 1100, k) - 1400 * k * (1 - k) * .55, .5 * (1 - k ** 3), 70)
    x, y, q, r = hop(t, [(34.9, -150, 1373, 0), (35.25, 262, 1373, 130), (36.34, 262, 1373, 0), (36.60, 262, 1373, 130), (38, 262, 1373, 0)]); gsh(INK, x, 1509, 136, 1373 - y, .8); hero(x, y, 136, (kf(t, (35.3, 28), (36.7, 30), (36.95, 0)), kf(t, (35.3, 24), (36.7, 24), (36.95, 4))), q, r, blinks(t, 35.8, 36.95), 1.12)
    T(t, 'وإذا تبي *الـ*', (*Q[24][:2], Q[24][2] - .04), 'Skill', Q[24][2:], 320); line(c, [(a, TB if i == 3 else TL, 70, PAPER, q) for i, (a, q) in enumerate(zip('اللي استخدمتها في هالفيديو'.split(), Q[24][3:]))], 1660, t, gap=.24)
def f26(t):
    paper(t, 37.22, 480); cam(t, 37.22); k = kf(t, (37.2, .3), (37.5, 1, 'back')); cmd(t, 1090, 'Skill', 38.0, 38.34, send=38.88, k=k); line(c, [('بالكومنتات', TB, 92, INK, Q[25][3])], 1400, t); TP(t, 'اكتب *كلمة*', Q[25], 'Skill', Q[25][2:], 320)
    x, y, q, r = hop(t, [(37.25, 120, 600, 0), (37.60, 300, 969, 160), (37.86, 300, 969, 0), (38.06, 480, 969, 90), (38.22, 640, 969, 70), (38.38, 800, 969, 70), (38.80, 800, 969, 0), (38.98, 800, 969, 110), (40, 800, 969, 0)]); hero(x, y, 121, (kf(t, (37.6, 20), (38.4, 10), (38.55, -34)), kf(t, (37.6, -14), (38.45, -20), (38.6, -26))), q, r, blinks(t, 37.78, 38.7), 1.15)
    e = kf(t, (38.40, 0), (38.74, 1, 'expo')); cursor(c, lerp(560, 176, e), lerp(2050, 1180, e), 1.6, press=max(0, 1 - abs(t - 38.90) / .06)); u = (t - 38.88) / .35; 0 < u < 1 and c.drawCircle(158, 1155, 50 + 130 * E['out'](u), stroke(BLUE, 12 * (1 - u) + 1))
def f27(t):
    blue(t, 39.19); cam(t, 39.19, 1.1, -3); u = kf(t, (39.12, 0), (39.62, 1, 'out')); a = 1 - E['inn']((t - 39.7) / .4); [c.drawLine(x - 500 * (1 - u), y + 160 * (1 - u), x + 170 * a, y - 60 * a, stroke(LIME, 11, .85 * a)) for x, y in ((40, 1560), (-10, 1360), (150, 1720))]
    gsh(BLUE, 600, 1560, 260, 190, .55); w_ = sin((t - 39.6) * 2.2); hero(lerp(120, 460, u), lerp(1250, 985, u) + 10 * w_, lerp(60, 246, u), (kf(t, (39.4, 26), (39.8, 0)), kf(t, (39.4, 10), (39.8, 2), (40.2, 4))), 1 + .10 * (1 - u) + .03 * ring_(t, 39.62), lerp(-24, -7, u) + 1.5 * w_, blinks(t, 39.95), 1.18, wink=kf(t, (40.42, 0), (40.5, 1, 'linr'), (40.72, 1), (40.82, 0, 'linr')))
    v = kf(t, (39.18, 0), (39.74, 1, 'back')); ob3('card', kf(t, (39.2, -60), (39.9, 20), (41.2, 6, 'linr')), lerp(100, 715, v), lerp(1300, 1300, v) - 160 * sin(pi * min(1, v)) + 14 * sin((t - 39.6) * 2.2 + .7), .70 * max(.05, v), lerp(-50, 13, v) + 2 * w_); T(t, '*وبأرسلها*', Q[26], 'لـك !', (Q[26][1], Q[26][1] + .1), 280, kash=(39.86, 160))

CUT = [0, 2.1, 3.85, 4.97, 6.28, 8.3, 10.24, 11.75, 12.95, 14.30, 15.5, 16.43, 17.95, 18.66, 19.62, 20.98, 21.70, 22.55, 24.57, 27.12, 28.78, 29.86, 31.56, 33.64, 34.95, 37.22, 39.26, 41.2]
TR = [None, ('panel',), ('iris', 235, 1388, LIME), ('whip',), ('whip',), ('iris', 540, 1400, BLUE), ('iris', 540, 1086, SKY), ('panel',), ('cut',), ('cut',), ('panel',), ('up',), ('iris', 551, 1128, LIME), ('zoom', 545, 1130), ('cut',), ('eye',), ('cut',), ('panel',), ('up',), ('iris', 330, 1500, LIME), ('drop',), ('iris', 540, 1400, LIME), ('iris', 540, 758, SKY), ('iris', 840, 800, WHITE), ('whip',), ('panel',), ('iris', 158, 1155, SKY)]
SH = [globals()['f%02d' % i] for i in range(1, 28)]
def shot(i, t): c.save(); SH[i](t); c.restore()
def scene(_, t):
    i = max(k for k in range(27) if CUT[k] <= t or k == 0); j = i + 1
    for k in (i, i + 1):   # a transition runs from .24 s before a cut to .08 s after it
        if 0 < k < 27 and TR[k][0] != 'cut' and CUT[k] - .24 <= t < CUT[k] + .08: q = (t - CUT[k] + .24) / .32; return blend(TR[k], q, k, t)
    shot(i, t)
def blend(tr, q, k, t):
    A, B = (lambda: shot(k - 1, t)), (lambda: shot(k, t)); n = tr[0]; full = skia.Rect.MakeWH(W_, H_); e = E['whip'](q)
    if n == 'panel': B(); c.save(); turn(c, 9 * E['out'](q / .4) + 36 * E['inn']((q - .3) / .7), -1650 * E['inn']((q - .18) / .82)); c.clipRect(full, True); A(); c.restore()
    if n in ('whip', 'up'):
        w, h = (1, 0) if n == 'whip' else (0, 1); c.save(); c.translate(-W_ * e * w, -H_ * e * h); c.clipRect(full); A(); c.restore(); c.save(); c.translate(W_ * (1 - e) * w, H_ * (1 - e) * h); c.clipRect(full); B(); c.restore()
    if n == 'drop': A(); y = -H_ * (1 - E['out']((q - .1) / .9)); c.save(); c.translate(0, y); c.clipRect(full); B(); c.restore()
    if n == 'zoom': z = 1 + 5 * E['inn'](q); c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-lerp(540, tr[1], e), -lerp(960, tr[2], e)); A(); c.restore(); r = 1300 * E['inn']((q - .25) / .75); c.save(); p = skia.Path(); p.addCircle(540, 960, r); c.clipPath(p, True); B(); c.restore()
    if n == 'iris':
        A(); x, y, col = tr[1:]; far = math.hypot(max(x, W_ - x), max(y, H_ - y)) + 20; c.drawCircle(x, y, far * E['expo'](min(1, q / .82)), P(col)); p = skia.Path(); p.addCircle(x, y, far * E['expo']((q - .16) / .84)); c.save(); c.clipPath(p, True); B(); c.restore()
    if n == 'eye': A(); s = E['inn'](q) if q < .5 else E['expo'](q); s = q * q; p = eyepath(540, 1125, 900 + 5200 * s, 30 + 5200 * s); c.save(); c.clipPath(p, True); B(); c.restore()
film = Film(scene, CUT[-1], [CUT[k] for k in range(1, 27) if TR[k][0] == 'cut'] + [CUT[k] + d for k in range(1, 27) if TR[k][0] != 'cut' for d in (.08,)], 10)
if __name__ == '__main__':
    if sys.argv[1] == 'thumbs':
        import cv2; os.makedirs('build/thumb', exist_ok=True)
        for i, t in enumerate(THUMB): c.save(); scene(c, t); c.restore(); cv2.imwrite('build/thumb/%02d.png' % i, cv2.resize(S.toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3], (525, 934), interpolation=cv2.INTER_AREA))
    else: film.main(me, 'out/film.mp4')
