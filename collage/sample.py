"""First 7.4 s of the Ibn al-Nafis collage.  sample.py render | still t t t | sheet"""
from kit import *
import math, subprocess
FPS, DUR, O = 24, 7.4, ROOT + '/build/collage/'
CREAM, BLUE, RED, MUST = (240, 222, 190), (47, 98, 128), (176, 28, 30), (214, 152, 38)
rgba = lambda f: cv2.cvtColor(cv2.imread(O + 'assets/' + f, -1), cv2.COLOR_BGRA2RGBA)
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
eo = lambda u, p=3: 1 - (1 - u) ** p
ei = lambda u, p=3: u ** p
es = lambda u: u * u * (3 - 2 * u)
def back(u, s=1.9): u -= 1; return u * u * ((s + 1) * u + s) + 1
def rnd(*k): return np.random.default_rng(abs(hash(k)) % 2**32)
SO = skia.SamplingOptions(skia.CubicResampler.Mitchell())
F_raw = rgba('heart_front.png'); FH = sk(cut(F_raw, 24, 7, 1)); CH = sk(cut(rgba('heart_cut.png'), 20, 7, 2)); BOOK = sk(cut(rgba('book.png'), 12, 6, 3))
BG = [sk(torn(2300, 3300, CREAM, s, sides='')) for s in (1, 9)]
S_red, S_must, S_blue, S_b2, S_m2 = sk(torn(1500, 860, RED, 21, 8, 12)), sk(torn(900, 560, MUST, 22, 8, 12)), sk(torn(1500, 620, BLUE, 23, 8, 12)), sk(torn(760, 1500, BLUE, 24, 8, 12)), sk(torn(900, 900, MUST, 25, 8, 12))
def sheet(): p = Page.__new__(Page); p.w, p.h = W, H; p.sf = skia.Surface(W, H); p.c = p.sf.getCanvas(); return p
def strip_im(t, size, bg=WHITE, c=INK, seed=3, holes=()):
    w = Word(t, DISPLAY, size, 700 if DISPLAY.endswith('MarkaziText.ttf') else None); b = w.path().computeTightBounds(); im = torn(int(b.width() + size * .8), int(b.height() + size * .62), bg, seed, edge=6, rough=6); h, wd = im.shape[:2]
    sf = skia.Surface(wd, h); k = sf.getCanvas(); k.clear(0); k.drawImage(sk(im), 0, 0); k.translate(wd / 2 - b.centerX(), h / 2 - b.centerY()); k.drawPath(w.path(), skia.Paint(AntiAlias=True, Color=col(c))); return sf.makeImageSnapshot()
T1, T2, T3, T4, T5 = strip_im('لمدة قرون', 190, seed=31), strip_im('قلبك', 190, seed=32), strip_im('مخرّم', 250, RED, WHITE, 33), strip_im('فتحات', 210, seed=34), strip_im('دقيقة', 210, MUST, INK, 35)
GRAIN = [skia.Image.fromarray(np.dstack([np.full((H, W, 3), 128, 'u1') + (noise(H, W, 1.6, 90 + i)[..., None] * 34).astype('i2').astype('u1'), np.full((H, W), 255, 'u1')]).copy(order='C'), colorType=skia.kRGBA_8888_ColorType) for i in range(4)]
def pair(a, b, over=22, mx=1000):
    k = min(1, mx / (a.width() + b.width() - 80 - over)); tot = (a.width() + b.width() - 80 - over) * k; r = W / 2 + tot / 2; return k, r - (a.width() / 2 - 40) * k, W / 2 - tot / 2 + (b.width() / 2 - 40) * k
# ---- heart one: everything lives in the heart's own space
HC, HS = (520, 700), .455
HOLES = [(165, -95, 25, 3.10), (-35, -20, 21, 3.20), (-165, 110, 27, 3.30), (120, 130, 22, 3.42), (-10, 235, 43, 3.54)]
CH_IM = []
for i, (x, y, r, _) in enumerate(HOLES):
    cx, cy, R = int(x / HS + F_raw.shape[1] / 2), int(y / HS + F_raw.shape[0] / 2), int(r / HS); q = F_raw[cy - R:cy + R, cx - R:cx + R].copy(); yy, xx = np.mgrid[:2 * R, :2 * R] - R; q[..., 3] = np.clip(R - 2 - np.hypot(xx, yy), 0, 1) * 255; CH_IM.append(sk(cut(q, 5, 2, 40 + i, 12)))
def beat(t):
    k = 0
    for b in BEATS:
        for d, a in ((0, 1.), (.25, .6)):
            u = t - b - d
            if 0 <= u < .5: k += a * math.exp(-u * 9) * min(1, u * 24 + .5)
    return k
BEATS = (.0, .92, 1.84, 2.72, 3.9)
def seg(p, A, B, s, L=200, w=13, sag=14, z=1., nd=True):
    """one visible stitch A->B.  s = how far the needle's tip has gone from A; it sinks at B and the thread follows its eye"""
    d = math.dist(A, B); ux, uy = (B[0] - A[0]) / d, (B[1] - A[1]) / d; c = p.c
    if s <= 0: return
    c.save(); R = 4000; q = skia.Path(); nx, ny = -uy, ux; q.moveTo(A[0] + nx * R, A[1] + ny * R); q.lineTo(B[0] + nx * R, B[1] + ny * R); q.lineTo(B[0] - nx * R, B[1] - ny * R); q.lineTo(A[0] - nx * R, A[1] - ny * R); q.close(); c.clipPath(q, True); e = min(d, s - L * .9)
    if e > 2:
        k = sag * (1 - .6 * ramp(s, d, d + L)) * e / d; p.thread([(A[0] + ux * e * f + nx * k * math.sin(f * math.pi) - 0, A[1] + uy * e * f + ny * k * math.sin(f * math.pi) + k * .5 * math.sin(f * math.pi)) for f in (0, .25, .5, .75, 1)], w, lift=6)
    if nd and s < d + L: p.needle(A[0] + ux * s, A[1] + uy * s, math.degrees(math.atan2(uy, ux)), L, 15, 10)
    c.restore()
def pose(d):
    j = rnd('pose', int(d * 12)); J = lambda a: float(j.uniform(-a, a)); q = sum(math.exp(-(d - h[3]) * 11) for h in HOLES if d >= h[3]); b = beat(d); return HC[0] + J(.7) + q * J(5), HC[1] + J(.7) + q * 5, -2.2 + 1.2 * math.sin(d * 1.7) + J(.1) + q * J(1.1), 1 + .042 * b, 1 + .03 * b, b
def portal(d): X, Y, r, kx, ky, _ = pose(d); a = math.radians(r); x, y = HOLES[4][0] * kx, HOLES[4][1] * ky; return X + x * math.cos(a) - y * math.sin(a), Y + x * math.sin(a) + y * math.cos(a)
def scene1(p, t, d, cam):
    """t smooth (camera), d on twelves (paper)"""
    c = p.c; z, fx, fy = cam; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy); c.drawImage(BG[0], -610, -690, SO); lf = 1 / max(1, z / 2)
    j = rnd('s1', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a))
    u = back(ramp(d, .10, .55), 1.1); p.put(S_red, 560 - (1 - u) * 1500, 700, 1, -17 + (1 - u) * 14 + J(.12), 9 * lf)
    u = back(ramp(d, .5, .95), 1.2); p.put(S_must, 980 + (1 - u) * 900, 1130, 1, -9 - (1 - u) * 18 + J(.12), 10 * lf)
    u = back(ramp(d, 1.22, 1.62), 1.3)
    if d >= 1.2: p.put(BOOK, 250 - (1 - u) * 800, 1010 + (1 - u) * 300, .62, -13 - (1 - u) * 24 + J(.15), 16 * lf)
    X, Y, rt, kx, ky, b = pose(d); c.save(); c.translate(X, Y); c.rotate(rt); c.scale(kx, ky)
    p.put(FH, 0, 0, HS, 0, (20 + 10 * b) * lf)
    for i, (x, y, r, h) in enumerate(HOLES):
        if d >= h: p.hole(x, y, r, (26, 8, 9))
    A = [(HOLES[i][0], HOLES[i][1]) for i in range(5)]; s0 = lambda a, b: es(ramp(d, a, b))
    # needle hangs in the air waiting, then sews hole to hole
    st = (760, -520); dd = math.dist(st, A[0]); wait = dd * .76 * eo(ramp(d, 1.75, 2.35)) + 9 * math.sin(d * 8) * ramp(d, 2.3, 2.6); s = wait if d < 3.62 else wait + (dd + 210 - wait) * ei(ramp(d, 3.62, 3.88), 1.4); seg(p, st, A[0], s, sag=30)
    seg(p, A[1], A[2], (math.dist(A[1], A[2]) + 210) * ramp(d, 3.86, 4.16), 180, sag=8); seg(p, A[3], A[4], (math.dist(A[3], A[4]) + 210) * ramp(d, 4.14, 4.46), 180, sag=8)
    c.restore()
    for i, (x, y, r, h) in enumerate(HOLES):       # the punched discs fly at the lens and fall
        u = d - h
        if 0 <= u < 1.1: q = rnd('chad', i); vx, vy = q.uniform(-420, 420), q.uniform(-900, -520); p.put(CH_IM[i], HC[0] + x + vx * u, HC[1] + y + vy * u + 2300 * u * u, HS * (1 + u * 1.5), u * q.uniform(-700, 700), 14 + 60 * u)
    c.restore()
def slap(p, im, x, y, rot, d, t0, t1=99, seed=0, sc=1.):
    """a strip slapped on the table, later ripped away"""
    if d < t0 or d >= t1 + .3: return
    u = d - t0; k = [1.35, 1.1, .965, 1.0][min(3, int(u * 12 + .01))]; j = rnd('t', seed, int(d * 6)); o = ei(ramp(d, t1, t1 + .3), 2); p.put(im, x - o * 1300, y + o * 120, k * sc, rot + [5, 2, -.7, 0][min(3, int(u * 12 + .01))] - o * 16 + j.uniform(-.25, .25), 12 + 70 * (k > 1.05) * (k - 1) * 4 + 30 * o)
# ---- heart two: the cut
CC, CS = (540, 690), .6
SL, SR, SY = CC[0] + (586 - 638) * CS - 2, CC[0] + (676 - 638) * CS + 3, [CC[1] + y * CS for y in (175, 275, 375, 475, 570)]
PILL = [sk(cut(np.dstack([np.full((84, 150), v, 'u1') for v in (26, 18, 17)] + [mask((84, 150), [[(5, 42), (28, 12), (75, 4), (124, 13), (145, 44), (120, 72), (72, 80), (26, 70)]])]), 4, 2, 60 + i, 12)) for i in range(5)]
def scene2(p, t, d, cam):
    c = p.c; z, fx, fy = cam; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy); c.drawImage(BG[1], -610, -690, SO); j = rnd('s2', int(d * 12)); J = lambda a=1.: float(j.uniform(-a, a))
    u = back(ramp(d, 4.62, 5.1), 1.2); p.put(S_b2, 120 - (1 - u) * 900, 640, 1, 7 - (1 - u) * 20 + J(.12), 10); u = back(ramp(d, 4.72, 5.2), 1.2); p.put(S_m2, 960 + (1 - u) * 900, 900, 1, -12 + (1 - u) * 20 + J(.12), 10)
    b = beat(d - 1.3) * .5 + beat(d - .2) * 0; c.save(); c.translate(CC[0] + J(.7), CC[1] + J(.7)); c.rotate(.8 * math.sin(d * 1.6) + J(.08)); c.scale(1 + .02 * b, 1 + .015 * b); c.translate(-CC[0], -CC[1]); p.put(CH, CC[0], CC[1], CS, 0, 20)
    n = 0
    for i, k in enumerate((2, 1, 3, 0, 4)):        # black paper "holes" stuck on the wall
        t0 = 5.58 + i * .1
        if d >= t0 - .01: u = min(3, int((d - t0) * 12 + .01)); p.put(PILL[k], (SL + SR) / 2, SY[k], (.62, .5, .45, .47)[u] * 1.04, (14, 5, -2, 0)[u] + (k - 2) * 1.2, (36, 16, 3, 4)[u])
    y = SY[2]; s = 1150 * es(ramp(d, 6.15, 7.15)); A, B = (CC[0] - 640, y + 120), (SL + 8, y)
    seg(p, A, B, s, 210, 13, 46); C2 = (SR - 8, y); D = (CC[0] + 900, y - 330); seg(p, C2, D, s - math.dist(A, B) - 60, 210, 13, 10)
    c.restore(); c.restore()
def cams(t):
    a = eo(ramp(t, 0, 1.3), 3); z = 1.62 + (1 - 1.62) * a + .13 * es(ramp(t, .9, 4.3)) ; fx, fy = 520 + 20 * a + 14 * math.sin(t * .9), 640 + 320 * a - 60 * es(ramp(t, 1.1, 3.4)); k = sum(math.exp(-(t - h[3]) * 14) * math.sin((t - h[3]) * 90) for h in HOLES if t >= h[3]); fx += 5 * k; fy += 7 * k
    g = ramp(t, 4.30, 5.06); hx, hy = portal(4.5); m = es(ramp(t, 4.25, 4.72)); return z * math.exp(3.5 * ei(g, 1.7)), fx + (hx - fx) * m, fy + (hy - fy) * m
def cams2(t): g = eo(ramp(t, 4.45, 5.5), 3); k = ramp(t, 5.0, 7.4); return .62 + .40 * g + .17 * es(k), 540 + 10 * math.sin(t), 960 - 70 * es(k)
def frame(t):
    p = sheet(); c = p.c; d = math.floor(t * 12 + 1e-6) / 12; cam = cams(t); g = ramp(t, 4.30, 5.06)
    if g < 1: scene1(p, t, d, cam)
    if g > 0:
        hx, hy = portal(d); z, fx, fy = cam; X, Y = W / 2 + (hx - fx) * z, H / 2 + (hy - fy) * z; r = (HOLES[4][2] - 1) * z
        if g < 1: q = skia.Path(); a = np.linspace(0, 2 * np.pi, 300, endpoint=False)[:]; w = 1 + .018 * np.sin(a * 5 + 1) + .012 * np.sin(a * 11); [(q.moveTo if i == 0 else q.lineTo)(X + r * w[i] * math.cos(a[i]), Y + r * w[i] * math.sin(a[i])) for i in range(300)]; q.close(); c.save(); c.clipPath(q, True); c.translate((X - W / 2) * .8, (Y - H / 2) * .8)
        scene2(p, t, d, cams2(t))
        if g < 1: c.restore(); c.drawPath(q, skia.Paint(AntiAlias=True, Color=col((20, 6, 6), (1 - ramp(g, .05, .6)) * .92))); c.save(); c.clipPath(q, True); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * .5, Color=col((18, 6, 6), .7 * (1 - g * .6)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .13))); c.restore(); c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=min(26, 3 + z * .9), Color=col((247, 242, 230))))
    dr = 6 * math.sin(t * 1.3); out = ei(ramp(t, 4.28, 4.62), 2)
    k, xr, xl = pair(T2, T3); c.save(); c.translate(0, out * 900); slap(p, T1, 540 + dr, 1390, -2, d, .74, 2.32, 1); slap(p, T2, xr + dr, 1385, 2.5, d, 2.48, seed=2, sc=k); slap(p, T3, xl + dr, 1415, -3, d, 3.12, seed=3, sc=k); c.restore()
    k, xr, xl = pair(T4, T5); slap(p, T4, xr + dr, 1395, 2, d, 5.54, seed=4, sc=k); slap(p, T5, xl + dr, 1425, -2.5, d, 6.04, seed=5, sc=k)
    c.drawImage(GRAIN[int(t * 12) % 4], 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.4)); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .45), 1250, [0, 0, col((60, 30, 10), .17)], [0, .55, 1]))); return p.arr()
def sound():
    import sound as S, soundfile as sf; from scipy import signal
    v, sr = sf.read('/root/.claude/uploads/65260f2b-8ba9-531e-bb04-fbbf487b9b52/52b982a5-4_-______________-___________.wav'); v = v.mean(1)[:int(DUR * sr)]; v[-1400:] *= np.linspace(1, 0, 1400); S.cue(0, v, -3)
    paper = lambda d=.28: S.bp(S.nz(d), 1200, 9000) * np.abs(S.bp(S.nz(d), 20, 90)) * np.linspace(1, 0, int(d * S.SR)) ** 1.2; tap = lambda: S.thud()[:12000] * .6 + S.bp(S.nz(.25), 900, 6000) * np.exp(-S.T(.25) / .018) * .5
    zip_ = lambda d: S.bp(S.nz(d), 2500, 8000) * np.sin(np.pi * np.linspace(0, 1, int(d * S.SR))) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 70 * S.T(d)))
    for b in BEATS[:4]: S.cue(b, S.thud(), -15); S.cue(b + .25, S.thud(), -19)
    for t, d, db, pn in ((.08, .5, -24, -.5), (.48, .45, -26, .5), (1.2, .4, -23, -.4), (2.3, .35, -22, -.3), (4.6, .5, -24, -.4), (4.72, .5, -25, .4)): S.cue(t, paper(d), db, pn)
    for t in (.74, 2.48, 3.12, 5.54, 6.04): S.cue(t, tap(), -16)
    for i, h in enumerate(HOLES): S.cue(h[3], tap(), -13 + (i == 4) * 2, h[0] / 300); S.cue(h[3], S.wood(330 - 22 * i), -19, h[0] / 300)
    S.cue(1.7, S.air(.5), -25, .5); S.cue(3.62, zip_(.3), -22, .3); S.cue(3.9, zip_(.28), -22, -.2); S.cue(4.16, zip_(.3), -22, .1); S.cue(4.35, S.air(.95, 200, 3500, .7), -17)
    for i in range(5): S.cue(5.58 + i * .1, S.click(620 + 60 * i), -20, 0)
    S.cue(6.15, zip_(1.1), -25, -.2); S.mix(O + 's7.wav', DUR)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still':
        r = [cv2.resize(frame(float(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]; n = 6; r += [r[0] * 0] * (-len(r) % n); cv2.imwrite(O + 's7_sheet.jpg', np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])[..., ::-1])
    elif m == 'part':
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, round(DUR * FPS), b): cv2.imwrite(f'{O}s7/{i:04d}.png', frame(i / FPS)[..., ::-1])
    else:
        os.makedirs(O + 's7', exist_ok=True); n = os.cpu_count(); ps = [subprocess.Popen([sys.executable, __file__, 'part', str(i), str(n)], env={**os.environ, 'PYTHONHASHSEED': '0'}) for i in range(n)]; assert not any(q.wait() for q in ps); sound()
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', O + 's7/%04d.png', '-i', O + 's7.wav', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', O + 'sample_v1.mp4'], check=True)
