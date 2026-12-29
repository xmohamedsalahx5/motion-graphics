"""board.py [N ...] -> build/board/NN.png: storyboard frames = a 3D set from world.py + the words. Only two words in the film carry a kashida."""
import os, sys; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'engine'); from stage import *
c = S.getCanvas(); GREEN, CREAM, RED, YELL, INK_ = map(hx, ('0E4A38', 'FFF3DC', 'E03A1B', 'FFC928', '1B1718')); H, G = SERIFK, TB
def w(text, size, x, y, col, al='c', f=H, k=0, fit=940, dry=0):   # one line; x is its right end, left end or middle; it shrinks until it fits
    while True:
        W = [word(t, f, size) for t in text.split()]; d = [k if q.tat is not None else 0 for q in W]; L = sum(q.w(e) for q, e in zip(W, d)) + size * .24 * (len(W) - 1)
        if L <= fit: break
        size -= 3
    if dry: return min(y + q.path(e).computeTightBounds().top() for q, e in zip(W, d))
    X = x if al == 'r' else x + L if al == 'l' else x + L / 2
    for q, e in zip(W, d): c.save(); c.translate(X, y); c.drawPath(q.path(e), P(col)); c.restore(); X -= q.w(e) + size * .24
F = {1: (GREEN, [('تخيّل إن عندك', 84, 540, 300, 'c', G), ('فكرة رهيبة', 230, 540, 530)]),
 2: (GREEN, [('بس ما تعرف', 78, 560, 300, 'r', G), ('كيف', 230, 560, 510, 'r'), ('تنفّذها !', 170, 560, 740, 'r', H, 0, 490)]),
 3: (GREEN, [('تحتاج', 260, 540, 440)]), 4: (GREEN, [('ولا', 280, 540, 440)]), 5: (GREEN, [('ولا فريق', 100, 540, 310, 'c', G), ('إبداعي كامل ؟', 210, 540, 520)]),
 6: (RED, [('وش لو قلت لك', 84, 540, 300, 'c', G), ('إن كل هذا', 240, 540, 530)]), 7: (RED, [('يبدأ', 100, 540, 780, 'c', G), ('بمحادثة ؟', 220, 540, 1010, 'c', H, 0, 780)]),
 8: (GREEN, [('مع', 84, 540, 250, 'c', G), ('شات جي بي تي', 200, 540, 440)]), 9: (GREEN, [('تقدر تطوّر', 100, 1000, 330, 'r', G), ('فكرتك', 300, 1000, 600, 'r')]),
 10: (CREAM, [('وتكتب', 90, 540, 270, 'c', G), ('السكربت', 260, 540, 480)]), 11: (GREEN, [('ومع', 84, 1000, 260, 'r', G), ('كلود', 215, 1000, 455, 'r')]),
 12: (RED, [('تحوّل أفكارك', 90, 540, 270, 'c', G), ('لتصاميم', 260, 540, 480)]), 13: (CREAM, [('وحركـة', 330, 540, 560, 'c', H, 190)]), 14: (GREEN, [('وإبداع !', 280, 540, 360)]),
 15: (YELL, [('بس تدري وش', 84, 540, 420, 'c', G), ('السر ؟', 340, 540, 690)]), 16: (GREEN, [('خيالك', 270, 540, 315)]), 17: (RED, [('وذوقك', 340, 540, 580)]),
 18: (CREAM, [('وطريقتك في توجيه', 92, 540, 330, 'c', G), ('هالأدوات', 280, 540, 580)]), 19: (CREAM, [('الفيديو اللي', 84, 540, 260, 'c', G), ('قاعد تشوفه الحين', 190, 540, 440)]),
 20: (GREEN, [('سوّيته باستخدام', 84, 540, 240, 'c', G), ('كلود', 205, 540, 445)]), 21: (CREAM, [('وخبرتي فيه ؟', 220, 540, 780)]), 22: (YELL, [('ثلاث ساعات بس !', 210, 540, 370)]),
 23: (GREEN, [('الحين أبي أعرف', 88, 540, 300, 'c', G), ('رأيك', 320, 540, 560)]),
 24: (GREEN, [('علّمني', 100, 540, 290, 'c', G), ('بالكومنتات', 240, 540, 510)]), 25: (YELL, [('وإذا تبي الـ', 90, 540, 280, 'c', G), ('Skill', 330, 540, 560)]),
 26: (GREEN, [('اكتب كلمة', 250, 540, 440), ('بالكومنتات', 100, 540, 610, 'c', G)]), 27: (GREEN, [('وبأرسلها', 90, 540, 240, 'c', G), ('لـك !', 215, 540, 465, 'c', H, 110)])}
def comments(): [w(s, 62, x, y, k, 'c', TM) for s, x, y, k in (('الفيديو رهيب', 655, 812, INK_), ('كيف سوّيته ؟', 415, 1097, INK_), ('أبي أسوّي زيّه', 660, 1400, CREAM))]
if __name__ == '__main__':
    os.makedirs('build/board', exist_ok=True)
    for n in map(int, sys.argv[1:] or F):
        i = skia.Image.open('build/world/%02d.png' % n); c.drawImageRect(i, skia.Rect.MakeWH(W_, H_), SMP); col, L = F[n]
        L = [(*t, *['c', H, 0, 940][len(t) - 4:]) for t in L]
        if len(L) > 1 and L[0][5] is G: b = L[1]; top = w(b[0], b[1], b[2], b[3], col, *b[4:], 1); a = L[0]; L[0] = (*a[:3], min(a[3], top - 26 - a[1] * .32), *a[4:])   # the small line always clears the big one
        for s, z, x, y, *r in L: w(s, z, x, y, col, *r)
        if n == 24: comments()
        S.makeImageSnapshot().save('build/board/%02d.png' % n, skia.kPNG)
