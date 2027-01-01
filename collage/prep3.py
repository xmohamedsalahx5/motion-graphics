"""Cut-outs for 0:32 - end, traced from the user's scenes: grabCut inside a hand-drawn outline."""
from prep2 import *
def trace(i, poly, name, k=1.6, band=14, gc=True):
    im = R(i)[..., :3]; h, w = im.shape[:2]; m = np.zeros((h, w), 'u1')
    for q in poly if isinstance(poly[0][0], tuple) else [poly]: cv2.fillPoly(m, [np.array(q, 'i4')], 1)
    pad = lambda a, v: cv2.copyMakeBorder(a, 40, 40, 40, 40, cv2.BORDER_REPLICATE)
    if gc:
        M = pad(m, 0); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * band + 1,) * 2); s = np.full(M.shape, cv2.GC_BGD, 'u1'); s[cv2.dilate(M, e) > 0] = cv2.GC_PR_BGD; s[M > 0] = cv2.GC_PR_FGD; s[cv2.erode(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3 * band + 1,) * 2)) > 0] = cv2.GC_FGD
        cv2.grabCut(pad(im, 0), s, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); m = ((s == 1) | (s == 3)).astype('u1')[40:-40, 40:-40]
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), 'u1')), cv2.MORPH_CLOSE, np.ones((7, 7), 'u1')); l, n = ndi.label(m); s = ndi.sum(m, l, range(1, n + 1)); m = ndi.binary_fill_holes(l == 1 + int(np.argmax(s))); a = cv2.GaussianBlur(m.astype('f4'), (0, 0), 1.6); a = np.clip((a - .45) * 4, 0, 1)
    ys, xs = np.where(a > .1); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c = big(im[y0:y1, x0:x1], k); A = cv2.resize(a[y0:y1, x0:x1], c.shape[1::-1], interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + name, np.dstack([c, np.clip(A, 0, 1) * 255]).astype('u1')); print(name, c.shape, (x0, y0)); return name
if __name__ == '__main__':
    import concurrent.futures as cf
    J = [(9, [(0, 760), (70, 700), (160, 590), (110, 520), (75, 420), (75, 330), (110, 230), (190, 180), (330, 155), (470, 180), (555, 260), (565, 370), (530, 450), (540, 560), (552, 612), (600, 608), (645, 640), (640, 700), (700, 682), (905, 635), (915, 670), (860, 1080), (888, 1150), (870, 1250), (810, 1378), (700, 1290), (450, 1295), (460, 1335), (350, 1335), (200, 1265), (0, 1190)], 'look.png'),
         (18, [(0, 360), (0, 310), (60, 190), (170, 120), (330, 150), (415, 250), (420, 330), (385, 390), (375, 450), (330, 540), (320, 600), (430, 680), (470, 765), (590, 790), (690, 740), (715, 760), (590, 970), (560, 990), (640, 1090), (690, 1195), (540, 1200), (150, 1235), (0, 1230)], 'read.png'),
         (5, [(0, 870), (30, 780), (100, 560), (90, 500), (150, 440), (270, 415), (380, 440), (460, 520), (490, 640), (470, 760), (510, 900), (470, 950), (540, 1010), (608, 1120), (420, 1175), (240, 1245), (150, 1210), (0, 1180)], 'malp.png'),
         (16, [[(0, 335), (20, 320), (300, 268), (400, 284), (420, 240), (600, 195), (830, 158), (870, 200), (941, 350), (941, 860), (600, 930), (590, 950), (50, 1066), (0, 860)], [(800, 890), (860, 880), (941, 1080), (941, 1130), (900, 1145)]], 'manus.png'),
         (25, [(0, 365), (75, 360), (75, 345), (100, 345), (100, 292), (195, 290), (200, 275), (235, 217), (262, 250), (275, 210), (330, 150), (405, 120), (400, 95), (440, 70), (455, 25), (480, 20), (495, 65), (535, 95), (530, 125), (610, 155), (665, 215), (680, 250), (700, 217), (745, 285), (840, 292), (840, 345), (865, 350), (860, 365), (941, 362), (941, 955), (0, 955)], 'library.png')]
    with cf.ThreadPoolExecutor(4) as x: list(x.map(lambda j: trace(*j, band=9 if j[0] == 25 else 14), J))
    im = R(7)[..., :3][:, ::-1]; yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; d = np.hypot(xx - (940 - 465), yy - 625); q = im[270:980, 475 - 355:475 + 355]; a = np.clip(350 - d, 0, 1)[270:980, 120:830]; c = big(q, 1.7); cv2.imwrite(O + 'net.png', np.dstack([c, cv2.resize(a.astype('f4'), c.shape[1::-1]) * 255]).astype('u1'))
    one(R(12)[800:, :545], 2, 'lungs.png'); one(R(14)[480:1060, 60:440], 2, 'micro.png'); one(R(14)[20:545, 720:990], 2, 'scroll.png'); one(R(14)[1090:1510, :550], 1.6, 'books.png'); one(R(23), 1, 'back.png')
    o = []
    for n in ('look', 'read', 'malp', 'manus', 'library', 'net', 'lungs', 'micro', 'scroll', 'books', 'back'): i = cv2.imread(O + n + '.png', -1); a = i[..., 3:] / 255.; t = (i[..., :3] * a + np.array((60, 190, 90)) * (1 - a)).astype('u1'); o.append(cv2.resize(t, (int(t.shape[1] * 640 / t.shape[0]), 640), interpolation=cv2.INTER_AREA))
    r = [np.hstack(o[:5]), np.hstack(o[5:])]; w = max(x.shape[1] for x in r); cv2.imwrite(ROOT + '/build/collage/prep.jpg', np.vstack([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in r]))
