"""The anatomy, drawn for this film. Screen left = the heart's right side."""
from kit import *
S = (1260, 1060)
BODY = [(250,345),(175,430),(150,560),(190,700),(290,845),(430,985),(570,1085),(650,1105),(735,1040),(815,900),(855,740),(840,580),(780,455),(680,385),(560,360),(400,325)]
RA = [(235,420),(205,520),(245,605),(335,612),(385,545),(370,440),(300,395)]
RV = [(262,690),(330,815),(445,930),(535,985),(540,930),(500,830),(470,730),(430,665),(340,645)]
LV = [(625,690),(610,790),(625,900),(655,1000),(720,920),(768,810),(772,700),(700,655)]
LA = [(560,470),(545,555),(600,612),(715,615),(770,550),(735,475),(645,445)]
AORTA = [(500,470),(470,330),(480,200),(580,120),(700,150),(745,270),(750,380)]
PULM = [(545,520),(600,400),(660,310),(760,265),(900,255)]; PULM_R = [(650,320),(560,285),(430,262),(330,262),(215,262)]
@functools.lru_cache(None)
def heart(section=False):
    o = np.zeros(S + (4,), 'u1'); add = lambda m, **k: over(o, engrave(m, **k)); red, blu = (222,150,128), (150,170,176)
    o = add(mask(S, tubes=[([(285,800),(285,1000)], 105)]), tint=blu, r=52, ang=1.5)
    for p in ([(780,440),(940,405)], [(790,530),(950,545)]): o = add(mask(S, tubes=[(p, 62)]), tint=red, r=32, ang=1.2)
    o = add(mask(S, tubes=[(PULM_R, 74)]), tint=blu, r=38, ang=1.3)
    for x, y in ((540,40),(620,30),(695,50)): o = add(mask(S, tubes=[([(x,y),(x-6,170)], 44)]), tint=red, r=24, ang=.1)
    o = add(mask(S, tubes=[(AORTA, 128)]), tint=red, r=66, ang=.9); o = add(mask(S, tubes=[([(292,90),(300,420)], 112)]), tint=blu, r=58, ang=.1)
    o = add(mask(S, [BODY]), tint=(224,164,138), r=190, ang=.75, pitch=9); o = add(mask(S, tubes=[(PULM, 112)]), tint=blu, r=58, ang=1.)
    if section:
        for q, t in ((RA, (116,138,146)), (RV, (116,138,146)), (LA, (196,92,80)), (LV, (196,92,80))):
            m = mask(S, [q]); rim = cv2.dilate(m, np.ones((15,15),'u1')); o = over(o, np.dstack([np.full(S, v, 'u1') for v in (246,232,206)] + [rim])); o = over(o, engrave(m, tint=t, r=60, dark=.14, ang=1.1, pitch=7, seed=4))
    return o
@functools.lru_cache(None)
def lungs():
    s = (900, 1000); R = [(400,120),(300,110),(190,250),(110,450),(80,680),(130,800),(280,770),(400,720),(430,560),(425,330)]; L = [(600,120),(700,110),(810,250),(890,450),(920,680),(870,800),(740,775),(640,700),(655,600),(585,500),(575,330)]; o = np.zeros(s + (4,), 'u1')
    o = over(o, engrave(mask(s, tubes=[([(500,10),(500,210)], 74)]), tint=(226,206,176), r=40, ang=.05, pitch=13))
    for p in ([(500,200),(400,300)], [(500,200),(600,300)]): o = over(o, engrave(mask(s, tubes=[(p, 54)]), tint=(226,206,176), r=30, ang=.8))
    for i, p in enumerate((R, L)): o = over(o, engrave(mask(s, [p]), tint=(228,172,156), r=130, ang=.6 if i else -.6, seed=i, pitch=9))
    k = np.zeros(s, 'u1'); rng = np.random.default_rng(3)
    def br(x, y, a, l, w):
        if w < 2: return
        X, Y = x + np.cos(a) * l, y + np.sin(a) * l; cv2.line(k, (int(x), int(y)), (int(X), int(Y)), 255, int(w), cv2.LINE_AA)
        for d in (-.5, .45): br(X, Y, a + d + rng.normal() * .14, l * .8, w * .68)
    br(400, 300, 2.1, 110, 17); br(600, 300, 1.05, 110, 17); k = np.minimum(k, cv2.erode(mask(s, [R, L]), np.ones((31,31),'u1'))); return over(o, np.dstack([np.full(s, v, 'u1') for v in (96,28,26)] + [(k * .8).astype('u1')]))
@functools.lru_cache(None)
def punch():
    s = (900, 300); o = np.zeros(s + (4,), 'u1'); st = (176,182,180)
    for p, w, c in (([(150,40),(150,330)], 128, (196,140,70)), ([(150,330),(150,400)], 158, st), ([(150,400),(150,700)], 88, st), ([(150,700),(150,850)], 58, st)):
        m = np.zeros(s, 'u1'); (x, a), (_, b) = p; cv2.rectangle(m, (x - w // 2, a), (x + w // 2, b), 255, -1); m = cv2.GaussianBlur(m, (0,0), 5); m = ((m > 127) * 255).astype('u1'); o = over(o, engrave(m, tint=c, r=w // 2, ang=.02, pitch=8))
    return o
@functools.lru_cache(None)
def wall(w=330, h=2000):
    """the septum, close up: thick striped muscle"""
    s = (h, w + 120); y = np.linspace(-50, h + 50, 14); r = np.random.default_rng(5); l = [(60 + r.normal() * 9, v) for v in y]; g = [(60 + w + r.normal() * 9, v) for v in y[::-1]]; m = np.zeros(s, 'u1'); cv2.fillPoly(m, [np.vstack([spline(l, False), spline(g, False)]).astype('i4')], 255, cv2.LINE_AA); return engrave(m, tint=(218,150,126), r=150, ang=.35, pitch=12)
