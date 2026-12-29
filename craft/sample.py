"""sample.py -> out/craft-sample.mp4: the opening 4.92 s, flat 2D, built and rendered by EffectCraft (effectcraft-cli). This file only measures words, writes the scene script and runs it."""
import sys, os, json, subprocess, math; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, '..')); sys.path[:0] = ['engine', 'film']
A = sys.argv[:]; sys.argv = ['x', 'x']; import film as F, skia; from type_ar import Word; J = json.dumps
CLI = os.environ.get('EFFECTCRAFT', 'effectcraft-cli'); END = 4.92; Q = F.Q; SER, BO, LI = (('fonts/private/ThmanyahSerifDisplay-Bold.otf', 'ThmanyahSerifDisplay-Bold'), ('fonts/private/GraphikArabic-Bold.otf', 'GraphikArabic-Bold'), ('fonts/private/GraphikArabic-Light.otf', 'GraphikArabic-Light')); o = []
def line(items, size, base, t1, gap, mx=930):   # items: (text, font, colour, time), right to left
    while True:
        W = [Word(a, f[0], size).w(0) for a, f, _, _ in items]; tot = sum(W) + gap * size * (len(W) - 1)
        if tot <= mx: break
        size -= 2
    x = 540 + tot / 2
    for (a, f, c, t), w in zip(items, W): o.append('word(%s,%s,%d,%s,%.1f,%d,%.1f,%.3f,%.3f);' % (J(a, ensure_ascii=False), J(f[1]), size, c, x - w / 2, base, w, t, t1)); x -= w + gap * size
def title(small, ts, big, tb, size, cs, cb, t1):
    top = 600 + min(Word(a, SER[0], size).path(0).computeTightBounds().top() for a in big.split()); line([(a.strip('*'), BO if '*' in a else LI, cs, t) for a, t in zip(small.split(), ts)], 88, min(330, top - 58), t1, .26); line([(a, SER, cb, t) for a, t in zip(big.split(), tb)], size, 600, t1, .22)
def ball(name, t0, t1, r, K, look, blinks, body='YELL'):
    n = int((t1 - t0) * 60) + 1; P = [F.hop(t0 + i / 60, K) for i in range(n)]; k = 'ball_' + name
    o.append('var %s=shape("%s",0,0,%.3f,%.3f); (function(l){ var e=G(l,"eyes"); ell(e,%f,%f,%f,0); ell(e,%f,%f,%f,0); fill(e,INK); K(GT(e).property("ADBE Vector Position"),%s); K(GT(e).property("ADBE Vector Scale"),%s); var b=G(l,"body"); ell(b,%f,%f); fill(b,%s); X(l).property("ADBE Anchor Point").setValue([0,%f]);' % (k, k, t0, t1, .2 * r, .38 * r, -.27 * r, .2 * r, .38 * r, .27 * r, J([[t, [x * r, y * r]] for t, x, y in look]), J(sum([[[b - .07, [100, 100]], [b, [100, 8]], [b + .09, [100, 100]]] for b in blinks], [])), 2 * r, 2 * r, body, r))
    o.append('BAKE(X(l).property("ADBE Position"),%.4f,1/60,%s); BAKE(X(l).property("ADBE Scale"),%.4f,1/60,%s); BAKE(X(l).property("ADBE Rotate Z"),%.4f,1/60,%s); })(%s);' % (t0, J([[round(p[0], 1), round(p[1] + r, 1)] for p in P]), t0, J([[round(100 / p[2] ** .5, 2), round(100 * p[2], 2)] for p in P]), t0, J([round(p[3], 2) for p in P]), k))
    return P
def bez(font, ch, width):   # outline of a letter as dense points round (0, 0)
    p = Word(ch, font, 400, None).path(0); b = p.computeTightBounds(); k = width / b.width(); m = skia.PathMeasure(p, True); R = []; more = True
    while more: L = m.getLength(); n = max(20, int(L * k / 9)); R.append([[round((v.x() - b.centerX()) * k, 1), round((v.y() - b.centerY()) * k, 1)] for v in (m.getPosTan(L * i / n)[0] for i in range(n))]); more = m.nextContour()
    return max(R, key=len)
# ---- 1: a great idea
o.append('''var s=shape("disc",600,1130,0,2.4),g=G(s); ell(g,1200,1200); fill(g,SKY); K(X(s).property("ADBE Scale"),[[0,[60,60]],[.7,[100,100],85]]);
for (var i=0;i<3;i++){ var t=[.40,1.42,1.52][i]; s=shape("wave",540,1462,t,t+.8); g=G(s); ell(g,1000,190); stroke(g,LIME,12); K(X(s).property("ADBE Scale"),[[t,[30,30],10,10],[t+.75,[108,108],90]]); K(X(s).property("ADBE Opacity"),[[t+.2,100],[t+.75,0]]); }
for (i=0;i<9;i++){ var a=(-198+27*i)*Math.PI/180; s=shape("ray",540,1180,1.40,2.4); g=G(s); path(g,[[345*Math.cos(a),345*Math.sin(a)],[(i%2?455:500)*Math.cos(a),(i%2?455:500)*Math.sin(a)]]); if(i==4) {s.remove(); continue;} trim(g,[[1.42+.012*i,0,10,10],[1.70+.012*i,100,90]]); stroke(g,i%3==1?WHITE:LIME,20); }
s=shape("shadow",560,1466,0,2.4); g=G(s); ell(g,520,56); fill(g,[.04,.09,.56]); K(X(s).property("ADBE Scale"),[[.1,[30,30]],[.40,[100,100],20,60],[1.12,[100,100]],[1.27,[72,72]],[1.42,[104,104],20,60],[1.6,[100,100]]]);''')
KA = [(-.12, 540, -260, 0), (.40, 540, 1180, 1), (1.12, 540, 1180, 0), (1.42, 540, 1180, 210), (2.6, 540, 1180, 0)]
_h = F.hop
def hopA(t, K): return (540, F.lerp(-420, 1180, ((t + .12) / .52) ** 2), 1.1, 0) if K is KA and t < .40 else _h(t, K)
F.hop = hopA; ball('a', 0, 2.35, 280, KA, [(.55, 0, -.1), (.72, 0, -.1), (.92, -.28, -.42), (1.1, -.05, -.42), (1.3, 0, -.12)], [.44, 1.85]); title('تخيّل إن *عندك*', Q[0], 'فكرة رهيبة', Q[0][3:], 250, 'WHITE', 'LIME', 2.35)
# ---- 2: no idea how. Five ink bars close over shot 1 and become the next ground
o.append('''for (i=0;i<5;i++){ s=shape("bar",i%2?1100:-20,192+384*i,1.86,4.1); g=G(s); rect(g,1140,388,0,i%2?-570:570,0); fill(g,INK); K(X(s).property("ADBE Scale"),[[1.88+.03*i,[0,100],10,60],[2.16+.03*i,[100,100],85]]); }
s=shape("disc2",560,1190,2.2,4.1); g=G(s); ell(g,1200,1200); fill(g,BLUE); pop(X(s).property("ADBE Scale"),2.2);
for (i=2;i>=0;i--){ var h=296*(i+1); s=shape("step",780+165*i+380,1509,2.3,4.1); g=G(s); rect(g,760,h,18,0,-h/2); fill(g,[[.36,.45,1],[.47,.55,1],[.60,.67,1]][i]); K(X(s).property("ADBE Scale"),[[2.32+.09*i,[100,0]],[2.52+.09*i,[100,107],80,30],[2.66+.09*i,[100,100],60]]); }
for (i=0;i<4;i++){ a=(150+20*i)*Math.PI/180; s=shape("hit",590,1300,3.06,3.45); g=G(s); path(g,[[30*Math.cos(a),30*Math.sin(a)],[130*Math.cos(a),130*Math.sin(a)]]); var tr=trim(g,[[3.06,0,10,10],[3.22,100,80]]); K(tr.property("ADBE Vector Trim Start"),[[3.14,0,10,40],[3.38,100,80]]); stroke(g,LIME,14); }''')
KB = [(2.2, -140, 1388, 0), (2.42, 235, 1388, 0), (2.80, 235, 1388, 0), (3.06, 480, 1330, 190), (3.34, 285, 1388, 90), (3.50, 235, 1388, 26), (4.5, 235, 1388, 0)]
ball('b', 2.2, 4.1, 121, KB, [(2.4, .1, -.1), (2.55, .35, -.35), (3.1, .3, -.2), (3.42, 0, -.05), (3.6, .28, -.4)], [2.66, 3.10, 3.46]); title('بس ما تعرف *كيف*', Q[1], 'تنفّذها !', (Q[1][4], Q[1][4] + .14), 270, 'WHITE', 'LIME', 4.0)
# ---- 3: you need a designer. The ball itself opens into the next ground, then a pen draws the letter
Z = bez(BO[0], 'ع', 470); n = len(Z); i0 = min(range(n), key=lambda i: Z[i][1]); Z = Z[i0:] + Z[:i0]; dr = lambda t: F.kf(t, (4.02, 0), (4.62, 1, 'expo'))
o.append('var Z=%s;' % J(Z) + '''s=shape("iris",235,1388,3.70,5); g=G(s); ell(g,240,240); fill(g,LIME); K(X(s).property("ADBE Scale"),[[3.70,[0,0],10,75],[4.0,[1500,1500],40]]);
s=shape("iris2",235,1388,3.78,5); g=G(s); ell(g,240,240); fill(g,PAPER); K(X(s).property("ADBE Scale"),[[3.79,[0,0],10,75],[4.08,[1500,1500],40]]);
s=shape("disc3",600,1180,3.98,5); g=G(s); ell(g,1180,1180); fill(g,LIME); pop(X(s).property("ADBE Scale"),3.98);
s=shape("letter fill",640,1190,4.5,5); g=G(s); path(g,Z,null,null,true); fill(g,BLUE); K(X(s).property("ADBE Scale"),[[4.56,[88,88]],[4.70,[104,104],70,30],[4.82,[100,100],60]]); K(X(s).property("ADBE Opacity"),[[4.54,0,1,1],[4.60,100,1,1]]);
s=shape("letter line",640,1190,4.0,5); g=G(s); path(g,Z.concat([Z[0]]),null,null,false); trim(g,[]); BAKE(V(g).property(2).property("ADBE Vector Trim End"),4.0,1/60,%s); stroke(g,INK,11);''' % J([round(100 * dr(4.0 + i / 60), 2) for i in range(56)]))
tip = [Z[min(n - 1, int(dr(4.0 + i / 60) * n)) if dr(4.0 + i / 60) < .999 else 0] for i in range(56)]
o.append('''s=shape("anchors",640,1190,4.0,5); [0,.18,.36,.55,.74].forEach(function(u,i){ var q=Z[Math.floor(u*Z.length)], e=G(s); rect(e,26,26,0); stroke(e,BLUE,6); fill(e,WHITE); GT(e).property("ADBE Vector Position").setValue(q); pop(GT(e).property("ADBE Vector Scale"),4.05+.42*u); });
s=shape("pen",0,0,4.0,5); g=G(s); ell(g,24,24,0,-92); fill(g,INK); g=G(s); path(g,[[0,-15],[0,-90]]); stroke(g,INK,6); g=G(s); rect(g,124,50,10,0,-226); fill(g,TERRA); g=G(s); path(g,[[0,0],[62,-110],[46,-200],[-46,-200],[-62,-110]],[[0,0],[-6,42],[14,30],[0,0],[-2,-34]],[[0,0],[2,-34],[0,0],[-14,30],[6,42]],true); fill(g,WHITE); stroke(g,INK,7); X(s).property("ADBE Rotate Z").setValue(38); BAKE(X(s).property("ADBE Position"),4.0,1/60,%s); K(X(s).property("ADBE Scale"),[[3.98,[0,0]],[4.12,[108,108],80]]);''' % J([[640 + p[0], 1190 + p[1]] for p in tip]))
KC = [(4.0, -160, 1389, 0), (4.27, 210, 1389, 110), (6, 210, 1389, 0)]; ball('c', 4.0, 4.95, 120, KC, [(4.2, .3, -.2), (4.45, .34, .05), (4.62, .28, -.3)], [4.76]); title('تحتاج', Q[2], 'مصمّم ؟', (Q[2][1], Q[2][1] + .14), 270, 'INK', 'BLUE', 5)
os.makedirs('build', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/mix.wav', '-t', str(END), '-af', 'afade=t=out:st=%.2f:d=0.1' % (END - .1), 'build/craft.wav'], check=True)
js = open('craft/kit.jsx').read() + '\nC=app.project.items.addComp("Film",1080,1920,1,%s,60); C.motionBlur=true; C.shutterAngle=200; C.bgColor=BLUE; var s,g,a,i,h;\nvar bg=shape("ground",540,960); g=G(bg); rect(g,1100,1940,0); fill(g,BLUE);\n' % END + '\n'.join(o) + '\nvar au=app.project.importFile(new ImportOptions(new File(%s))); C.layers.add(au); C.openInViewer(); "ok "+C.numLayers;' % J(os.path.abspath('build/craft.wav'))
open('build/craft.jsx', 'w').write(js); r = subprocess.run([CLI, 'script', 'build/craft.jsx', '--empty', '--save-as', os.path.abspath('build/craft.ecproj')], capture_output=True, text=True); print((r.stdout + r.stderr)[-900:])
if r.returncode == 0 and len(A) > 1 and A[1] == 'film': os.makedirs('out', exist_ok=True); print(subprocess.run([CLI, 'render', '--project', 'build/craft.ecproj', '--comp', 'Film', '--out', os.path.abspath('out/craft-sample.mp4'), '--bitrate', '16000'], capture_output=True, text=True).stderr[-700:])
