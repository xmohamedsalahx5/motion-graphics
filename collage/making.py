"""How the film was made: storyboard frames first.  making.py board"""
from film2 import *
import json, soundfile as sf
FR = lambda t, w=540: sk(cv2.cvtColor(cv2.resize(cv2.imread(f'{O}film/{int(t * 24):04d}.jpg'), (w, w * 16 // 9), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGBA))
def framed(im, m=16):
    w, h = im.width() + 2 * m, im.height() + 2 * m; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(col((248, 243, 231))); c.drawImage(im, m, m); return s.makeImageSnapshot()
def pic(n, w=420):
    a = cv2.imread(f'{O}u/{n}.webp', -1); a = a if a.shape[2] == 4 else np.dstack([a, np.full(a.shape[:2], 255, 'u1')]); a = cv2.resize(a, (w, int(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA); k = a[..., 3:] / 255.; a[..., :3] = a[..., :3] * k + np.array((214, 228, 238)) * (1 - k); a[..., 3] = 255; return framed(sk(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)), 12)
MONO = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
def mono(c, s, x, y, z, k): c.drawString(s, x, y, skia.Font(MONO, z), skia.Paint(AntiAlias=True, Color=col(k)))
box = lambda c, x, y, w, h, k, r=8, a=1.: c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, skia.Paint(AntiAlias=True, Color=col(k, a)))
V, SR_ = sf.read('/root/.claude/uploads/65260f2b-8ba9-531e-bb04-fbbf487b9b52/52b982a5-4_-______________-___________.wav'); V = np.abs(V.mean(1))
def wave(c, x, y, w, h, a, b, k, n=150):
    q = V[int(a * SR_):int(b * SR_)]; e = np.array([v.max() for v in np.array_split(q, n)]); e = e / V.max()
    for i, v in enumerate(e): box(c, x + i * w / n, y - max(3, v * h / 2), w / n * .62, max(6, v * h), k, 2)
def head(p, tool, title, n, bg=RED, fg=WHITE): p.put(strip_im(title, 190, WHITE, INK, 800 + n), 540, 1480, min(1, 980 / strip_im(title, 190, WHITE, INK, 800 + n).width()), -2, 14); p.put(strip_im(tool, 110, bg, fg, 820 + n), 540, 1700, 1, 2, 12) if tool else None
def bg(p, im, s1=None, s2=None): p.c.drawImage(im, -1200, -700, SO); s1 and p.put(s1, 1010, 520, 1, 12, 10); s2 and p.put(s2, 60, 1560, 1, 16, 10)
def f1(p): bg(p, B_CR, S_b2, S_m2); p.put(framed(FR(104.2, 700)), 540, 740, .92, -3, 30); head(p, None, 'الفيديو ده اتعمل إزاي؟', 1)
def f2(p):
    bg(p, B_MU, S_bl3); p.put(torn(860, 1000, (246, 238, 218), 830), 540, 690, 1, -2, 20); c = p.c; c.save(); c.translate(540, 690); c.rotate(-2); wave(c, -370, -360, 740, 190, 0, 30, RED)
    for i, (s, b, k) in enumerate((('قلبك كان مخرّم', WHITE, INK), ('محدش شافها', RED, WHITE), ('ابن النفيس', BLUE, WHITE), ('طريق تاني', WHITE, INK), ('الصورة كاملة', MUST, INK))): q = strip_im(s, 92, b, k, 840 + i); p.put(q, (110, -110, 130, -90, 60)[i], -165 + i * 135, 1, (-2, 2)[i % 2], 7)
    c.restore(); head(p, 'شات جي بي تي', 'الفكرة', 2)
def f3(p):
    bg(p, B_BL, None, S_m2)
    for i, n in enumerate((9, 5, 7, 16, 25, 17, 18, 14, 12)): x, y = 215 + i % 3 * 325, 230 + i // 3 * 430; q = pic(n, 300); p.put(q, x, y, min(1, 400 / q.height()), (-4, 3, -2, 4, -3, 2, 3, -4, 2)[i], 16)
    head(p, 'شات جي بي تي', 'المشاهد والاستوكات', 3)
def f4(p):
    bg(p, B_RD, S_m2); q = pic(5, 520); p.put(q, 330, 560, .95, -4, 20); c = p.c; c.save(); c.translate(760, 800); c.rotate(3); c.drawRect(skia.Rect.MakeLTRB(-280, -400, 280, 400), skia.Paint(Color=col(WHITE)))
    for i in range(14):
        for j in range(20):
            if (i + j) % 2: c.drawRect(skia.Rect.MakeXYWH(-280 + i * 40, -400 + j * 40, 40, 40), skia.Paint(Color=col((206, 206, 206))))
    c.restore(); p.put(MALP, 720, 740, .48, 3, 18); p.put(MICRO, 900, 1010, .42, 3, 18); head(p, 'فوتوشوب', 'تقفيل المشاهد', 4, BLUE)
def f5(p):
    bg(p, B_BK); c = p.c; L = ((lambda q: q.c.drawImage(BG[1], -610, -690, SO)), (lambda q: (q.put(S_re3, 900, 1400, 1, -10, 10), q.put(S_m2, 60, 330, 1, 20, 10))), (lambda q: (q.put(RAYS, 540, 700, 1, 0, 0), q.put(D_blue, 540, 700, 1, 0, 10))), (lambda q: q.put(LOOK, 540, 900, .6, 0, 16)), (lambda q: q.put(t2('طريق تاني', 230, RED, WHITE, 6), 540, 1500, 1, -2, 12)))
    for i, f in enumerate(L):
        q = sheet(); q.c.clear(0); f(q); im = q.sf.makeImageSnapshot(); c.save(); c.translate(330 + i * 105, 1060 - i * 165); c.concat(skia.Matrix.MakeAll(.52, .0, 0, -.16, .40, 0, 0, 0, 1)); c.translate(-540, -960); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=col(WHITE, .75))); c.drawImage(im, 0, 0, SO); c.restore()
    head(p, 'كلود كود', 'بناء المشهد طبقات', 5)
CODE = ["# 0:33  the wall says no", "slam(TAPE[0], wall, rot=46,", "     at=33.66)", "slam(TAPE[1], wall, rot=-44,", "     at=33.83)", "", "needle(hit=[34.68, 35.20])", "holes.jump_off(at=36.26)", "", "cells(path=artery,", "      color=BLUE, n=9)", "sew(vein, RED, at=45.2)"]
def f6(p):
    bg(p, B_CR, S_bl3, S_re3); p.put(torn(600, 900, (30, 28, 32), 850, 5, 6), 330, 620, 1, -2, 20); c = p.c; c.save(); c.translate(330, 620); c.rotate(-2)
    for i, s in enumerate(CODE): mono(c, s, -272, -370 + i * 66, 31, (150, 150, 140) if s.startswith('#') else (244, 200, 96) if '(' in s and not s.startswith(' ') else (230, 226, 214))
    c.restore(); p.put(framed(FR(33.95, 500)), 800, 720, .92, 3, 26); head(p, 'كلود كود', 'التحريك', 6)
def f7(p):
    c = p.c; bg(p, B_CR, S_b2, S_m2); p.put(framed(FR(41.9, 420)), 540, 420, 1, -1.5, 24); p.put(torn(1000, 560, (30, 28, 32), 851, 5, 6), 540, 1080, 1, 0, 20); a, b = 30, 54; X = lambda t: 70 + (t - a) / (b - a) * 940; c.save(); c.clipRect(skia.Rect.MakeLTRB(66, 810, 1014, 1352))
    for k in range(a, b, 4): mono(c, f'0:{k:02d}', X(k) + 4, 845, 22, (170, 166, 156)); box(c, X(k), 822, 2, 510, (90, 86, 84), 0)
    for i, (u, v) in enumerate(((28.84, 32.04), (32.04, 37.95), (37.95, 42.2), (42.2, 47.7), (47.7, 51.9), (51.9, 56.6))):
        x0, x1 = X(u) + 2, X(v) - 2; r = skia.Rect.MakeLTRB(x0, 865, x1, 985); c.save(); c.clipRect(r); x = x0
        while x < x1: q = FR(u + (v - u) * min(.95, (x - x0) / (x1 - x0) + .2), 68); c.drawImage(q, x, 865); x += 68
        c.restore(); c.drawRect(r, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=col(WHITE)))
    for i, (im, _, _, _, u, v, _) in enumerate(TXT):
        if u < b and v > a: y = 1005 + (i % 2) * 42; box(c, X(u), y, max(14, X(min(v, b)) - X(u) - 3), 34, MUST if i % 3 else RED, 5)
    for i, t in enumerate(CUES):
        if a < t < b: box(c, X(t), 1102 + i % 3 * 30, 16, 22, (88, 150, 186), 4)
    wave(c, 70, 1262, 940, 120, a, b, (226, 214, 188), 190); c.restore(); box(c, X(41.9) - 3, 815, 6, 530, RED, 2); q = skia.Path(); q.addPoly([skia.Point(X(41.9) - 18, 808), skia.Point(X(41.9) + 18, 808), skia.Point(X(41.9), 840)], True); c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(RED))); head(p, None, 'التايم لاين', 7)
def f8(p): bg(p, B_MU, S_bl3, S_red); p.put(pic(9, 430), 275, 560, 1, -4, 20); p.put(framed(FR(41.3, 500)), 775, 700, 1, 3, 26); p.thread([(-40, 1120), (200, 1010), (460, 1130), (640, 1240), (1120, 1180)], 16, RED, 8); head(p, None, 'من فكرة لفيديو', 8)
def cues():
    import sound as S; L = []; S.cue = lambda t, *a: L.append(float(t)); S.mix = lambda *a: None; sound(); return sorted(L)
if __name__ == '__main__':
    fn = O + 'cues.json'
    if not os.path.exists(fn): json.dump(cues(), open(fn, 'w'))
    CUES = json.load(open(fn)); print(len(CUES), 'sounds', len(TXT), 'strips'); r = []
    for f in (f1, f2, f3, f4, f5, f6, f7, f8):
        p = sheet(); f(p); p.c.drawImage(GRAIN[0], 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.4)); r.append(cv2.resize(p.arr(), (720, 1280), interpolation=cv2.INTER_AREA))
    m = lambda R: np.hstack([np.pad(x, ((30, 30), (15, 15), (0, 0)), constant_values=245) for x in R]); cv2.imwrite(O + 'making_board.jpg', np.vstack([m(r[:4]), m(r[4:])])[..., ::-1], [1, 92])
