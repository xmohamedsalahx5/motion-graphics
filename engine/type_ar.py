"""type_ar.py -> Arabic text as real outlines, with a kashida that stretches like handwriting.
A word may hold one tatweel. Its letters stay whole; the tatweel is replaced by one smooth band (level where it meets the letters, sagging in the middle)
and everything is united into a single shape, so no seam can show at any length."""
import skia, uharfbuzz as hb, functools

@functools.lru_cache(None)
def _font(path, wght):
    face = hb.Face(hb.Blob.from_file_path(path)); f = hb.Font(face)
    if wght: f.set_variations({'wght': wght})
    return f, face.upem
def _glyph(f, gid):
    p = skia.Path(); d = hb.DrawFuncs()
    d.set_move_to_func(lambda x, y, _: p.moveTo(x, y)); d.set_line_to_func(lambda x, y, _: p.lineTo(x, y)); d.set_quadratic_to_func(lambda a, b, x, y, _: p.quadTo(a, b, x, y))
    d.set_cubic_to_func(lambda a, b, e, g, x, y, _: p.cubicTo(a, b, e, g, x, y)); d.set_close_path_func(lambda _: p.close()); f.draw_glyph(gid, d); return p

class Word:
    """right edge at x = 0, baseline y = 0, y down"""
    def __init__(s, text, font, size, wght=None):
        f, upem = _font(font, wght); b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); b.cluster_level = hb.BufferClusterLevel.CHARACTERS; hb.shape(f, b, {'liga': False} if '\u0640' in text else {})
        k = size / upem; s.width = sum(q.x_advance for q in b.glyph_positions) * k; x = -s.width; s.size = size; G = []
        for g, q in zip(b.glyph_infos, b.glyph_positions):
            m = skia.Matrix(); m.setScaleTranslate(k, -k, x + q.x_offset * k, -q.y_offset * k); p = _glyph(f, g.codepoint); p.transform(m); G.append((g.cluster, x, p)); x += q.x_advance * k
        t = text.find('\u0640'); s.tat = None; s.R, s.L = skia.Path(), skia.Path()
        for c, gx, p in G:
            if t >= 0 and c == t: s.tat = p.computeTightBounds()
            elif t >= 0 and c > t: s.L.addPath(p)
            else: s.R.addPath(p)
        s.R, s.L = (skia.Simplify(p) for p in (s.R, s.L)); s._c = {}
    def path(s, d=0):
        """d = how many pixels the kashida is pulled open"""
        d = round(d * 4) / 4
        if d not in s._c:
            if s.tat is None: s._c[d] = s.R
            else:
                a, b, o = s.tat.left() - d, s.tat.right(), s.size * .004; top, bot = s.tat.top(), s.tat.bottom(); sag = min(d * .075, s.size * .10); m, h, g = (a + b) / 2, (b - a) / 2 * .30, (b - a) / 2 * .62
                p = skia.Path(); p.moveTo(b + o, top); p.lineTo(b, top); p.cubicTo(b - h, top, m + g, top + sag, m, top + sag); p.cubicTo(m - g, top + sag, a + h, top, a, top); p.lineTo(a - o, top)
                p.lineTo(a - o, bot); p.lineTo(a, bot); p.cubicTo(a + h, bot, m - g, bot + sag, m, bot + sag); p.cubicTo(m + g, bot + sag, b - h, bot, b, bot); p.lineTo(b + o, bot); p.close()
                L = skia.Path(s.L); L.offset(-d, 0); s._c[d] = skia.Op(skia.Op(s.R, p, skia.kUnion_PathOp), L, skia.kUnion_PathOp)
        return s._c[d]
    def w(s, d=0): return s.width + d
