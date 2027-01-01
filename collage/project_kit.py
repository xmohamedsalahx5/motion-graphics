"""A real layered PSD and an After Effects build script, so the working screens can be recorded for real."""
from film2 import *
import shutil
from PIL import Image
from psd_tools import PSDImage
K = O + 'kit/'; shutil.rmtree(K, ignore_errors=True); os.makedirs(K + 'layers')
def lay(f):
    q = sheet(); q.c.clear(0); f(q); a = q.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype('f4'); return a.astype('u1')
L = (('الخلفية', 'bg', lambda q: q.c.drawImage(BG[1], -610, -690, SO)), ('ورق أحمر', 'paper_red', lambda q: q.put(S_re3, 900, 1400, 1, -10, 10)), ('ورق أصفر', 'paper_yellow', lambda q: q.put(S_m2, 60, 330, 1, 20, 10)), ('الأشعة', 'rays', lambda q: q.put(RAYS, 540, 700, 1, 0, 0)), ('الدايرة الزرقا', 'disc_blue', lambda q: q.put(D_blue, 540, 700, 1, 0, 14)), ('ابن النفيس', 'ibn_alnafis', lambda q: q.put(LOOK, 540, 900, .6, 0, 26)), ('طريق تاني', 'text', lambda q: q.put(t2('طريق تاني', 230, RED, WHITE, 6), 540, 1500, 1, -2, 12)))
psd = PSDImage.new('RGB', (W, H)); info = []
for name, fn, f in L:
    a = lay(f); im = Image.fromarray(a, 'RGBA'); im.save(f'{K}layers/{fn}.png'); ys, xs = np.where(a[..., 3] > 128); x0, y0, x1, y1 = im.getbbox(); psd.append(psd.create_pixel_layer(im.crop((x0, y0, x1, y1)), name=name, top=y0, left=x0)); info.append((name, fn, int(xs.mean()), int(ys.mean())))
psd.save(K + 'scene_ibn_alnafis.psd')
CUT = [('العنوان والقلب المخرم', 0, 4.67), ('الفتحات والعدسة', 4.67, 12.75), ('جالينوس', 12.75, 23.42), ('قرون طويلة', 23.42, 28.84), ('ابن النفيس', 28.84, 32.04), ('قال لأ', 32.04, 39.92), ('طريق تاني', 39.92, 42.25), ('القلب والرئة', 42.25, 52.5), ('من غير مايكروسكوب', 52.5, 61.58), ('400 سنة ومالبيجي', 61.58, 64.63), ('الشعيرات', 64.63, 69.67), ('التويست', 69.67, 72.08), ('1924 والتطاوي', 72.08, 78.0), ('المخطوطة في برلين', 78.0, 84.5), ('700 سنة', 84.5, 91.08), ('العلم', 91.08, 101.42), ('الصورة كاملة', 101.42, 104.5)]
js = '''// After Effects: File > Scripts > Run Script File
(function () {
  app.beginUndoGroup("Ibn al-Nafis");
  var dir = File($.fileName).parent, FPS = 24;
  function imp(p) { var f = new File(dir.fsName + "/" + p); if (!f.exists) { alert("Missing: " + p); return null; } return app.project.importFile(new ImportOptions(f)); }
  function keys(pr, ts, vs) { for (var i = 0; i < ts.length; i++) pr.setValueAtTime(ts[i], vs[i]); for (var k = 1; k <= pr.numKeys; k++) { pr.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER); } }
  var S = app.project.items.addComp("Scene - Ibn al-Nafis", 1080, 1920, 1, 5, FPS);
  var L = __LAYERS__;
  for (var i = 0; i < L.length; i++) {
    var it = imp("layers/" + L[i][1] + ".png"); if (!it) return;
    var y = S.layers.add(it), x0 = L[i][2], y0 = L[i][3], T = y.property("ADBE Transform Group"); y.name = L[i][0];
    var P = T.property("ADBE Position"), A = T.property("ADBE Anchor Point"), Z = T.property("ADBE Scale"), R = T.property("ADBE Rotate Z"); A.setValue([x0, y0]); P.setValue([x0, y0]);
    if (i == 1) keys(P, [0.2, 0.75, 0.9], [[x0 + 1100, y0], [x0 - 25, y0], [x0, y0]]);
    if (i == 2) keys(P, [0.1, 0.65, 0.8], [[x0 - 900, y0], [x0 + 25, y0], [x0, y0]]);
    if (i == 3) { keys(Z, [0.6, 1.1], [[0, 0], [100, 100]]); keys(R, [0.6, 5], [0, 22]); }
    if (i == 4) keys(Z, [0.35, 0.75, 0.9], [[0, 0], [108, 108], [100, 100]]);
    if (i == 5) { keys(P, [0.6, 1.2, 1.35], [[x0, y0 + 1500], [x0, y0 - 25], [x0, y0]]); keys(R, [0.6, 1.3, 2.5, 3.7, 5], [-9, 0, 1, -1, 1]); }
    if (i == 6) { y.inPoint = 1.9; keys(Z, [1.9, 1.98, 2.07, 2.15], [[135, 135], [110, 110], [97, 97], [100, 100]]); keys(R, [1.9, 2.07, 2.15], [5, -0.7, 0]); }
    if (i > 0) y.motionBlur = false;
  }
  var V = imp("film_full_v1.mp4"); if (!V) return;
  var M = app.project.items.addComp("Ibn al-Nafis - Full video", 1080, 1920, 1, V.duration, FPS), C = __CUTS__, last = null;
  for (var j = C.length - 1; j >= 0; j--) { var l = M.layers.add(V); l.name = C[j][0]; l.inPoint = C[j][1]; l.outPoint = C[j][2]; l.audioEnabled = false; l.label = 1 + j % 15; }
  var au = M.layers.add(V); au.name = "الصوت والمؤثرات"; au.enabled = false; au.audioEnabled = true; au.moveToEnd();
  var N = __WORDS__;
  for (var n = 0; n < N.length; n++) au.property("ADBE Marker").setValueAtTime(N[n][0], new MarkerValue(N[n][1]));
  M.openInViewer(); app.endUndoGroup();
})();
'''
json_ = __import__('json'); W_ = [(round(float(w[0]), 2), w[2]) for w in json_.load(open(O + 'words.json')) if float(w[1]) - float(w[0]) > .55]
js = js.replace('__LAYERS__', json_.dumps(info, ensure_ascii=False)).replace('__CUTS__', json_.dumps(CUT, ensure_ascii=False)).replace('__WORDS__', json_.dumps(W_, ensure_ascii=False))
open(K + 'build_after_effects.jsx', 'w', encoding='utf-8-sig').write(js)
os.link(O + 'film_full_v1.mp4', K + 'film_full_v1.mp4')
b = PSDImage.open(K + 'scene_ibn_alnafis.psd'); print([(l.name, l.bbox) for l in b]); b.composite(force=True).convert('RGB').resize((540, 960)).save(O + 'kit.jpg')
