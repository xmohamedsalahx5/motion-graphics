"""Turn a screen recording of a scrolling page into one tall picture of that page."""
import cv2, numpy as np, sys
D = 'build/cap/'
def stitch(d, a, b, top, bot, x0, x1, out):
    F = [cv2.imread(f'{D}{d}/{i:04d}.jpg') for i in range(a, b)]; h, w = F[0].shape[:2]; y = 0; Y = [0]; g = lambda f: cv2.cvtColor(f[top:bot, x0:x1], cv2.COLOR_BGR2GRAY)
    for p, q in zip(F, F[1:]):
        P, Q = g(p), g(q); H = P.shape[0]; best = (1e9, 0)
        if np.abs(P.astype('f4') - Q).mean() > .6:
            T = P[H // 2 - 60:H // 2 + 60]; r = cv2.matchTemplate(Q, T, cv2.TM_CCOEFF_NORMED).ravel(); k = int(r.argmax()); y += (H // 2 - 60 - k) if r[k] > .8 else 0
            if r[k] <= .8: print('weak', r[k])
        Y.append(y)
    Y = np.array(Y) - min(Y); C = np.zeros((h + max(Y), w, 3), 'u1'); C[:] = F[0][-1, 5] if d == 'ga' else 255; C[Y[0]:Y[0] + h] = F[0]
    for f, v in zip(F, Y): C[v + top:v + bot] = f[top:bot]
    C[Y[-1] + bot:] = F[-1][bot:]; cv2.imwrite(D + out, C, [1, 95]); print(out, C.shape, 'scrolled', Y[-1])
stitch('ga', 44, 226, 130, 690, 30, 900, 'chat.jpg'); stitch('gp', 2, 120, 90, 700, 1100, 1880, 'pins.jpg')
c = cv2.imread(D + 'ga/0262.jpg')[76:170, 262:945]; cv2.imwrite(D + 'ask.png', c)
