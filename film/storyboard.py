"""storyboard.py -> out/storyboard.pdf, out/storyboard-N.jpg (captioned pages) and out/animatic.mp4 (the frames on the real voice).
Times are the 27 spoken phrases, measured on the recording."""
import os, subprocess, base64
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
END = 41.2
C = [  # start, spoken words, what moves, how it leaves
 (0.06, 'تخيّل إن عندك فكرة رهيبة…', 'البطل «الفكرة» يقع من فوق، يخبط بتقل ويطلّع موجات، ويفتّح عينيه علينا.', 'المشهد يلف زي لوح ويكشف الأسود'),
 (2.21, 'بس ما تعرف كيف تنفّذها!', 'قدامه درجات أعلى منه. ينط، يخبط، ويقع.', 'الدايرة تتقلب ليموني وتاخد الشاشة'),
 (3.95, 'تحتاج مصمّم؟', 'حرف «ع» 3D ومروحة ألوان بتتفرد والقلم ينزل، وهو بيبص لهم.', 'سحبة كاميرا على الجنب'),
 (5.07, 'ولا موشن ديزاينر؟', 'منحنى حركة يترسم، والبطل يطلع عليه، ونقط الكي فريم تنوّر تحته.', 'سحبة في نفس الاتجاه'),
 (6.38, 'ولا فريق إبداعي كامل؟', 'فريق كامل بالبرانيط ينط واحد ورا التاني لحد ما الشاشة تتزحم.', 'وقفة، والبرانيط تطير لفوق'),
 (8.42, 'وش لو قلت لك إن كل هذا…', 'الأدوات كلها تلف حوالين البطل كأنه مركزها.', 'كلها تتشفط جواه'),
 (10.39, 'يبدأ بمحادثة؟', 'فقاعة شات، والبطل هو النقطة اللي في النص وبينط مع «بيكتب…».', 'الفقاعة تلف وتبقى زرار'),
 (11.86, 'مع شات جي بي تي،', 'لوجو شات جي بي تي على زرار 3D، البطل ينزل عليه، والرسالة تتكتب تحته.', 'ضغطة إرسال'),
 (13.07, 'تقدر تطوّر فكرتك،', 'الماوس يمسك البطل بمربع التحديد ويكبّره، والرقم يعد لحد 278%.', 'المربع يفضل ويبقى ورقة'),
 (14.42, 'وتكتب السكربت.', 'سطور السكربت تتكتب ورا بعض، والبطل بيتابعها بعينيه.', 'الورقة تلف وتكشف الأزرق'),
 (15.61, 'ومع كلود،', 'علامة كلود 3D تنزل بموجات، والبطل فوقها. هنا المزيكا تعلى.', 'العلامة تلف وتجيب اللي بعدها'),
 (16.53, 'تحوّل أفكارك لتصاميم،', 'الأشكال تركب جنب بعض وتبقى تصميم، والبطل يقعد في مكانه.', 'الدايرة تغمق وتبقى ليل'),
 (17.65, 'وحركة،', 'القلم يرسم لفة والبطل يجري عليها، والكلمة تتمط معاه. دي واحدة من كلمتين بس بكشيدة.', 'الكاميرا تدخل جوه اللفة'),
 (18.50, 'وإبداع!', 'الكلمة نفسها معدن 3D، والبطل بينط من حرف لحرف.', 'النور يقفل فجأة'),
 (19.80, 'بس تدري وش السر؟', 'هدوء. علامة استفهام كبيرة، والبطل هو النقطة بتاعتها.', 'البطل يتدحرج، والعين تفتح حواليه'),
 (21.08, 'خيالك…', 'عين كبيرة، والبطل هو البؤبؤ.', 'رمشة'),
 (21.81, 'وذوقك…', 'مروحة الألوان تتفرد وراه، والبيريه ينزل على راسه.', 'المشهد يلف زي لوح'),
 (22.65, 'وطريقتك في توجيه هالأدوات.', 'عصاية تحكم: تميل يمين، البطل يروح يمين.', 'الكاميرا ترجع لورا'),
 (24.67, 'وبالمناسبة… الفيديو اللي قاعد تشوفه الحين،', 'شريط من مشاهد الفيديو نفسه، والبطل بيتمشى على موجة صوتك.', 'الشريط يجري بسرعة'),
 (27.22, 'سوّيته باستخدام كلود.', 'علامة كلود جوه مربع التحديد، والماوس بيظبط حجمها.', 'كل الألوان تنطفي'),
 (28.80, 'وخبرتي فيه؟', 'مشهد رمادي وعادي بالقصد، والبطل باهت وبيبص لنا بإحراج. المزيكا ساكتة.', 'الليموني ينفجر من تحته'),
 (29.92, 'ثلاث ساعات بس!', 'أعلى لحظة: الشاشة ليموني، ورقم 3 يرفعه لفوق، والأشكال تنط حواليه.', 'البطل ينط ناحيتنا'),
 (31.68, 'الحين، أبي أعرف رأيك بالفيديو…', 'يقرّب من الكاميرا ويستنى ردّك.', 'الخلفية تتفتّح من ورا'),
 (33.74, 'علّمني بالكومنتات!', 'كومنتات تطلع ورا بعض، وهو بينط عليها، وخانة فاضية مستنية.', 'سحبة على الجنب'),
 (35.05, 'وإذا تبي الـ Skill اللي استخدمتها في هالفيديو،', 'كارت السكيل يلف ببطء، والبطل بيبص عليه بإعجاب.', 'الكارت يتسحب، والخانة تيجي مكانه'),
 (37.32, 'اكتب كلمة Skill بالكومنتات،', 'Skill تتكتب حرف حرف، والبطل بينط فوق الخانة، والماوس يدوس إرسال. دي أهم لقطة.', 'الضغطة تطيّر الكارت'),
 (39.29, 'وبأرسلها لك!', 'البطل يطير ناحيتنا ومعاه الكارت، ويثبت آخر ثانية.', 'نفس أزرق البداية، فالإعادة ناعمة')]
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
.p{width:1200px;height:1890px;background:#FFFFFF;padding:36px 44px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:46px repeat(2,1fr);gap:18px 32px;break-after:page;overflow:hidden}
.t{grid-column:1/-1;display:flex;justify-content:space-between;align-items:baseline;font-size:20px}.t b{font:700 38px H;color:#2340FF}
.c img{width:100%;border-radius:22px;display:block;outline:2px solid #C9CBC4}.h{display:flex;align-items:center;gap:10px;margin:12px 0 6px;font-size:18px}
.h b{background:#2340FF;color:#fff;border-radius:50%;width:36px;height:36px;display:grid;place-items:center}.h i{font-style:normal;margin-inline-start:auto}
h2{font-size:21px;line-height:1.4;color:#2340FF;margin-bottom:4px}p{font-size:18px;line-height:1.5}.o{margin-top:4px}.o b{color:#E0683F}'''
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
