"""Paper collage kit: engraved shapes, torn white edges, shadows, thread, ink type."""
import sys, os, functools, glob
import numpy as np, cv2, skia
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/engine')
from type_ar import Word
W, H = 1080, 1920
BONE, INK, BLOOD, SLATE, OCHRE, WHITE = (234, 222, 196), (30, 24, 21), (190, 22, 28), (44, 74, 88), (214, 156, 48), (250, 246, 236)
PRIV = ROOT + '/fonts/private/'
THM = sorted((f for f in glob.glob(PRIV + '*') if 'thmanyah' in f.lower() and f.lower().endswith(('.otf', '.ttf'))), key=lambda f: ('display' not in f.lower(), 'black' not in f.lower(), 'bold' not in f.lower()))
DISPLAY = THM[0] if THM else ROOT + '/fonts/MarkaziText.ttf'
SANS = PRIV + 'GraphikArabic-Bold.otf' if os.path.exists(PRIV + 'GraphikArabic-Bold.otf') else ROOT + '/fonts/IBMPlexSansArabic-Bold.ttf'

@functools.lru_cache(None)
def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed); n = cv2.resize(r.random((max(2, int(h / s)) + 2, max(2, int(w / s)) + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); return n - .5
def spline(pts, closed=True, n=24):
    P = np.array(pts, float); P = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    o = np.vstack(o); return o if closed else np.vstack([o, P[-2]])
def mask(shape, polys=(), tubes=()):
    m = np.zeros(shape, 'u1')
    for p in polys: cv2.fillPoly(m, [np.round(spline(p) * 16).astype('i4')], 255, cv2.LINE_AA, 4)
    for p, w in tubes: cv2.polylines(m, [np.round(spline(p, False) * 16).astype('i4')], False, 255, int(w), cv2.LINE_AA, 4)
    return m
def engrave(m, tint=(238, 226, 200), ink=INK, pitch=8, ang=.5, r=90, dark=0., seed=0):
    """mask -> RGBA that looks like an old copper engraving: lines swell in the shadow and bend round the form"""
    a = m.astype('f4') / 255; d = ndi.distance_transform_edt(m > 127).astype('f4'); z = np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1))**2, 0, 1)) * r; z = cv2.GaussianBlur(z, (0, 0), 5)
    gy, gx = np.gradient(z); k = np.sqrt(gx**2 + gy**2 + 1); L = (-gx * -.55 - gy * -.6 + .58) / k; L = np.clip(L + noise(*m.shape, 60, seed) * .25 - dark, 0, 1)
    y, x = np.mgrid[:m.shape[0], :m.shape[1]].astype('f4'); u = x * np.sin(ang) + y * np.cos(ang) + z * .55 + noise(*m.shape, 90, seed + 1) * 16
    def lines(u, t, p): s = np.abs(((u / p) % 1) - .5) * 2; return np.clip((t - s) * p * .55 + .5, 0, 1)
    c = lines(u, np.clip(.92 - L * 1.12, 0, .9), pitch); v = x * np.cos(ang * 1.2) - y * np.sin(ang * 1.2) + z * .5; c = np.maximum(c, lines(v, np.clip(.45 - L * 1.25, 0, .7), pitch)); c = np.maximum(c, np.clip(1 - np.abs(d - 2) / 2.6, 0, 1) * (d > 0))
    wash = (.80 + .24 * L)[..., None] * np.array(tint, 'f4'); rgb = wash * (1 - c[..., None]) + np.array(ink, 'f4') * c[..., None]; return np.dstack([np.clip(rgb, 0, 255), a * 255]).astype('u1')
def over(a, b):
    """b on top of a, both straight RGBA"""
    A, B = a.astype('f4'), b.astype('f4'); q = B[..., 3:] / 255; p = A[..., 3:] / 255 * (1 - q); o = q + p; return np.dstack([(B[..., :3] * q + A[..., :3] * p) / np.maximum(o, 1e-4), o * 255]).astype('u1')
def cut(im, edge=11, rough=7, seed=0, pad=40):
    """scissors: a rough white paper margin round whatever is opaque"""
    im = np.pad(im, ((pad, pad), (pad, pad), (0, 0))); h, w = im.shape[:2]; d = ndi.distance_transform_edt(im[..., 3] < 128).astype('f4'); n = noise(h, w, 26, seed) * rough * 2 + noise(h, w, 5, seed + 1) * rough * .7
    a = np.clip(edge + n - d + .5, 0, 1); f = 244 + noise(h, w, 3, seed + 2) * 16; P = np.dstack([f, f * .985, f * .945, a * 255]).clip(0, 255).astype('u1'); return over(P, im)
def torn(w, h, col=BONE, seed=0, edge=9, rough=10, grain=1., sides='lrtb'):
    """sheet of torn paper"""
    p = 40; m = np.zeros((h + 2 * p, w + 2 * p), 'f4'); y, x = np.mgrid[:h + 2 * p, :w + 2 * p].astype('f4'); big = 1e4
    d = np.minimum.reduce([x - p if 'l' in sides else x + big, w + p - x if 'r' in sides else x + big, y - p if 't' in sides else y + big, h + p - y if 'b' in sides else y + big]); S = m.shape
    d = d + noise(*S, 70, seed) * rough * 2.2 + noise(*S, 14, seed + 1) * rough + noise(*S, 4, seed + 2) * 3; a = np.clip(d, 0, 1); inner = np.clip((d - edge + noise(*S, 20, seed + 3) * edge) / 2, 0, 1)[..., None]
    c = np.array(col, 'f4') * (1 + (noise(*S, 240, seed + 4) * .13 + noise(*S, 3, seed + 5) * .09 + noise(*S, 1.3, seed + 6) * .05) * grain)[..., None]; return np.dstack([c * inner + 246 * (1 - inner), a * 255]).clip(0, 255).astype('u1')
def sk(im): return skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kRGBA_8888_ColorType)
def col(c, a=1.): return skia.Color(*[int(v) for v in c], int(a * 255))
class Page:
    def __init__(s, bg=BONE, seed=1, w=W, h=H):
        s.w, s.h = w, h; s.sf = skia.Surface(w, h); s.c = s.sf.getCanvas(); b = torn(w, h, bg, seed, sides=''); s.c.drawImage(sk(b[40:-40, 40:-40]), 0, 0)
    def put(s, im, x, y, sc=1., rot=0., lift=10, op=1., pivot=None):
        """centre at x, y; lift = height above the table, drives the shadow"""
        im = sk(im) if isinstance(im, np.ndarray) else im; w, h = im.width(), im.height(); c = s.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); px, py = pivot or (w / 2, h / 2); c.translate(-px, -py); so = skia.SamplingOptions(skia.CubicResampler.Mitchell())
        if lift:
            import math; a = math.radians(rot); dx, dy = lift * .7, lift * 1.25; X, Y = (dx * math.cos(a) + dy * math.sin(a)) / sc, (-dx * math.sin(a) + dy * math.cos(a)) / sc
            for g, o in ((1., .34), (.25, .30)): c.drawImage(im, 0, 0, so, skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(X * g, Y * g, lift * .8 * g / sc + .8, lift * .8 * g / sc + .8, col((28, 16, 10), o * op))))
        c.drawImage(im, 0, 0, so, skia.Paint(Alphaf=op)); c.restore()
    def path(s, pts, closed=False):
        q = spline(pts, closed); p = skia.Path(); p.moveTo(*q[0]); [p.lineTo(*v) for v in q[1:]]; return p
    def thread(s, pts, w=15, c=BLOOD, lift=9, t=1., t0=0.):
        """twisted cotton"""
        p = s.path(pts) if not isinstance(pts, skia.Path) else pts; m = skia.PathMeasure(p, False); L = m.getLength(); q = skia.Path(); m.getSegment(L * t0, L * t, q, True); mk = lambda w, cc, **k: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=cc, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **k)
        s.c.save(); s.c.translate(lift * .7, lift * 1.25); s.c.drawPath(q, mk(w, col((28, 12, 8), .42), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lift * .45 + .5))); s.c.restore()
        dk = tuple(v * .58 for v in c); lt = tuple(min(255, v * 1.18 + 26) for v in c); s.c.drawPath(q, mk(w, col(dk))); s.c.drawPath(q, mk(w * .74, col(c)))
        a = L * t0
        while a < L * t:
            r = m.getPosTan(a)
            if r: 
                (x, y), (tx, ty) = [(v.x(), v.y()) if hasattr(v, 'x') else v for v in r]; nx, ny = -ty, tx; k = w * .36; s.c.drawLine(x - nx * k - tx * k, y - ny * k - ty * k, x + nx * k + tx * k, y + ny * k + ty * k, mk(w * .13, col(dk, .75))); g = w * .2; s.c.drawLine(x - nx * k * .6 - tx * k * .6 + tx * g, y - ny * k * .6 - ty * k * .6 + ty * g, x + nx * k * .5 + tx * k * .5 + tx * g, y + ny * k * .5 + ty * k * .5 + ty * g, mk(w * .13, col(lt, .8)))
            a += w * .55
        return q
    def needle(s, x, y, ang, L=300, w=17, lift=14):
        """tip at x, y pointing along ang degrees; returns the eye"""
        import math; c = s.c; p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-L * .3, -w * .5, -L * .5, -w * .5, -L * .8, -w * .55); p.cubicTo(-L * .9, -w * .75, -L, -w * .6, -L, 0); p.cubicTo(-L, w * .6, -L * .9, w * .75, -L * .8, w * .55); p.cubicTo(-L * .5, w * .5, -L * .3, w * .5, 0, 0); e = skia.Path(); e.addOval(skia.Rect.MakeLTRB(-L * .965, -w * .24, -L * .85, w * .24)); p = skia.Op(p, e, skia.kDifference_PathOp); r = math.radians(ang)
        c.save(); c.translate(x + lift * .7, y + lift * 1.25); c.rotate(ang); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col((28, 12, 8), .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lift * .4))); c.restore(); c.save(); c.translate(x, y); c.rotate(ang)
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -w * .6), (0, w * .6)], [col((235, 232, 222)), col((250, 250, 246)), col((92, 88, 84)), col((150, 146, 140))], [0, .35, .7, 1]))); c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=col(INK, .8))); c.restore(); return x - math.cos(r) * L * .9, y - math.sin(r) * L * .9
    def text(s, t, x, y, size, c=INK, font=None, align='c', wght=None, rot=0):
        f = font or DISPLAY; w = Word(t, f, size, 700 if f.endswith('MarkaziText.ttf') and wght is None else wght); ox = {'c': w.width / 2, 'r': 0, 'l': w.width}[align]; s.c.save(); s.c.translate(x, y); s.c.rotate(rot); s.c.translate(ox, 0); s.c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(c))); s.c.restore(); return w.width
    def strip(s, t, x, y, size, bg=WHITE, c=INK, rot=0., font=None, lift=10, seed=3, padx=.42, pady=.36):
        """words on a torn strip"""
        f = font or DISPLAY; w = Word(t, f, size, 700 if f.endswith('MarkaziText.ttf') else None); b = w.path().computeTightBounds(); im = torn(int(b.width() + size * padx * 2), int(b.height() + size * pady * 2), bg, seed, edge=5, rough=5); s.put(im, x, y, 1, rot, lift); s.c.save(); s.c.translate(x, y); s.c.rotate(rot); s.c.translate(-b.centerX(), -b.centerY()); s.c.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(c))); s.c.restore()
    def dot(s, x, y, r, lift=0, c=(24, 18, 16), seed=0, rot=0, sq=1.):
        n = int(r * 2 + 8); yy, xx = np.mgrid[:n, :n].astype('f4') - n / 2; a = np.clip(r - np.hypot(xx, yy) + noise(n, n, 7, seed) * 2, 0, 1); im = np.dstack([np.full((n, n), v, 'f4') * (1 + noise(n, n, 2, seed + 1) * .3) for v in c] + [a * 255]).clip(0, 255).astype('u1'); s.put(im, x, y, 1, rot, lift)
    def hole(s, x, y, r, behind=(70, 12, 14)):
        """a real hole: dark, with the paper's thickness lit on its lower lip"""
        p = skia.Path(); p.addCircle(x, y, r); s.c.drawCircle(x + 1.5, y + 2, r + 2.5, skia.Paint(AntiAlias=True, Color=col(WHITE))); s.c.drawPath(p, skia.Paint(AntiAlias=True, Color=col(behind))); s.c.save(); s.c.clipPath(p, True); s.c.drawCircle(x + r * .22, y + r * .34, r * 1.06, skia.Paint(AntiAlias=True, Color=col((0, 0, 0), .0))); s.c.drawCircle(x, y, r + r * .25, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * .9, Color=col((0, 0, 0), .55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .2))); s.c.restore()
    def arr(s): return s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    def save(s, f): cv2.imwrite(f, s.arr()[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
