"""Assets for 0:07-0:32: Galen, Ibn al-Nafis, magnifier with an open lens, pocket watch without its hand."""
from kit import *
U, O = ROOT + '/build/collage/u/', ROOT + '/build/collage/assets/'
def big(c, k): c = cv2.resize(c.astype('f4'), None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); return np.clip(c * 1.7 - cv2.GaussianBlur(c, (0, 0), k * .9) * .7, 0, 255)
def one(im, k, name):
    a = im[..., 3]; l, n = ndi.label(a > 120); s = ndi.sum(a > 120, l, range(1, n + 1)); m = ndi.binary_dilation(l == 1 + int(np.argmax(s)), iterations=2); a = (np.clip((a.astype('f4') - 40) / 170, 0, 1) * m); ys, xs = np.where(a > .1); q = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
    rgb = im[..., :3].copy(); bad = (a < .9).astype('u1'); i = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True); rgb = rgb[i[0], i[1]]
    c = big(rgb[q], k) if k != 1 else rgb[q]; A = cv2.resize(a[q].astype('f4'), c.shape[1::-1], interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + name, np.dstack([c, np.clip(A, 0, 1) * 255]).astype('u1')); print(name, c.shape, xs.min(), ys.min()); return xs.min(), ys.min()
R = lambda i: cv2.imread(f'{U}{i}.webp', -1)
if __name__ == '__main__':
    one(R(24), 1, 'galen.png'); one(R(13)[40:770, 515:1024], 2.4, 'nafis.png')
    x, y = one(R(14)[570:990, 440:980], 3, 'glass.png'); g = cv2.imread(O + 'glass.png', -1); cx, cy, r = (143 - x) * 3, (137 - y) * 3, 108 * 3; yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]; d = np.hypot(xx - cx, yy - cy); L = cv2.GaussianBlur(g[..., :3].mean(2).astype('f4'), (0, 0), 5); inn = np.clip(r - d, 0, 1); hi = np.clip((L - 222) / 22, 0, 1) * .55 * (yy < cy + .32 * r) * (d > .5 * r) * np.clip((r - d) / 20, 0, 1); rim = np.clip(1 - (r - d) / 26, 0, 1) * .35
    g[..., 3] = (g[..., 3] * (1 - inn) + 255 * inn * np.maximum(hi, rim)).astype('u1'); k = (rim > hi) * inn; g[..., :3] = (g[..., :3] * (1 - k[..., None] * .7)).astype('u1'); cv2.imwrite(O + 'glass.png', g); print('lens', cx, cy, r)
    w = R(15)[590:1300, 20:560, :3].astype('f4'); m = np.zeros(w.shape[:2], 'u1'); cv2.ellipse(m, (259, 438), (240, 247), 0, 0, 360, 255, -1, cv2.LINE_AA); lp = np.array([(30, 165), (45, 95), (95, 45), (160, 27), (225, 33), (278, 75), (296, 130), (285, 188), (268, 212), (268, 290), (178, 300), (172, 252), (110, 240), (55, 212)]) / 1.268; cv2.fillPoly(m, [np.round(spline(lp) * 16).astype('i4')], 255, cv2.LINE_AA, 4)
    c0 = (354 / 1.268, 541 / 1.268); yy, xx = np.mgrid[:w.shape[0], :w.shape[1]].astype('f4'); dx, dy = xx - c0[0], yy - c0[1]; u = (dx * .72 - dy * .69); v = dx * .69 + dy * .72; z = np.clip((26 - np.abs(v)) / 6, 0, 1) * np.clip((132 - u) / 8, 0, 1) * np.clip((u + 26) / 6, 0, 1); src = cv2.remap(w, c0[0] - dx * .55 - 30, c0[1] + np.abs(dy) * .45 + 40, cv2.INTER_CUBIC); z = z[..., None]; w = w * (1 - z) + cv2.GaussianBlur(src, (0, 0), .6) * z
    q = big(w, 2); cv2.imwrite(O + 'watch.png', np.dstack([q, cv2.resize(m, q.shape[1::-1], interpolation=cv2.INTER_CUBIC)]).astype('u1')); print('watch', q.shape, 'hub', c0[0] * 2, c0[1] * 2)
    o = []
    for n in ('galen', 'nafis', 'glass', 'watch'): i = cv2.imread(O + n + '.png', -1); a = i[..., 3:] / 255.; t = (i[..., :3] * a + np.array((140, 110, 40)) * (1 - a)).astype('u1'); o.append(cv2.resize(t, (int(t.shape[1] * 800 / t.shape[0]), 800), interpolation=cv2.INTER_AREA))
    cv2.imwrite(ROOT + '/build/collage/prep.jpg', np.hstack(o))
