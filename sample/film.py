"""film.py MODE -> the 5 s sample. MODE: stills 0.5,1.2 (contact sheet in build/) | film (out/sample.mp4). 1080x1920, 60 fps, motion blur from sub-frames."""
import sys, os, math, subprocess, numpy as np, skia
H = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.abspath(__file__); os.chdir(os.path.join(H, "..")); sys.path.insert(0, "engine"); from type_ar import Word
W_, H_, FPS, DUR, SUB = 1080, 1920, 60, 5.0, 6
hx = lambda h: skia.Color(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))
INK, PAPER, BLUE, LIME, SKY, TERRA = map(hx, ('0B0B0D', 'F4F4F0', '2340FF', 'D4FF2E', '8EA0FF', 'E0683F'))
MZ, PX = 'fonts/MarkaziText.ttf', 'fonts/IBMPlexSansArabic-Bold.ttf'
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

w1, W1 = Word('ابدأ', PX, 92), Word('بصـوتك', MZ, 300, 700)
w2, W2 = Word('وحوّله', PX, 92), Word('لحركـة', MZ, 300, 700)
GX, GY = 540, 1500                     # where the microphone stands
LAND, JUMP, CUT, POP = .45, 2.05, 2.34, 2.30

def s1(c, t):
    c.clear(BLUE); disc(c, SKY, kf(t, (0, 880), (2.4, 640, 'linr')), 1130, 620, .62)
    for i, (t0, w0, w1_, sw) in enumerate(((LAND, 420, 1100, 16), (LAND + .10, 420, 1500, 9), (LAND + .22, 420, 1900, 5))):      # landing waves
        q = (t - t0) / .75
        if 0 < q < 1: ellipse(c, GX, GY, w0 + (w1_ - w0) * E['out'](q), .21, LIME, sw * (1 - q * .7), 1 - q ** 2)
    for t0 in (1.28, 1.52, 1.76):       # the voice: waves leave the head while the word is pulled
        q = (t - t0) / .8
        if 0 < q < 1:
            r = 190 + 330 * E['out'](q)
            for s in (0, 180): p = P(LIME, (1 - q) * .95, StrokeWidth=11 * (1 - .6 * q), Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap); c.drawArc(skia.Rect.MakeXYWH(GX - r, 990 - r, 2 * r, 2 * r), s - 27, 54, False, p)
    up = kf(t, (.10, -1700), (LAND, 0, 'fall'), (LAND + .13, -46, 'out'), (LAND + .25, 0, 'fall'), (JUMP - .16, 0), (JUMP, 0), (JUMP + .30, -2000, 'inn'))
    sq = kf(t, (LAND - .001, 1.05), (LAND + .05, .88, 'out'), (LAND + .16, 1.04, 'out'), (LAND + .32, 1, 'out'), (JUMP - .20, 1), (JUMP - .02, .82, 'out'), (JUMP + .08, 1.12, 'out'))
    near = max(0, 1 + up / 700); shadow(c, GX, GY + 6, 560 * (.5 + .5 * near), .17, hx('0A1C9E'), .75 * near, 16)
    q = kf(t, (JUMP + .02, 0), (CUT, 1, 'expo'))     # the last wave opens into the next background
    if q > 0: ellipse(c, GX, GY - 460 * q, 60 + 3300 * q, .21 + .95 * q, PAPER)
    sprite(c, 'mic', min(141, max(0, t * 60)), GX, GY + up, 1.12 * (2 - sq), 1.12 * sq, ay=879 / 960)
    k = kf(t, (1.18, 0), (1.72, 215, 'kash'), (2.02, 200, 'linr'))
    if t < CUT:
        rise(c, w1, 540, 352, t, .62, PAPER, t1=1.93); rise(c, W1, 540, 610, t, .84, LIME, k, t1=1.96)

SAT = (('cube', -330, -330, 1.02, 14, 0), ('ring', 345, -250, .92, -10, .06), ('ball', 350, 285, .62, 8, .12), ('pill', -345, 300, .98, -12, .03))
def s2(c, t):
    c.clear(PAPER); disc(c, LIME, kf(t, (2.3, 300), (5, 470, 'linr')), 1190, kf(t, (CUT, 0), (CUT + .55, 600, 'out')), .95); u = t - POP; y0 = 1160
    s = kf(t, (POP, 0), (POP + .42, 1.10, 'out'), (POP + .72, 1.0, 'back'), (5.0, 1.05, 'linr')); fl = 14 * math.sin(u * 2.4)
    shadow(c, 540, 1660, 520 * min(1, s) - fl * 2, .12, hx('5A7300'), .30 * min(1, s), 26)
    HIT = 3.12                          # kashida opens and the objects shoot out from behind
    def sat(front):
        for j, x, y, z, r, dl in SAT:
            if (j in ('ball',)) != front: continue
            q = kf(t, (HIT + dl, 0), (HIT + dl + .50, 1.10, 'out'), (HIT + dl + .85, 1, 'back'));
            if q <= 0: continue
            n = 1 if j == 'ball' else 96; f = int((t * 60 + dl * 500) % n); w = t * 1.9 + dl * 40
            sprite(c, j, f, 540 + x * q + 9 * math.cos(w), y0 + y * q + 16 * math.sin(w), z * min(1, .25 + q * .75), rot=r * math.sin(w * .6))
    sat(False); pu = 1 + .05 * kf(t, (HIT - .10, 0), (HIT, -1, 'out'), (HIT + .10, 1, 'out'), (HIT + .4, 0, 'out'))
    sprite(c, 'play', min(162, max(0, u * 60)), 540, y0 + fl, s * pu * .96); sat(True)
    k = kf(t, (3.10, 0), (3.62, 235, 'kash'), (5.0, 262, 'linr'))
    rise(c, w2, 540, 352, t, 2.52, INK); rise(c, W2, 540, 610, t, 2.76, BLUE, k)

S = skia.Surface(W_, H_)
def draw(t):
    c = S.getCanvas(); c.save(); (s1 if t < CUT else s2)(c, t); c.restore(); return S.toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3]
def frame(f):   # half-shutter blur; sub-frames never cross the cut
    t = f / FPS; lo = CUT if t >= CUT else -1; hi = 99 if t >= CUT else CUT - 1e-4; a = np.zeros((H_, W_, 3), np.float32)
    for i in range(SUB): a += draw(min(hi, max(lo, t + (i / SUB - .5) * .5 / FPS)))
    return (a / SUB + .5).astype(np.uint8)
def part(a, b, o):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        import cv2; T = [float(x) for x in sys.argv[2].split(',')]; q = float(sys.argv[3]) if len(sys.argv) > 3 else .3; r = [cv2.resize(frame(round(x * 60)), None, fx=q, fy=q, interpolation=cv2.INTER_AREA) for x in T]
        n = min(6, len(r)); r += [np.zeros_like(r[0])] * (-len(r) % n); cv2.imwrite('build/stills.jpg', np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])); sys.exit()
    if sys.argv[1] == 'part': part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    N = round(DUR * FPS); J = 4; ps = [(N * i // J, N * (i + 1) // J, f'build/p{i}.mp4') for i in range(J)]; rs = [subprocess.Popen([sys.executable, __file__, 'part', str(a), str(b), o]) for a, b, o in ps]
    if any([p.wait() for p in rs]): sys.exit('a part failed')
    open('build/list.txt', 'w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(J))); os.makedirs('out', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'build/list.txt', '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', 'out/sample.mp4'], check=True); print('out/sample.mp4')
