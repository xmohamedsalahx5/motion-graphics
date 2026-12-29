"""storyboard.py -> out/storyboard.pdf, out/storyboard-N.jpg (captioned pages) and out/animatic.mp4 (the frames on the real voice).
Times are the 27 spoken phrases, measured on the recording."""
import os, subprocess, base64
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
END = 41.2
C = [  # start, spoken words, what moves, how it leaves
 (0.06, 'تخيّل إن عندك فكرة رهيبة…', 'البطل بتاعنا: كورة صفرا صغيرة هي «الفكرة». تنط من حفرة في الأرض وتبص لنا.', 'تقع على الأرض وتتدحرج، والكاميرا وراها'),
 (2.21, 'بس ما تعرف كيف تنفّذها!', 'تقف قدام سلّم أعلى منها بكتير. تحاول تنط، تخبط، وتقع.', 'ترجع لورا وتلاقي باب'),
 (3.95, 'تحتاج مصمّم؟', 'باب ينزل قدامها وعليه «مصمّم؟». تخبط، ومحدش يفتح.', 'الكاميرا تمشي للباب اللي جنبه'),
 (5.07, 'ولا موشن ديزاينر؟', 'باب تاني، وبرضه مقفول.', 'الكاميرا ترجع لورا'),
 (6.38, 'ولا فريق إبداعي كامل؟', 'يطلع ورا البابين عشرات الأبواب، والفكرة صغيرة أوي قدامهم.', 'أول باب يبدأ يميل'),
 (8.42, 'وش لو قلت لك إن كل هذا…', 'الأبواب تقع ورا بعض زي الدومينو.', 'آخر باب يقع ويكشف الأحمر'),
 (10.39, 'يبدأ بمحادثة؟', 'فقاعة كلام تتنفخ من الأرض وترفع الفكرة فوقها، والجملة تتكتب جواها.', 'الفكرة تنط من فوق الفقاعة'),
 (11.86, 'مع شات جي بي تي،', 'تنزل على زرار كبير عليه لوجو شات جي بي تي الرسمي، والزرار يدوس لتحت.', 'الضغطة تزقها على الجنب'),
 (13.07, 'تقدر تطوّر فكرتك،', 'كل ما تتدحرج تكبر، أربع مرات مع الكلام.', 'بتقلها تفرد رول ورق'),
 (14.42, 'وتكتب السكربت.', 'الرول يتفرد ناحيتنا، والسطور تتكتب عليه وهي بتجري فوقه.', 'الكاميرا تطير مع الورقة'),
 (15.61, 'ومع كلود،', 'تنط على زرار كلود. هنا المزيكا تعلى.', 'الضغطة تطلّع أشكال من الأرض'),
 (16.53, 'تحوّل أفكارك لتصاميم،', 'الأشكال تركب فوق بعض وتبقى تكوين، والفكرة تقف على قمته.', 'تنط على قضيب قطر'),
 (17.65, 'وحركة،', 'لفة كاملة في لوب الملاهي، والكلمة تتمط مع السرعة. دي واحدة من كلمتين بس بكشيدة.', 'الكاميرا تلف معاها وتبعد'),
 (18.50, 'وإبداع!', 'نشوف المدينة كلها: السلّم والأبواب والقضيب بقوا ملاهي بتاعتها.', 'النور يطفي مرة واحدة'),
 (19.80, 'بس تدري وش السر؟', 'سكوت وكشاف واحد على غطا مقفول، والفكرة تقرّب وتبص عليه بفضول.', 'الغطا يترفع والنور يملا الشاشة'),
 (21.08, 'خيالك…', 'سحابة تفكير تكبر فوقها، ومن السحابة تطلع مباني.', 'السحابة تفرقع'),
 (21.81, 'وذوقك…', 'تجرّب برانيط، وتختار البيريه الأحمر.', 'تبص على الجنب'),
 (22.65, 'وطريقتك في توجيه هالأدوات.', 'عصاية تحكم: تميل يمين، الفكرة تروح يمين. إنت اللي بتسوق.', 'الكاميرا ترجع لورا'),
 (24.67, 'وبالمناسبة… الفيديو اللي قاعد تشوفه الحين،', 'نكتشف إن العالم كله جوه شاشة موبايل، والفكرة بتتفرج على أول لقطة ليها.', 'كلاكيت يقفل على الشاشة'),
 (27.22, 'سوّيته باستخدام كلود.', 'كلاكيت تصوير عليه لوجو كلود، يخبط مع الكلمة.', 'مع الخبطة كله يختفي'),
 (28.80, 'وخبرتي فيه؟', 'الفكرة لوحدها في الفراغ، ترمش وتبص لنا بإحراج. المزيكا ساكتة.', 'الأرض تتهز'),
 (29.92, 'ثلاث ساعات بس!', 'رقم 3 ضخم يطلع من الأرض ويرفعها فوق، والمكعبات تتنطط حواليه.', 'تنط ناحية الكاميرا'),
 (31.68, 'الحين، أبي أعرف رأيك بالفيديو…', 'تقرّب مننا وتسمع، وفقاعات فاضية تطلع حواليها مستنية كلامك.', 'الفقاعات تتملي'),
 (33.74, 'علّمني بالكومنتات!', 'كومنتات تظهر ورا بعض، وهي تنط من واحد للتاني زي السلّم.', 'تنزل جنب علبة هدية'),
 (35.05, 'وإذا تبي الـ Skill اللي استخدمتها في هالفيديو،', 'علبة هدية كبيرة تتهز كأن جواها حاجة، والفكرة بتلف حواليها.', 'العلبة تتزحلق، والكيبورد يطلع'),
 (37.32, 'اكتب كلمة Skill بالكومنتات،', 'تنط على الزراير حرف حرف S-K-I-L-L، وآخر زرار يحمر. دي أهم لقطة.', 'آخر ضغطة تقذفها لفوق'),
 (39.29, 'وبأرسلها لك!', 'تطير ناحيتنا شايلة الهدية لحد ما تملا الشاشة.', 'نفس لون البداية، فالإعادة ناعمة')]
ACT = {1: 'المشكلة', 6: 'المفاجأة', 8: 'الرحلة', 15: 'السر', 19: 'الكشف', 23: 'الدعوة'}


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
.p{width:1200px;height:1890px;background:#FFFDF8;padding:36px 44px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:46px repeat(2,1fr);gap:18px 32px;break-after:page;overflow:hidden}
.t{grid-column:1/-1;display:flex;justify-content:space-between;align-items:baseline;font-size:20px}.t b{font:700 38px H;color:#0E4A38}
.c img{width:100%;border-radius:22px;display:block;outline:2px solid #C9CBC4}.h{display:flex;align-items:center;gap:10px;margin:12px 0 6px;font-size:18px}
.h b{background:#0E4A38;color:#fff;border-radius:50%;width:36px;height:36px;display:grid;place-items:center}.h i{font-style:normal;margin-inline-start:auto}
h2{font-size:21px;line-height:1.4;color:#0E4A38;margin-bottom:4px}p{font-size:18px;line-height:1.5}.o{margin-top:4px}.o b{color:#E03A1B}'''
P = [list(range(len(C)))[k:k + 6] for k in range(0, len(C), 6)]
html = '<meta charset=utf8><style>' + face('H', 700, 'ThmanyahSerifDisplay-Bold.otf') + face('G', 700, 'GraphikArabic-Bold.otf') + face('G', 400, 'GraphikArabic-Medium.otf') + CSS + '</style>'
for k, q in enumerate(P):
    html += f'<section class=p><div class=t><b>رحلة فكرة</b><span>صفحة {k + 1} من {len(P)}</span></div>' + ''.join(map(cell, q)) + '</section>'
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
