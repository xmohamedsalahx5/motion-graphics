"""frames.py SRC R OUT: approval stills of the reel, made from the real footage."""
import sys, os, json, numpy as np, cv2, skia; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../engine'); from type_ar import Word
src,R,out=sys.argv[1:4]; W,HH=1080,1920; P=lambda n:H+'/../fonts/private/'+n+'.otf'; LI,MD,BO,SE,SR=P('GraphikArabic-Light'),P('GraphikArabic-Medium'),P('GraphikArabic-Bold'),P('ThmanyahSerifDisplay-Black'),P('ThmanyahSerifDisplay-Regular'); YEL=skia.Color(255,240,20); WH=skia.ColorWHITE; os.makedirs(out,exist_ok=True)
cap=cv2.VideoCapture(src)
def frame(t):
    cap.set(cv2.CAP_PROP_POS_FRAMES,round(t*25)); im=cap.read()[1].astype(np.float32)/255; im=np.clip((im-.5)*1.08+.49,0,1); b=cv2.GaussianBlur(im,(0,0),1.6); im=np.clip(im+.55*(im-b),0,1); return im
def img(a): return skia.Image.fromarray(np.ascontiguousarray((a*255).astype(np.uint8)),colorType=skia.kBGRA_8888_ColorType)
def bgra(im): return np.dstack([im,np.ones(im.shape[:2],np.float32)])
def shot(c,t,box,cx=.42,cy=0,z=1,r=0):   # box x,y,w,h; z = zoom
    im=frame(t); h,w=im.shape[:2]; x,y,bw,bh=box; ch=h/z; cw=ch*bw/bh; x0=np.clip(cx*w-cw/2,0,w-cw); y0=np.clip(cy*h,0,h-ch); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,bw,bh),r,r),True); c.drawImageRect(img(bgra(im)),skia.Rect.MakeXYWH(x0,y0,cw,ch),skia.Rect.MakeXYWH(x,y,bw,bh),skia.SamplingOptions(skia.CubicResampler.CatmullRom())); c.restore()
def pic(c,n,box,a=1):
    c.drawImageRect(skia.Image.open(R+'/'+n+'.png'),skia.Rect.MakeXYWH(*box),skia.SamplingOptions(skia.CubicResampler.CatmullRom()),skia.Paint(Alphaf=a))
def shade(c,y0,y1,a):
    c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y1),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[skia.Color(0,0,0,0),skia.Color(0,0,0,a),skia.Color(0,0,0,0)])))
def word(c,t,f,size,cx,base,col,glow=False,a=1,mx=960):
    w=Word(t,f,size); b=w.path(0).computeTightBounds()
    if b.width()>mx: size*=mx/b.width(); w=Word(t,f,size); b=w.path(0).computeTightBounds()
    p=skia.Path(w.path(0)); p.offset(cx-b.centerX(),base)
    if glow:
        for s,k in((46,.55),(16,.5)): c.drawPath(p,skia.Paint(Color=col,Alphaf=k*a,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s)))
    else: c.drawPath(p,skia.Paint(Color=skia.ColorBLACK,Alphaf=.45*a,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12)))
    c.drawPath(p,skia.Paint(Color=col,Alphaf=a,AntiAlias=True)); return p.computeTightBounds()
def row(c,parts,base,gap=26,cx=540):   # right to left
    ws=[Word(t,f,s) for t,f,s,_,_ in parts]; x=cx+(sum(w.w(0) for w in ws)+gap*(len(ws)-1))/2
    for w,(t,f,s,col,a) in zip(ws,parts):
        p=skia.Path(w.path(0)); p.offset(x,base); c.drawPath(p,skia.Paint(Color=skia.ColorBLACK,Alphaf=.4*a,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10))); c.drawPath(p,skia.Paint(Color=col,Alphaf=a,AntiAlias=True)); x-=w.w(0)+gap
FULL=(0,0,W,HH); CARD=(70,120,940,800); DARK=skia.Color(20,20,22)
def f1(c): shot(c,35.75,FULL,z=1.18,cy=.0); shade(c,900,1700,150); word(c,'كارثة!',SE,300,540,1340,YEL,True)
def f2(c): pic(c,'card',FULL); row(c,[('اللي واخد',LI,78,WH,1)],1335); word(c,'الكريدت كارد',SE,200,540,1540,YEL,True)
def f3(c): shot(c,50.4,FULL,cx=.255,z=1.25,cy=.12); shade(c,900,1800,190); row(c,[('ما هيبقى',LI,76,WH,1),('عنده',LI,76,WH,.55)],1230); word(c,'Financial',BO,190,540,1410,YEL,True); word(c,'Freedom',BO,190,540,1580,WH)
def split(c,t,**k): c.clear(DARK); shot(c,t,CARD,r=56,**k)
def f4(c): split(c,64.9,z=1.5,cx=.40,cy=.03); pic(c,'calendar',(-215,1030,960,853)); word(c,'عليك',LI,76,800,1240,WH); word(c,'700',BO,215,800,1470,YEL,True); word(c,'جنيه',SR,120,800,1610,WH)
def f5(c):
    shot(c,72.2,FULL,z=1.1); shade(c,700,1900,235); row(c,[('لو سددت',MD,80,WH,1),('690',BO,92,WH,1)],1190); word(c,'هو غلبك',SE,250,540,1430,YEL,True)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(140,1560,800,20),10,10),skia.Paint(Color=WH,Alphaf=.22,AntiAlias=True)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(140+800*10/700,1560,800*690/700,20),10,10),skia.Paint(Color=YEL,AntiAlias=True)); word(c,'690 / 700',LI,46,540,1650,WH,a=.8)
def f6(c): split(c,105.6,z=1.5,cx=.42,cy=.03); pic(c,'stairs',(0,985,1080,960)); row(c,[('عمّال',LI,72,WH,.6),('بيغلّي في',LI,72,WH,1)],1040); word(c,'قيمة نفسه',SE,190,540,1215,YEL,True)
def f7(c): pic(c,'clock',FULL); shade(c,1050,1950,215); row(c,[('الساعة 8 هاوصل',LI,70,WH,.65)],1390); word(c,'5 همشي',SE,230,540,1610,YEL,True)
def f8(c):
    split(c,157.6,z=1.5,cx=.42,cy=.03); pic(c,'money',(0,1010,1080,960))
    for t,x,y,s in(('30',235,1400,110),('50',520,1295,130),('60',822,1175,170)): word(c,t,BO,s,x,y,YEL if t=='60' else WH,t=='60')
    row(c,[('الـ',LI,68,WH,1),('20',LI,68,WH,1),('ألف',LI,68,WH,1),('هيبقوا',LI,68,WH,.6)],1010,cx=330,gap=16)
def f9(c): shot(c,167.9,FULL,z=1.12); shade(c,680,1850,225); row(c,[('المهم',MD,84,WH,1)],1175); word(c,'تغلّي نفسك',SE,250,540,1410,YEL,True)
def f10(c):   # block transition: card insert opening over the speaker in tiles
    f3_=skia.Surface(W,HH); shot(f3_.getCanvas(),44.0,FULL); A=f3_.makeImageSnapshot(); B_=skia.Surface(W,HH); f2(B_.getCanvas()); B=B_.makeImageSnapshot(); c.drawImage(A,0,0)
    for x,y,w,h in((0,0,540,640),(540,640,540,640),(0,1280,540,640),(540,1280,300,640)):
        r=skia.Rect.MakeXYWH(x,y,w,h); c.save(); c.clipRect(r); c.drawImage(B,0,0); c.restore()
T=['0:01','0:04','0:11','0:18','0:27','0:43','0:50','1:05','1:10','ترانزيشن']
F=[f1,f2,f3,f4,f5,f6,f7,f8,f9,f10]
sheet=skia.Surface(5*400+6*40,2*(711+90)+60); sc=sheet.getCanvas(); sc.clear(skia.Color(12,12,13))
for i,(f,t) in enumerate(zip(F,T)):
    s=skia.Surface(W,HH); f(s.getCanvas()); im=s.makeImageSnapshot(); im.save(out+'/%02d.png'%(i+1),skia.kPNG)
    x,y=40+(i%5)*440,30+(i//5)*801; sc.save(); sc.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,400,711),26,26),True); sc.drawImageRect(im,skia.Rect.MakeXYWH(x,y,400,711),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); sc.restore(); word(sc,'%d  |  %s'%(i+1,t) if i<9 else t,LI,34,x+200,y+763,WH)
sheet.makeImageSnapshot().save(out+'/storyboard.png',skia.kPNG)
