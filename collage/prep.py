"""Cuts the two hearts out of the user's scenes (ink outline -> silhouette) and lifts a clean paper texture."""
from kit import *
U, O = ROOT + '/build/collage/u/', ROOT + '/build/collage/assets/'
def sil(im, seed_box, thr, close):
    """everything enclosed by the dark ink contour, largest piece only"""
    x0, y0, x1, y1 = seed_box; g = im.max(2).astype('f4'); k = ((g < thr) * 255).astype('u1'); z = np.zeros_like(k); z[y0:y1, x0:x1] = k[y0:y1, x0:x1]
    z = cv2.morphologyEx(z, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))); z = ndi.binary_fill_holes(z > 0); z = ndi.binary_opening(z, iterations=3); l, n = ndi.label(z); s = ndi.sum(z, l, range(1, n + 1)); return ndi.binary_fill_holes(l == 1 + int(np.argmax(s)))
def out(im, m, name, k=2):
    ys, xs = np.where(m); p = 6; y0, y1, x0, x1 = ys.min() - p, ys.max() + p, max(0, xs.min() - p), xs.max() + p; y0 = max(0, y0); c = cv2.resize(im[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4).astype('f4'); c = np.clip(c * 1.6 - cv2.GaussianBlur(c, (0, 0), 1.6) * .6, 0, 255)
    a = cv2.resize(m[y0:y1, x0:x1].astype('f4'), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); a = np.clip((cv2.GaussianBlur(a, (0, 0), 2.2) - .42) * 5, 0, 1); cv2.imwrite(O + name, np.dstack([c, a * 255]).astype('u1')); print(name, c.shape, 'origin', x0, y0)
a = cv2.imread(U + '4.webp')[..., :3]; r = a[280:315, 225:270].astype('i4'); r[(r[..., 2] - r[..., 1]) > 45] = (190, 222, 240); a = a.copy(); a[280:315, 225:270] = r; out(a, sil(a, (8, 60, 720, 1262), 120, 9), 'heart_front.png')
b = cv2.imread(U + '3.webp')[..., :3]; B, G, R = [b[..., i].astype('i4') for i in range(3)]; red = ((R - G > 60) & (R - B > 60)).astype('u1') * 255; red[:, :250] = 0; red[:700] = 0; red = cv2.dilate(red, np.ones((15, 15), 'u1')) > 0
# the red marks are patched with the engraving next to them: septum from above, outer wall from along the wall
yy, xx = np.mgrid[:b.shape[0], :b.shape[1]]; ring = xx < 372; sy, sx = np.where(ring, yy - 112, yy - 28), np.where(ring, xx + 2, xx + 14); c = b.copy(); c[red] = b[sy, sx.clip(0, b.shape[1] - 1)][red]
c2 = c.astype('i4'); left = cv2.dilate(((c2[..., 2] - c2[..., 1] > 55) & (yy > 700) & (xx > 250)).astype('u1'), np.ones((5, 5), 'u1')); c = cv2.inpaint(c, left, 3, cv2.INPAINT_TELEA); c[np.hypot(xx - 724, yy - 925) < 214] = 255; mm = sil(c, (8, 110, 640, 1080), 120, 7); out(c, mm, 'heart_cut.png')
k = cv2.imread(U + '14.webp', -1)[60:470, 35:680]; k = cv2.resize(k, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(O + 'book.png', k)
p = a[1330:1660, 20:920].astype('f4'); p = p / cv2.GaussianBlur(p, (0, 0), 60) ; p = np.vstack([p, p[::-1]]); p = np.hstack([p, p[:, ::-1]]); np.save(O + 'paper.npy', p.mean(2).astype('f4'))
pv = []
for n in ('heart_front', 'heart_cut'): q = cv2.imread(O + n + '.png', -1); k = q[..., 3:] / 255.; i = (q[..., :3] * k + np.array((140, 110, 40)) * (1 - k)).astype('u1'); pv.append(cv2.resize(i, (int(i.shape[1] * 1000 / i.shape[0]), 1000), interpolation=cv2.INTER_AREA))
cv2.imwrite(ROOT + '/build/collage/prep.jpg', np.hstack(pv))
