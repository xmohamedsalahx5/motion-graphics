"""film.py stills 0.5,1.2 [scale] | film -> the second sample, 9 s, four scenes on a 120 BPM grid. Needs the frames of objects.py and build/mix.wav."""
import os, sys, math; me = os.path.abspath(__file__); os.chdir(os.path.join(os.path.dirname(me), '..')); sys.path.insert(0, 'engine'); from stage import *
GX, GY = 540, 1560
def mic(c, t, land, high=-1750, a=.08):   # t0 of the picture sequence is land - .45
    u = t - land + .45; ellipse_t = t - land
    for t0, w1, sw in ((0, 1100, 16), (.10, 1500, 9), (.22, 1900, 5)):
        q = (ellipse_t - t0) / .75
        if 0 < q < 1: ellipse(c, GX, GY, 420 + (w1 - 420) * E['out'](q), .21, LIME, sw * (1 - q * .7), 1 - q * q)
    up = kf(u, (a, high), (.45, 0, 'fall'), (.58, -46, 'out'), (.70, 0, 'fall')); sq = kf(u, (.449, 1.05), (.50, .88, 'out'), (.61, 1.04, 'out'), (.77, 1, 'out'))
    near = max(0, 1 + up / 700); shadow(c, GX, GY + 6, 490 * (.5 + .5 * near), .17, hx('0A1C9E'), .75 * near, 16); sprite(c, 'mic', min(119, max(0, u * 60)), GX, GY + up, .96 * (2 - sq), .96 * sq, ay=879 / 960)
def voice(c, t, T):
    for t0 in T:
        q = (t - t0) / .8
        if 0 < q < 1:
            r = 190 + 330 * E['out'](q)
            for s in (0, 180): c.drawArc(skia.Rect.MakeXYWH(GX - r, 1060 - r, 2 * r, 2 * r), s - 27, 54, False, stroke(LIME, 11 * (1 - .6 * q), (1 - q) * .95))

# ---- 1 · 0.00-2.25 · blue: the microphone lands, a cursor pulls the word open
def s1(c, t):
    c.clear(BLUE); c.save(); z = kf(t, (.0, 1.42), (.95, 1.0, 'out'), (2.3, 1.05, 'linr')); camera(c, z, kf(t, (0, -7), (.95, 0, 'out'), (2.3, 1.2, 'linr')), fy=1400, ty=1400); turn(c, kf(t, (0, 16), (1.0, 0, 'out'), (2.3, -5, 'linr')))
    disc(c, SKY, kf(t, (0, 900), (2.4, 600, 'linr')), 1130, 620, .62); voice(c, t, (1.40, 1.62, 1.84)); mic(c, t, .5, -1020, -.05); c.restore()
    line(c, (('كل', TL, 86, PAPER, .55), ('اللي', TL, 86, PAPER, .67), ('عليك', TB, 86, PAPER, .80)), 352, t)
    k = kf(t, (1.40, 0), (1.80, 235, 'kash'), (2.3, 246, 'linr')); r, l = line(c, (('صـوتك', SERIF, 262, LIME, 1.0),), 610, t, kash=k)
    if t > 1.02: q = E['out']((t - 1.02) / .30); cursor(c, l + 14 + 420 * (1 - q), 596 + 520 * (1 - q), 1.25, press=kf(t, (1.33, 0), (1.38, 1), (1.84, 1), (1.90, 0)))

# ---- 2 · 2.25-4.50 · paper: the play shape is scaled like a designer does it; at the click things fly out and the word opens
CLK = 3.75; SAT = (('cube', -350, -345, .98, 14, 0), ('ring', 355, -300, .92, -10, .05), ('pill', -355, 335, .92, -12, .03), ('ball', 345, 330, .66, 8, .08))
STEP = (.40, .47, .56, .66, .76, .82)
def s2(c, t):
    c.clear(PAPER); c.save(); camera(c, kf(t, (2.2, 1.35), (2.75, 1.0, 'out'), (4.5, 1.06, 'linr')), kf(t, (2.2, 6), (2.8, 0, 'out'), (4.5, -1.5, 'linr')), fy=1160, ty=1160); turn(c, kf(t, (2.2, -30), (2.85, 0, 'out'), (4.5, 5, 'linr')))
    disc(c, LIME, kf(t, (2.2, 1000), (2.8, 420, 'out'), (4.5, 520, 'linr')), 1190, 600, .95); y0 = 1160; pop = kf(t, (2.32, 0), (2.66, 1.08, 'out'), (2.86, 1, 'back')); n = kf(t, (3.24, 0), (3.62, 5, 'linr')); i = min(4, int(n)); lead = STEP[0] + (STEP[5] - STEP[0]) * E['whip']((t - 3.22) / .38)
    ink = kf(t, (3.52, STEP[0]), (CLK, STEP[5], 'whip'), (CLK + .10, .86, 'out'), (CLK + .3, STEP[5], 'back')); s = ink * pop; fl = 10 * math.sin((t - 2.3) * 2.4)
    shadow(c, 540, 1645, 560 * s, .12, hx('5A7300'), .32 * min(1, pop), 24)
    for j, x, y, z, r, dl in SAT:
        q = kf(t, (CLK + dl, 0), (CLK + dl + .36, 1.10, 'out'), (CLK + dl + .60, 1, 'back')); w = t * 1.9 + dl * 40
        if q > 0 and not (j == 'ball' and t > 4.08): sprite(c, j, int((t * 60 + dl * 500) % (1 if j == 'ball' else 96)), 540 + x * q + 9 * math.cos(w), y0 + y * q + 16 * math.sin(w), z * min(1, .25 + q * .75), rot=r * math.sin(w * .6))
    sprite(c, 'play', min(162, max(0, (t - 2.28) * 60)), 540, y0 + fl, s)
    if 3.0 < t < CLK + .06:                                                            # selection box: the outline runs ahead, the shape catches up
        a = E['out']((t - 3.0) / .15); g = lead * 860 * .87; X, Y = 540 - g / 2, y0 + fl - g / 2
        for k in range(3):
            q = lead - (k + 1) * .055
            if ink < q: h = q * 860 * .87; c.drawRoundRect(skia.Rect.MakeXYWH(540 - h / 2, y0 + fl - h / 2, h, h), 6, 6, stroke(BLUE, 3, .35 - k * .09))
        c.drawRect(skia.Rect.MakeXYWH(X, Y, g, g), stroke(BLUE, 5, a))
        for u in (0, .5, 1):
            for v in (0, .5, 1):
                if (u, v) != (.5, .5): R = skia.Rect.MakeXYWH(X + g * u - 12, Y + g * v - 12, 24, 24); c.drawRect(R, P(PAPER, a)); c.drawRect(R, stroke(BLUE, 5, a))
        pc = '%d%%' % round(lead / STEP[0] * 100); w = word(pc, TB, 34); c.drawRoundRect(skia.Rect.MakeXYWH(540 - 66, Y + g + 34, 132, 58), 29, 29, P(BLUE, a)); c.save(); c.translate(540 + w.w() / 2, Y + g + 75); c.drawPath(w.path(), P(PAPER, a)); c.restore()
    if 2.86 < t < 4.2:
        g = lead * 860 * .435; q = E['out']((t - 2.86) / .28); e = E['inn']((t - 3.80) / .24); cursor(c, 540 + g + 6 + 560 * (1 - q) + 500 * e, y0 + fl + g + 6 + 420 * (1 - q) + 700 * e, 1.25, press=kf(t, (3.16, 0), (3.21, 1), (CLK, 1), (CLK + .06, 0)))
    c.restore(); hop = kf(t, (CLK, 0), (CLK + .09, -26, 'out'), (CLK + .24, 0, 'fall'))
    line(c, (('واحنا', TL, 86, INK, 2.50), ('نحوّله', TB, 86, INK, 2.64)), 352, t); line(c, (('لحركـة', SERIF, 262, BLUE, 2.95),), 610, t, kash=kf(t, (CLK, 0), (CLK + .42, 225, 'kash'), (4.5, 236, 'linr')), dy=hop)
    if t > 4.08:                                                                       # the ink ball rolls to the middle and becomes the next page
        a, b = E['whip']((t - 4.08) / .24), E['expo']((t - 4.20) / .30); x, y = 885 - 345 * a, 1490 - 330 * a; c.drawCircle(x, y, 62 + 1530 * b, P(INK)); sprite(c, 'ball', 0, x, y, .66 * (1 + 1530 * b / 62), a=1 - (t - 4.10) / .14) if t < 4.24 else None

# ---- 3 · 4.50-6.95 · ink: one line, an anchor on every beat, something flies out of each
CURVE = skia.Path(); CURVE.moveTo(-60, 1590); CURVE.cubicTo(180, 1640, 330, 1590, 400, 1400); CURVE.cubicTo(480, 1170, 270, 1010, 430, 900); CURVE.cubicTo(600, 790, 880, 860, 860, 1090); CURVE.cubicTo(845, 1290, 640, 1400, 700, 1560); CURVE.cubicTo(740, 1660, 880, 1640, 930, 1530)
_pm = skia.PathMeasure(CURVE, False); LEN = _pm.getLength(); BEAT = (4.55, 5.0, 5.5, 6.0, 6.45)
def _anchors():   # length along the curve at each of its points
    r, p = [0], [(400, 1400), (430, 900), (860, 1090), (700, 1560), (930, 1530)]
    for q in p: r.append(min((math.dist((lambda z: (z.x(), z.y()))(_pm.getPosTan(l)[0]), q), l) for l in np.arange(r[-1] + 60, LEN + 1, 4.))[1])
    return r
AN = _anchors(); OBJ = (('cube', 250, 1215, .86, 0), ('ring', 250, 860, .80, 1), ('play', 645, 1150, .30, 2), ('pill', 500, 1600, .84, 3))
def s3(c, t):
    c.clear(INK); T = (*BEAT, 6.75); d = AN[0] + 0
    for i in range(5): d += (AN[i + 1] - AN[i]) * E['whip']((t - T[i]) / (T[i + 1] - T[i] - .05))
    p, tan = _pm.getPosTan(min(d, LEN - .5)); px, py = p.x(), p.y(); m = kf(t, (4.95, 0), (6.0, 1, 'whip')); fold = E['inn']((t - 6.62) / .30)
    c.save(); z = 2.0 - 1.0 * m; camera(c, z, kf(t, (4.5, 10), (5.6, 0, 'out'), (7, -2, 'linr')), px * (1 - m) + 540 * m, py * (1 - m) + 1180 * m, 540, 1150 * (1 - m) + 1180 * m); turn(c, kf(t, (4.5, 20), (6.0, -4, 'out'), (7, 6, 'linr')), py=1180)
    disc(c, BLUE, kf(t, (4.5, 760), (7, 480, 'linr')), 1230, 600, .80 * E['out']((t - 4.6) / .8))
    seg = skia.Path(); _pm.getSegment(0, d, seg, True); c.drawPath(seg, stroke(LIME, 11))
    for j, x, y, s, i in OBJ:                                                          # shot out of the anchor
        t0 = BEAT[i + 1]; q = kf(t, (t0, 0), (t0 + .34, 1.08, 'out'), (t0 + .55, 1, 'back'))
        if q <= 0: continue
        a = _pm.getPosTan(AN[i + 1])[0]; w = t * 2 + i * 1.7; q2 = q; f = 70 + int((t - t0) * 40) if j == 'play' else int((t * 60 + i * 31) % 96)
        sprite(c, j, f, a.x() + (x - a.x()) * q2 + 7 * math.cos(w), a.y() + (y - a.y()) * q2 + 12 * math.sin(w), s * min(1, .2 + .8 * q), rot=40 * (1 - min(q, 1)) + 8 * math.sin(w * .7))
    for i, l in enumerate(AN[1:], 1):
        t0 = T[i]; q = E['back']((t - t0 + .05) / .25)
        if t < t0 - .05: continue
        a, b = _pm.getPosTan(l - .5 if i == 5 else l); h = 105 * q; A = [(a.x() + b.x() * h * k, a.y() + b.y() * h * k) for k in (-1, 1)]; c.drawLine(*A[0], *A[1], stroke(SKY, 4))
        for u in A: c.drawCircle(*u, 9 * q, P(SKY))
        k = 15 * q * (1 + .8 * max(0, 1 - (t - t0) / .2)); c.drawRect(skia.Rect.MakeXYWH(a.x() - k, a.y() - k, 2 * k, 2 * k), P(PAPER))
    ang = math.degrees(math.atan2(tan.y(), tan.x())); lean = 55 + 16 * math.sin(math.radians(ang)); sprite(c, 'pen', int(t * 60) % 96, px, py, 1.06, rot=lean - 52 * m + kf(t, (5.35, 0), (5.60, 62, 'whip'), (5.98, 0, 'whip')), ax=180 / 360, ay=360 / 420)
    c.restore()
    line(c, (('كل', TL, 86, PAPER, 4.72), ('حاجة', TL, 86, PAPER, 4.88), ('بتتحرّك', TB, 86, PAPER, 5.04)), 352, t); line(c, (('على', SERIF, 196, LIME, 5.74), ('الإيقـاع', SERIF, 196, LIME, 5.90)), 600, t, kash=kf(t, (6.08, 0), (6.48, 120, 'kash'), (7, 128, 'linr')), gap=.20)

# ---- 4 · 6.95-9.00 · blue again: the call
def s4(c, t):
    c.clear(BLUE); c.save(); camera(c, kf(t, (6.9, 1.35), (7.9, 1.0, 'out'), (9, 1.05, 'linr')), kf(t, (6.9, 7), (7.9, 0, 'out'), (9, -1.2, 'linr')), fy=1400, ty=1400); turn(c, kf(t, (6.9, -18), (7.9, 0, 'out'), (9, 5, 'linr')))
    disc(c, SKY, kf(t, (6.9, 1100), (7.5, 540, 'out'), (9, 450, 'linr')), 1130, 620, .62); voice(c, t, (8.0, 8.22, 8.44, 8.66)); mic(c, t, 7.5, -1300, .0); c.restore()
    line(c, (('ابعت', TL, 86, PAPER, 7.02), ('صوتك', TB, 86, PAPER, 7.18)), 352, t); line(c, (('والبـاقي', SERIF, 184, LIME, 7.50), ('علينا', SERIF, 184, LIME, 7.68)), 600, t, kash=kf(t, (8.0, 0), (8.44, 105, 'kash'), (9, 111, 'linr')), gap=.20)

C1, C2, C3 = 2.25, 4.42, 6.95
def film(c, t):
    if t < 2.0: s1(c, t)
    elif t < C1: panel(c, t, 2.0, C1, s1, PAPER)
    elif t < C2: s2(c, t)
    elif t < 6.70: s3(c, t)
    elif t < C3: panel(c, t, 6.70, C3, s3, BLUE)
    else: s4(c, t)
if __name__ == '__main__': Film(film, 9.0, (C1, C2, C3)).main(me, 'out/sample2.mp4')
