"""Vertical opening of the making-of: the Claude home screen, one prompt, and the logo takes over.  reel_open.py still t.. | render"""
import live; from live import *; import re
VW, VH = live.VW, live.VH = 1080, 1920; DUR = 7.0
BG_, INK, ORG, SOFT, LINE = (250, 249, 245), (32, 31, 28), (217, 119, 87), (240, 237, 228), (222, 218, 206)
def contours(d):
    """straight-line SVG path -> closed outlines with evenly spaced points"""
    T = re.findall(r'[a-zA-Z]|-?(?:\d+\.\d*|\.\d+|\d+)', d); R, x, y, i, k = [], 0., 0., 0, ''
    while i < len(T):
        if T[i].isalpha(): k = T[i]; i += 1
        if k in 'zZ': x, y = R[-1][0]; continue
        rel = k.islower(); n = 1 if k in 'hHvV' else 6 if k in 'cC' else 2; v = [float(a) for a in T[i:i + n]][-2:]; i += n   # the one tiny curve becomes its chord
        if k in 'hH': x = v[0] + x * rel
        elif k in 'vV': y = v[0] + y * rel
        else: x, y = v[0] + x * rel, v[1] + y * rel
        if k in 'mM': R.append([]); k = 'l' if rel else 'L'
        R[-1].append((x, y))
    out = []
    for c in R: c = np.array(c + c[:1]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; q = np.unique(np.r_[np.linspace(0, s[-1], 700), s]); out.append(np.c_[np.interp(q, s, c[:, 0]), np.interp(q, s, c[:, 1])])
    return out
LOGO = [(c - 12) / 12 for c in contours(re.search(r' d="([^"]+)"', open(O + 'claude.svg').read()).group(1))]
def burst(c, x, y, r, t=0., grow=1., a=0., wob=0., k=ORG):
    """the logo itself; its rays breathe"""
    if r <= 0 or grow <= 0: return
    q = skia.Path()
    for C_ in LOGO:
        R = np.hypot(*C_.T); th = np.arctan2(C_[:, 1], C_[:, 0]); g = 1 + wob * np.sin(th * 3 + t * 9) * np.clip(R * 1.4 - .3, 0, 1); R2 = np.minimum(R * g, grow * 1.15 + 1e-4); q.addPoly([skia.Point(float(u), float(v)) for u, v in zip(x + r * R2 * np.cos(th + a), y + r * R2 * np.sin(th + a))], True)
    q.setFillType(skia.PathFillType.kEvenOdd if len(LOGO) > 1 else skia.PathFillType.kWinding); c.drawPath(q, PT(k))
TXT = 'عايز فيديو كولاج عن ابن النفيس'; HI, NO, BACK = word('هنعمل إيه النهارده؟', 112, INK), word('ماخلصتش', 300, BG_), word('نرجع للأول', 120, BG_)
T1, T2, PR = 1.30, 2.45, 3.12
def line(c, x0, y0, x1, y1, w=6, k=INK, a=1.): c.drawLine(x0, y0, x1, y1, PT(k, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap))
def im(c, i, x, y, s=1., a=1., r=0.): c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); c.drawImage(i, -i.width() / 2, -i.height() / 2, LIN, skia.Paint(Alphaf=max(0., min(1., a)))); c.restore()
def ui(c, t):
    s = ramp(t, PR + .06, PR + .5); sd = eio(s); gone = ei(ramp(t, PR + .05, PR + .3), 2)
    u = eo(ramp(t, .7, 1.1)); c.save(); c.translate(0, -160 * (1 - u))                                     # top bar
    for i in (0, 1, 2): line(c, 940 + 14 * (i == 2), 236 + i * 20, 1000, 236 + i * 20, 6)
    c.drawCircle(108, 256, 38, PT(SOFT)); put_ar(c, 'ن', 108, 268, 40, INK, 'c'); put_ar(c, 'كلود', 540, 274, 52, INK, 'c', DISPLAY); c.restore()
    u = back(ramp(t, .78, 1.12), 1.3)
    if u > 0 and gone < 1: im(c, HI, 540, 800 - 90 * gone + 60 * (1 - u), .9 + .1 * u, min(1, u) * (1 - gone))
    # the message box, then the same box waiting at the bottom
    u = back(ramp(t, .84, 1.24), 1.1); by = 930 + 1100 * (1 - u) + 560 * sd; c.drawRRect(rr(940, 320, 56, 70, by + 12), PT((90, 70, 40), .16, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))); c.drawRRect(rr(940, 320, 56, 70, by), PT((255, 255, 255))); c.drawRRect(rr(940, 320, 56, 70, by), PT(LINE, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=3))
    n = int(len(TXT) * ramp(t, T1, T2) + .01); cx = 950
    if t < PR + .06:
        if n: cx = 950 - put_ar(c, TXT[:n].rstrip(), 950, by + 118, 62, INK) - 12
        elif t < T1: put_ar(c, 'اكتب لكلود', 930, by + 118, 62, (150, 146, 134))
    else: put_ar(c, 'اكتب لكلود', 950, by + 118, 62, (150, 146, 134))
    if (T1 - .25 < t < PR) and (t % .5 < .28 or T1 < t < T2): c.drawRRect(rr(6, 84, 3, cx - 6, by + 56), PT(ORG))
    line(c, 922, by + 246, 958, by + 246); line(c, 940, by + 228, 940, by + 264)
    on = es(ramp(t, T1, T1 + .2)) * (1 - s); dn = es(ramp(t, PR - .07, PR)) * (1 - ramp(t, PR + .03, PR + .14)); c.save(); c.translate(146, by + 244); c.scale(1 - .16 * dn, 1 - .16 * dn); c.drawRRect(rr(104, 104, 32, -52, -52), PT(tuple(238 + (a - 238) * on if on < 1 else a for a in ORG))); line(c, 0, 22, 0, -20, 8, BG_); line(c, -18, -4, 0, -22, 8, BG_); line(c, 18, -4, 0, -22, 8, BG_); c.restore()
    for i, (w, x, wd) in enumerate((('كتابة', 850, 210), ('تعلم', 625, 190), ('كود', 420, 170), ('صور', 232, 170))):
        u = back(ramp(t, 1.0 + .06 * i, 1.28 + .06 * i), 1.6)
        if u > 0 and gone < 1: c.save(); c.translate(x, 1340 + 70 * gone); c.scale(u, u); c.drawRRect(rr(wd, 92, 46, -wd / 2, -46), PT((255, 255, 255), 1 - gone)); c.drawRRect(rr(wd, 92, 46, -wd / 2, -46), PT(LINE, 1 - gone, Style=skia.Paint.kStroke_Style, StrokeWidth=3)); put_ar(c, w, 0, 14, 44, INK, 'c') if gone < .5 else None; c.restore()
    if t > PR + .06: k = back(s, 1.3); y = 930 + (430 - 930) * k; c.drawRRect(rr(880, 170, 50, 130, y), PT(SOFT)); put_ar(c, TXT, 965, y + 106, 58, INK)
    return by
def draw(c, t):
    bg(c, BG_, (240, 236, 224)); fill = ramp(t, 4.62, 5.1)
    # camera: follows the writing, runs to the button, pulls out
    z1 = eio(ramp(t, 1.15, 1.6)); z2 = eio(ramp(t, 2.45, 2.92)); z3 = eio(ramp(t, PR + .04, PR + .55)); Z = 1 + .55 * z1 + .35 * z2 - .9 * z3 + .05 * ramp(t, 3.6, 4.7); fx = 540 + 150 * z1 - 300 * eio(ramp(t, 1.5, 2.6)) * (1 - .0) - 60 * z2; fx += (540 - fx) * z3; fy = 960 + 90 * z1 + 60 * z2; fy += (960 - fy) * z3; r = -3.5 * z1 + 6 * z2 - 2.5 * z3
    c.save(); c.translate(540, 960 + 6 * math.sin(t * 2)); c.rotate(r); c.scale(Z, Z); c.translate(-fx, -fy); by = ui(c, t) if t > .6 else None
    # the logo: born, settles over the greeting, thinks, then explodes
    b = eio(ramp(t, .55, .95)); m = eio(ramp(t, PR + .12, PR + .6)); x, y, R = 540, 960 + (600 - 960) * b, 300 + (88 - 300) * b; x += (880 - x) * m; y += (760 - y) * m; R += (74 - R) * m; th = ramp(t, PR + .5, PR + .7)
    if fill <= 0: burst(c, x, y, R * (1 + .08 * math.sin(t * 7) * (1 - b) + .14 * th * math.sin(t * 11)) * (1 - .45 * es(ramp(t, 4.42, 4.62))), t, back(ramp(t, .04, .5), 1.2), -2.2 * (1 - eo(ramp(t, 0, .9))) + 1.6 * max(0, t - PR - .2), .05 + .10 * th)
    a = es(ramp(t, PR + .6, PR + .8)) * (1 - ramp(t, 4.4, 4.55))
    if a > 0: c.saveLayerAlpha(None, int(255 * a)); put_ar(c, 'بيفكر' + '.' * (1 + int(t * 5) % 3), 770, 780, 62, (120, 114, 100)); c.restore()
    c.restore(); dn = es(ramp(t, PR - .07, PR)) * (1 - ramp(t, PR + .03, PR + .14))
    if 2.5 < t < PR + .6: h = eio(ramp(t, 2.5, 3.0)); o = ei(ramp(t, PR + .15, PR + .5), 2); q = (146 - fx, 1174 - fy); rr_ = math.radians(r); bx = 540 + Z * (q[0] * math.cos(rr_) - q[1] * math.sin(rr_)); byy = 960 + Z * (q[0] * math.sin(rr_) + q[1] * math.cos(rr_)); bx, byy = (bx, byy) if t < PR + .05 else HOLD; hand(c, 1150 + (bx + 20 - 1150) * h + 300 * o, 2000 + (byy + 20 - 2000) * h + 900 * o - 160 * math.sin(math.pi * h), dn, 3.4); ring(c, bx, byy, ramp(t, PR, PR + .5), ORG, 480)
    if fill > 0:
        R = 45 * math.exp(5.4 * ei(fill, 1.5)); k = ei(fill, 1.5); x, y = 880 + (540 - 880) * k, 760 + (900 - 760) * k; burst(c, x, y, R, t, 1.2, 1.9 + 2.4 * fill, .06)
        if fill > .55: c.drawCircle(x, y, 1500 * ei(ramp(fill, .55, 1), 1.6), PT(ORG))
    if t > 5.0:
        burst(c, 540, 900, 1250 + 40 * (t - 5), t, 1.2, .35 * (t - 5), .07, (203, 102, 70)); u = ramp(t, 5.08, 5.2); k = 3.2 - 2.2 * eo(u, 2); sh = math.exp(-max(0, t - 5.2) * 13) * math.sin(max(0, t - 5.2) * 80); c.save(); c.translate(12 * sh, 9 * sh)
        if u > 0: w = NO.width(); im(c, NO, 540, 800, min(1., 960 / w) * k * (1 + .03 * (t - 5.2) + .04 * abs(sh)), u * 2, -4)
        u = back(ramp(t, 5.72, 6.0), 1.8)
        if u > 0: im(c, BACK, 540 + 10 * math.sin(t * 5), 1090, u, 1, -4)
        c.restore()
        u = eo(ramp(t, 6.0, 6.5)); 
        for i in range(3): e = ramp(t, 6.0 + i * .09, 6.25 + i * .09); d = (t * 2.2 - i * .33) % 1; x = 640 - i * 100 - 26 * es(d); q = skia.Path(); q.addPoly([skia.Point(x + 40, 1240), skia.Point(x - 40, 1295), skia.Point(x + 40, 1350)], True); c.drawPath(q, PT(BG_, e * (.45 + .55 * (1 - d))))
def _hold():
    fx = 540 + 150 - 300 - 60; fy = 960 + 150; r = math.radians(2.5); q = (146 - fx, 1174 - fy); return 540 + 1.9 * (q[0] * math.cos(r) - q[1] * math.sin(r)), 960 + 1.9 * (q[0] * math.sin(r) + q[1] * math.cos(r))
HOLD = _hold()
def frame(t, n=10):
    acc = np.zeros((VH, VW, 3), 'f4')
    for k in range(n): s = skia.Surface(VW, VH); draw(s.getCanvas(), min(DUR - .001, t + k / n * .5 / FPS)); acc += s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    return np.clip(acc / n + np.random.default_rng(int(t * FPS)).normal(0, 1.4, (VH, VW, 1)), 0, 255).astype('u1')
def sound():
    import sound as S; C = S.cue
    C(.04, S.air(.6), -16); C(.1, S.glass(880), -20); C(.3, S.glass(1320), -22); C(.9, S.thud(), -17)
    for i in range(4): C(1.02 + .06 * i, S.pop(480 + 60 * i), -22, .4 - .25 * i)
    for k in range(len(TXT)): C(T1 + k * (T2 - T1) / len(TXT), S.click(1050 + 140 * (k % 3)), -20, .15)
    C(2.45, S.air(.55), -15); C(PR, S.click(1500), -9); C(PR, S.thud(), -10); C(PR + .1, S.air(.5), -13)
    for i in range(6): C(3.75 + i * .15, S.marimba((523, 659, 784)[i % 3]), -23, .3)
    C(4.35, S.air(.85, peak=.85), -9); C(5.16, S.thud(), -4); C(5.16, S.air(.4, peak=.05), -12); C(5.78, S.thud(), -12); C(5.78, S.pop(300), -14)
    for i in range(7): C(6.05 + i * .12, S.click(700 + 60 * i), -17, -.3)
    C(6.1, S.air(.9, 900, 7000, .9), -14); S.mix(O + 'reel_open.wav', DUR)
if __name__ == '__main__':
    gc.freeze(); N = 4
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
        T = [float(v) for v in sys.argv[2:]]; par(lambda j: np.save(f'{O}st/o{j}.npy', cv2.resize(frame(T[j], 4), (405, 720), interpolation=cv2.INTER_AREA)), list(range(len(T)))); r = [np.load(f'{O}st/o{j}.npy') for j in range(len(T))]; r += [r[0] * 0] * (-len(r) % 7); cv2.imwrite(O + 'open.jpg', np.vstack([np.hstack(r[i:i + 7]) for i in range(0, len(r), 7)])[..., ::-1], [1, 92])
    else:
        os.makedirs(O + 'open', exist_ok=True); par(lambda i: cv2.imwrite(f'{O}open/{i:04d}.jpg', frame(i / FPS)[..., ::-1], [1, 97]), list(range(int(DUR * FPS)))); sound()
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', O + 'open/%04d.jpg', '-i', O + 'reel_open.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', O + 'reel_open_v1.mp4'], check=True)
