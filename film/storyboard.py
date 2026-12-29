"""storyboard.py -> out/storyboard.pdf, out/storyboard-N.jpg (captioned pages) and out/animatic.mp4 (the frames on the real voice).
Times are the 27 spoken phrases, measured on the recording."""
import os, subprocess, base64
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
END = 41.2
C = [  # start, spoken words, what moves, how it leaves
 (0.06, 'تخيّل إن عندك فكرة رهيبة…', 'لمبة 3D بتقع من فوق، تخبط في الأرض وتنوّر، والأشعة تطلع مع كلمة «فكرة».', 'الكهربا بتقطع والدنيا تضلم'),
 (2.21, 'بس ما تعرف كيف تنفّذها!', 'نفس اللمبة مطفية ومتعلقة وبتتمرجح، والماوس يدوس عليها كذا مرة ومفيش فايدة.', 'المشهد يلف زي لوح ويتسحب'),
 (3.95, 'تحتاج مصمّم؟', 'حرف 3D ومروحة ألوان بتتفرد، والقلم ينزل يرسم.', 'سحبة كاميرا على الجنب'),
 (5.07, 'ولا موشن ديزاينر؟', 'خط حركة ونقط كي فريم، ومثلث التشغيل بيجري على الخط.', 'سحبة كمان في نفس الاتجاه'),
 (6.38, 'ولا فريق إبداعي كامل؟', 'كل الأدوات بتقع فوق بعض لحد ما الشاشة تتزحم. الزحمة هي الفكرة.', 'وقفة، وبعدها كله يتشفط للنص'),
 (8.42, 'وش لو قلت لك إن كل هذا…', 'الأدوات بتلف وتتسحب لنقطة ليموني واحدة في النص.', 'النقطة تتنفخ وتبقى فقاعة شات'),
 (10.39, 'يبدأ بمحادثة؟', 'فقاعة المحادثة 3D، والتلات نقط بينطوا كأن حد بيكتب.', 'خلفية فاتحة تكبر من ورا الفقاعة'),
 (11.86, 'مع شات جي بي تي،', 'الفقاعة تطلع فوق، وشريط كتابة يظهر ويتكتب فيه «عندي فكرة فيديو».', 'الرسالة تتبعت وتدخل الفقاعة'),
 (13.07, 'تقدر تطوّر فكرتك،', 'مع كل نبضة الفقاعة بتكبر، واللمبة ترجع تنوّر جنبها.', 'الفقاعة تتفرد وتبقى ورقة'),
 (14.42, 'وتكتب السكربت.', 'سطور السكربت بتتكتب بسرعة، والقلم ماشي معاها.', 'الورقة تلف وتكشف الأزرق'),
 (15.61, 'ومع كلود،', 'النجمة البرتقالي بتقع بتقل وتطلّع موجات. هنا الإيقاع بيعلى.', 'النجمة تلف وتجيب المشهد اللي بعدها'),
 (16.53, 'تحوّل أفكارك لتصاميم،', 'الحرف والألوان يركبوا في مكانهم بالظبط، عكس لقطة 3 المبعترة.', 'سحبة سريعة'),
 (17.65, 'وحركة،', 'القلم بيرسم المنحنى، والمثلث بينط عليه، والأشكال تطلع مع الضربات.', 'الكاميرا تدخل جوه الخط'),
 (18.50, 'وإبداع!', 'الكلمة نفسها 3D معدن لامع، والكاميرا بتعدّي من بين الحروف وترجع تبان كلها.', 'النور يقفل فجأة'),
 (19.80, 'بس تدري وش السر؟', 'هدوء والموسيقى توطى. قفل واحد في الضلمة، والكاميرا بتقرب ببطء.', 'القفل يفتح والنور يخرج منه'),
 (21.08, 'خيالك…', 'عين بتفتح، وجوه البؤبؤ لمبة الفكرة من أول الفيديو.', 'رمشة'),
 (21.81, 'وذوقك…', 'العين تقفل، وتفتح مكانها مروحة الألوان.', 'الماوس يدخل ويمسكها'),
 (22.65, 'وطريقتك في توجيه هالأدوات.', 'الماوس بيقود الأدوات زي المايسترو: يتحرك فيتحركوا معاه.', 'المشهد يلف زي لوح'),
 (24.67, 'وبالمناسبة… الفيديو اللي قاعد تشوفه الحين،', 'الكاميرا ترجع لورا، ونكتشف إن اللي فات شريط مشاهد الفيديو نفسه، وتحته موجة صوتك.', 'الشريط يقف على مشهد واحد'),
 (27.22, 'سوّيته باستخدام كلود.', 'كارت المشهد يقرّب، والنجمة تختم عليه زي الإمضاء.', 'ضلمة ونبضة واحدة'),
 (28.80, 'وخبرتي فيه؟', 'ساعة 3D، والعقارب بتلف بسرعة وتبطأ. الموسيقى تقف في السكتة.', 'العقارب تقف على 3 بالظبط'),
 (29.92, 'ثلاث ساعات بس!', 'أعلى لحظة: الخلفية تبقى ليموني، والأشكال كلها تنفجر من ورا الساعة.', 'المشهد يلف زي لوح'),
 (31.68, 'الحين، أبي أعرف رأيك بالفيديو…', 'فقاعة المحادثة ترجع، والمرة دي مستنية ردّ المشاهد.', 'الفقاعة تتقسم لكومنتات'),
 (33.74, 'علّمني بالكومنتات!', 'كومنتات بتطلع ورا بعض، وخانة كومنت فاضية والمؤشر بيرمش فيها.', 'سحبة على الجنب'),
 (35.05, 'وإذا تبي الـ Skill اللي استخدمتها في هالفيديو،', 'كارت السكيل بيلف ببطء، والأدوات تدخل جواه واحدة واحدة.', 'الكارت يتسحب، والخانة تيجي مكانه'),
 (37.32, 'اكتب كلمة Skill بالكومنتات،', 'كلمة Skill بتتكتب حرف حرف، والماوس يدوس إرسال. دي أهم لقطة.', 'الضغطة تطيّر الكارت'),
 (39.29, 'وبأرسلها لك!', 'الكارت بيطير ناحية المشاهد ومعاه إشعار، ويثبت آخر ثانية.', 'نفس أزرق البداية، فالإعادة ناعمة')]
ACT = {1: 'المشكلة', 6: 'المفاجأة', 8: 'الحل', 15: 'السر', 19: 'الكشف', 23: 'الدعوة'}


def data(p, mime): return 'data:%s;base64,%s' % (mime, base64.b64encode(open(p, 'rb').read()).decode())
def face(n, w, p): return '@font-face{font-family:%s;font-weight:%d;src:url(%s)}' % (n, w, data('fonts/private/' + p, 'font/otf'))


def cell(i):
    t, vo, act, leave = C[i]
    e = C[i + 1][0] if i + 1 < len(C) else END
    j = 'build/board/%02d.jpg' % (i + 1)
    Image.open('build/board/%02d.png' % (i + 1)).convert('RGB').resize((540, 960), Image.LANCZOS).save(j, quality=88)
    part = ACT[[k for k in ACT if k <= i + 1][-1]]
    return (f'<div class=c><img src="{data(j, "image/jpeg")}"><div class=h><b>{i + 1}</b><span>{part}</span><i dir=ltr>{t:.1f} – {e:.1f}s</i></div>'
            f'<h2>{vo}</h2><p>{act}</p><p class=o><b>الانتقال:</b> {leave}</p></div>')


CSS = '''@page{size:1200px 1890px;margin:0}*{box-sizing:border-box;margin:0}body{font-family:G;color:#0B0B0D;direction:rtl}
.p{width:1200px;height:1890px;background:#F4F4F0;padding:36px 44px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:46px repeat(2,1fr);gap:18px 32px;break-after:page;overflow:hidden}
.t{grid-column:1/-1;display:flex;justify-content:space-between;align-items:baseline;font-size:20px}.t b{font:700 38px H;color:#2340FF}
.c img{width:100%;border-radius:22px;display:block;outline:2px solid #C9CBC4}.h{display:flex;align-items:center;gap:10px;margin:12px 0 6px;font-size:18px}
.h b{background:#2340FF;color:#fff;border-radius:50%;width:36px;height:36px;display:grid;place-items:center}.h i{font-style:normal;margin-inline-start:auto}
h2{font-size:21px;line-height:1.4;color:#2340FF;margin-bottom:4px}p{font-size:18px;line-height:1.5}.o{margin-top:4px}'''
P = [list(range(len(C)))[k:k + 6] for k in range(0, len(C), 6)]
html = '<meta charset=utf8><style>' + face('H', 700, 'ThmanyahSerifDisplay-Bold.otf') + face('G', 700, 'GraphikArabic-Bold.otf') + face('G', 400, 'GraphikArabic-Medium.otf') + CSS + '</style>'
for k, q in enumerate(P):
    html += f'<section class=p><div class=t><b>الاستوري بورد</b><span>صفحة {k + 1} من {len(P)}</span></div>' + ''.join(map(cell, q)) + '</section>'
open('build/board.html', 'w', encoding='utf8').write(html)
JS = '''const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1200, height: 1890}, deviceScaleFactor: 1.5});
  await p.goto('file://' + process.cwd() + '/build/board.html'); await p.evaluate(() => document.fonts.ready);
  const s = await p.$$('.p');
  for (let i = 0; i < s.length; i++) await s[i].screenshot({path: 'out/storyboard-' + (i + 1) + '.jpg', type: 'jpeg', quality: 88});
  console.log('page heights (want 1890):', await p.evaluate(() => [...document.querySelectorAll('.p')].map(e => e.scrollHeight)));
  await p.pdf({path: 'out/storyboard.pdf', preferCSSPageSize: true, printBackground: true}); await b.close();
})();'''
open('build/pdf.cjs', 'w').write(JS)
subprocess.run(['node', 'build/pdf.cjs'], check=True)

T = [0] + [c[0] for c in C[1:]] + [END]
open('build/ani.txt', 'w').write(''.join("file 'board/%02d.png'\nduration %.3f\n" % (i + 1, T[i + 1] - T[i]) for i in range(len(C))) + "file 'board/27.png'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'build/ani.txt', '-i', 'build/vo.mp3', '-filter_complex',
                '[0:v]fps=30,scale=720:1280,format=yuv420p[v];[1:a]apad,volume=3dB,alimiter=limit=0.8:level=false[a]', '-map', '[v]', '-map', '[a]', '-t', str(END),
                '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/animatic.mp4'], check=True)
