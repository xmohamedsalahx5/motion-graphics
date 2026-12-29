"""ui.py -> the hand of the designer: command bar, eye, bezier line, anchor points, swatches. Flat parts of the shots."""
import math; from stage import *
c = S.getCanvas()
def ob(j, x, y, s=1, rot=0, f=0): sprite(c, j, f, x, y, s, rot=rot)
def sh(x, y, w, col='0A1C9E', a=.7): shadow(c, x, y, w, .15, hx(col), a, 18)
def rr(x, y, w, h, r, col, sw=0, a=1): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, stroke(col, sw, a) if sw else P(col, a))
def tx(s, x, y, size, col=INK, f=TB, al='r'): w = word(s, f, size); c.save(); c.translate(x if al == 'r' else x + w.w() / 2 if al == 'c' else x + w.w(), y); c.drawPath(w.path(), P(col)); c.restore(); return w.w()
def bar(y, text, icon='bubble', x=90, w=900, h=130, caret=True):
    rr(x, y + 8, w, h, h / 2, INK); rr(x, y, w, h, h / 2, skia.ColorWHITE); rr(x, y, w, h, h / 2, INK, 5); c.drawCircle(x + h / 2 + 4, y + h / 2, h * .33, P(LIME)); q = skia.Path(); a, b = x + h / 2 + 4, y + h / 2; q.moveTo(a, b + 20); q.lineTo(a, b - 20); q.moveTo(a - 16, b - 4); q.lineTo(a, b - 20); q.lineTo(a + 16, b - 4); c.drawPath(q, stroke(INK, 7))
    ob(icon, x + w - 72, y + h / 2, .15); e = tx(text, x + w - 140, y + h / 2 + 18, 54, INK, TM) if text else 0
    if caret: rr(x + w - 158 - e, y + 32, 6, h - 64, 3, BLUE)
def eye(x, y, w, h, look=0, pupil=0.42):
    p = skia.Path(); p.moveTo(x - w / 2, y); p.cubicTo(x - w * .28, y - h, x + w * .28, y - h, x + w / 2, y); p.cubicTo(x + w * .28, y + h, x - w * .28, y + h, x - w / 2, y); c.drawPath(p, P(skia.ColorWHITE)); c.save(); c.clipPath(p, True); c.drawCircle(x + look, y, h * .66, P(BLUE)); c.drawCircle(x + look, y, h * pupil, P(INK)); c.restore(); c.drawPath(p, stroke(INK, 11))
def bez_(col=LIME, w=11): q = skia.Path(); q.moveTo(-40, 1560); q.cubicTo(260, 1640, 260, 1130, 540, 1130); q.cubicTo(820, 1130, 820, 1500, 1120, 1330); c.drawPath(q, stroke(col, w))
def anchor(x, y, dx, dy):
    c.drawLine(x - dx, y - dy, x + dx, y + dy, stroke(SKY, 5)); [c.drawCircle(x + s * dx, y + s * dy, 10, P(SKY)) for s in (-1, 1)]; c.drawRect(skia.Rect.MakeXYWH(x - 16, y - 16, 32, 32), P(PAPER)); c.drawRect(skia.Rect.MakeXYWH(x - 16, y - 16, 32, 32), stroke(BLUE, 4))
def swatches(x, y, s=1, n=5, spread=17):
    for i, k in enumerate((INK, TERRA, SKY, LIME, BLUE)[:n]): c.save(); c.translate(x, y); c.rotate((i - (n - 1) / 2) * spread); c.scale(s, s); rr(-75, -430, 150, 470, 26, k); c.drawCircle(0, 0, 14, P(PAPER)); c.restore()
