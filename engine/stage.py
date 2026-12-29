"""stage.py -> drawing helpers shared by every film: easing, sprites, text lines, cameras, panel turns, rendering. Design space 1080x1920, 60 fps."""
import sys, os, math, subprocess, numpy as np, skia
from type_ar import Word
W_, H_, FPS = 1080, 1920, 60
def font(private, free): p = 'fonts/private/' + private; return p if os.path.exists(p) else 'fonts/' + free
SERIF, SERIFK = font('ThmanyahSerifDisplay-Bold.otf', 'MarkaziText.ttf'), font('ThmanyahSerifDisplay-Black.otf', 'MarkaziText.ttf')
TB, TL, TM = (font('GraphikArabic-%s.otf' % w, 'IBMPlexSansArabic-Bold.ttf') for w in ('Bold', 'Light', 'Medium'))
hx = lambda h: skia.Color(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))
INK, PAPER, BLUE, LIME, SKY, TERRA = map(hx, ('0B0B0D', 'F4F4F0', '2340FF', 'D4FF2E', '8EA0FF', 'E0683F'))
def bez(x1, y1, x2, y2):
    def f(x):
        x = min(max(x, 0.), 1.); a, b = 0., 1.
        for _ in range(22):
            t = (a + b) / 2; a, b = (t, b) if 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3 < x else (a, t)
        return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3
    return f
E = dict(out=bez(.12, .8, .2, 1), inn=bez(.7, 0, .9, .3), whip=bez(.8, 0, .15, 1), back=bez(.2, 1.35, .4, 1), kash=bez(.62, 0, .12, 1), expo=bez(.75, 0, .2, 1), fall=bez(.5, 0, .95, .65), linr=lambda x: min(max(x, 0), 1))
def kf(t, *k):   # (time, value[, ease into this key])
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * E[b[2] if len(b) > 2 else 'out']((t - a[0]) / (b[0] - a[0]))
    return k[-1][1]
def P(c, a=1., **k): p = skia.Paint(AntiAlias=True, Color=c, **k); p.setAlphaf(max(0, min(1, a))); return p
_im = {}
def img(j, f):
    if (j, f) not in _im:
        n = 'build/3d/%s/%04d.png' % (j, f); _im[j, f] = skia.Image.open(n) if os.path.exists(n) else None
        if len(_im) > 60: _im.pop(next(iter(_im)))
    return _im[j, f]
SMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())
def sprite(c, j, f, x, y, s=1., sy=None, rot=0, ax=.5, ay=.5, a=1.):   # ax, ay = anchor inside the picture
    i = img(j, int(f))
    if not i or s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, sy if sy is not None else s); c.drawImage(i, -i.width() * ax, -i.height() * ay, SMP, P(INK, a)); c.restore()
def disc(c, col, x, y, r, a):   # one large calm circle: crisp on the upper side, melting away on the lower one
    k = skia.Color4f(col); p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x - r * .5, y - r), (x + r * .4, y + r * .75)], [skia.Color4f(k.fR, k.fG, k.fB, a).toColor(), skia.Color4f(k.fR, k.fG, k.fB, 0).toColor()])); c.drawCircle(x, y, r, p)
def ellipse(c, x, y, w, k, col, sw=0, a=1.):
    p = P(col, a); r = skia.Rect.MakeXYWH(x - w / 2, y - w * k / 2, w, w * k)
    if sw: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw)
    c.drawOval(r, p)
def shadow(c, x, y, w, k, col, a, blur): p = P(col, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - w * k / 2, w, w * k), p)
def rise(c, word, x, y, t, t0, col, d=0, t1=99, clip=None):   # x = centre. The word comes up from behind an edge and leaves the same way
    if t < t0 or t > t1 + .3: return
    h = clip or word.size * 1.0; low = word.size * .42; dy = (h + low) * (1 - E['out']((t - t0) / .42)) - (h + low) * E['inn']((t - t1) / .24)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y - h, W_, y + low)); c.translate(x + word.w(d) / 2, y + dy); c.drawPath(word.path(d), P(col)); c.restore()

_w = {}
def word(t, f, size):
    if (t, f, size) not in _w: _w[t, f, size] = Word(t, f, size, 700 if 'Markazi' in f else None)
    return _w[t, f, size]
def line(c, words, y, t, t1=99, x=540, kash=0, gap=.27, dy=0):   # words: [(text, font, size, colour, time)]; right to left, centred on x. Each word rises on its own; the one with a tatweel is pulled by kash
    W = [word(w[0], w[1], w[2]) for w in words]; d = [kash if w.tat is not None else 0 for w in W]; g = [words[i][2] * gap for i in range(len(W) - 1)] + [0]
    X = x + (sum(w.w(k) for w, k in zip(W, d)) + sum(g)) / 2; right = X
    for (s, f, z, col, t0), w, k, q in zip(words, W, d, g):
        if t0 <= t < t1 + .3:
            up, low = z * 1.02, z * .64; o = (up + low) * (1 - E['out']((t - t0) / .40)) - (up + low) * E['inn']((t - t1) / .22)
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-2000, y - up + dy, 3000, y + low + dy)); c.translate(X, y + o + dy); c.rotate(4 * (1 - E['out']((t - t0) / .45))); c.drawPath(w.path(k), P(col)); c.restore()
        X -= w.w(k) + q
    return right, X   # right and left ends
def turn(c, a, tx=0, D=2300, px=540, py=960):   # perspective turn round a vertical axis, in degrees
    a = math.radians(a); m = skia.Matrix.MakeAll(math.cos(a), 0, 0, 0, 1, 0, math.sin(a) / D, 0, 1); c.translate(px + tx, py); c.concat(m); c.translate(-px, -py)
def camera(c, z=1., rot=0, fx=540, fy=1060, tx=540, ty=1060):   # the point fx, fy of the scene is shown at tx, ty
    c.translate(tx, ty); c.rotate(rot); c.scale(z, z); c.translate(-fx, -fy)
def panel(c, t, a, b, scene, under, d=.30):   # the scene is a sheet: it tilts a little, then whips off to the left; the next colour is behind it
    q = (t - a) / (b - a); c.clear(under); c.save(); ang = 7 * E['out'](q / .45) + 34 * E['inn']((q - .35) / .65); turn(c, ang, -1500 * E['whip' if q < 0 else 'inn']((q - .30) / .70) - 24 * E['out'](q / .4)); c.clipRect(skia.Rect.MakeWH(W_, H_), True); scene(c, t); c.restore()
def cursor(c, x, y, s=1., col=INK, edge=PAPER, press=0):
    p = skia.Path(); p.addPoly([skia.Point(*q) for q in ((0, 0), (0, 74), (17, 58), (29, 86), (43, 80), (31, 52), (54, 52))], True); c.save(); c.translate(x, y); c.rotate(-6); s *= 1 - .14 * press; c.scale(s, s)
    k = P(skia.ColorBLACK, .22); k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)); c.save(); c.translate(6, 10); c.drawPath(p, k); c.restore()
    c.drawPath(p, P(edge, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join)); c.drawPath(p, P(col)); c.restore()
def stroke(col, w, a=1.): return P(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)

S = skia.Surface(W_, H_)
class Film:
    """scene(canvas, t) draws a moment; cuts = times that motion blur must not mix"""
    def __init__(s, scene, dur, cuts, sub=12): s.scene, s.dur, s.cuts, s.sub = scene, dur, [-9, *cuts, 999], sub
    def frame(s, f):
        t = f / FPS + 1e-6; lo = max(x for x in s.cuts if x <= t); hi = min(x for x in s.cuts if x > t) - 1e-4; a = np.zeros((H_, W_, 3), np.float32); c = S.getCanvas()
        for i in range(s.sub): c.save(); s.scene(c, min(hi, max(lo, t + (i / s.sub - .5) * .5 / FPS))); c.restore(); a += S.toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3]
        return (a / s.sub + .5).astype(np.uint8)
    def part(s, a, b, o):
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(s.frame(f).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    def main(s, me, out):   # stills 0.5,1.2 [scale] | film
        if sys.argv[1] == 'stills':
            import cv2; T = [float(x) for x in sys.argv[2].split(',')]; q = float(sys.argv[3]) if len(sys.argv) > 3 else .22; o = sys.argv[4] if len(sys.argv) > 4 else 'build/stills.jpg'; r = []
            for x in T: i = cv2.resize(s.frame(round(x * 60)), None, fx=q, fy=q, interpolation=cv2.INTER_AREA); cv2.putText(i, '%.2f' % x, (5, 16), 0, .5, (0, 0, 255), 1); r.append(i)
            n = min(8, len(r)); r += [np.zeros_like(r[0])] * (-len(r) % n); cv2.imwrite(o, np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])); return
        if sys.argv[1] == 'part': s.part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
        N = round(s.dur * FPS); J = 4; rs = [subprocess.Popen([sys.executable, me, 'part', str(N * i // J), str(N * (i + 1) // J), f'build/p{i}.mp4']) for i in range(J)]
        if any([p.wait() for p in rs]): sys.exit('a part failed')
        open('build/list.txt', 'w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(J))); os.makedirs('out', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'build/list.txt', '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out], check=True); print(out)
