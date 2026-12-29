"""reel.py SRC R OUT still t,t,.. | part i n : the edited reel (picture). SRC footage, R = folder of objects.py renders."""
import sys, os, re, json, math, subprocess, functools, numpy as np, cv2, skia
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../engine'); from type_ar import Word
SRC,RD,OUT=sys.argv[1:4]; W,HH,FPS=1080,1920,50; P=lambda n:H+'/../fonts/private/'+n+'.otf'; LI,MD,BO,SE=P('GraphikArabic-Light'),P('GraphikArabic-Medium'),P('GraphikArabic-Bold'),P('ThmanyahSerifDisplay-Black')
YEL,WH,BK=skia.Color(255,240,20),skia.ColorWHITE,skia.ColorBLACK; DARK=skia.Color(20,20,22); CUB=skia.SamplingOptions(skia.CubicResampler.CatmullRom()); LIN=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
CUTS=[(float(a),float(b)) for a,b,_ in json.load(open(H+'/cut.json'))]; T0=[0.]; [T0.append(T0[-1]+b-a) for a,b in CUTS]; DUR=T0[-1]
c01=lambda x:min(1.,max(0.,x)); prog=lambda t,a,d:c01((t-a)/d); out=lambda x:1-(1-x)**4; io=lambda x:x*x*x*(x*(6*x-15)+10); lerp=lambda a,b,u:a+(b-a)*u
def back(x): return 1+2.2*(x-1)**3+1.2*(x-1)**2
# ---------- footage
cap=cv2.VideoCapture(SRC); _n=[-99,None]
def srcf(t): j=max(i for i in range(len(CUTS)) if T0[i]<=t+1e-6); return round(min(CUTS[j][0]+t-T0[j],CUTS[j][1]-.04)*25-.25)
def grab(f):
    if f!=_n[0]:
        if 0<f-_n[0]<14: [cap.grab() for _ in range(f-_n[0]-1)]
        else: cap.set(cv2.CAP_PROP_POS_FRAMES,f)
        _n[1]=cap.read()[1]; _n[0]=f
    return _n[1]
_t=lambda im:cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(32,18),interpolation=cv2.INTER_AREA).astype(float).ravel()
REF={k:_t(grab(int(q*25))) for k,q in (('host',32.),('wide',52.),('guest',142.))}
@functools.lru_cache(None)
def kind(f): v=_t(grab(f)); return max(REF,key=lambda k:np.corrcoef(v,REF[k])[0,1])   # read off the picture itself, so a crop can never lag a cut
def footage(t):
    f=srcf(t)
    if kind(f)=='host':   # never show the interviewer: hold the closest frame of the guest
        f=next(srcf(t+d*k/25) for k in range(1,60) for d in (1,-1) if 0<=t+d*k/25<DUR and kind(srcf(t+d*k/25))!='host')
    return grab(f),kind(f)
def cam(c,t,box=(0,0,W,HH),z=1.,cx=.42,cy=0.,r=0.):
    im,kd=footage(t); h,w=im.shape[:2]
    if kd=='wide': cx=.255; z*=1.22; cy=.12
    x,y,bw,bh=box; ch=h/z; cw=ch*bw/bh; x0=min(max(cx*w-cw/2,0),w-cw); y0=min(max(cy*h,0),h-ch); a,b=int(x0),int(y0); q=im[b:int(y0+ch)+2,a:int(x0+cw)+2].astype(np.float32)/255
    q=np.clip((q-.5)*1.08+.49,0,1); g=cv2.GaussianBlur(q,(0,0),1.6); q=np.clip(q+.5*(q-g),0,1); I=skia.Image.fromarray(np.dstack([(q*255).astype(np.uint8),np.full(q.shape[:2],255,np.uint8)]),colorType=skia.kBGRA_8888_ColorType)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,bw,bh),r,r),True); c.drawImageRect(I,skia.Rect.MakeXYWH(x0-a,y0-b,cw,ch),skia.Rect.MakeXYWH(x,y,bw,bh),CUB); c.restore()
@functools.lru_cache(None)
def pic(n): return skia.Image.open(RD+'/'+n+'.png')
def put(c,n,x,y,w,h,a=1,rot=0,s=1,px=.5,py=.5,blur=0):
    c.save(); c.translate(x+w*px,y+h*py); c.rotate(rot); c.scale(s,s); p=skia.Paint(Alphaf=a); 
    if blur>.4: p.setImageFilter(skia.ImageFilters.Blur(0,blur))
    c.drawImageRect(pic(n),skia.Rect.MakeXYWH(-w*px,-h*py,w,h),LIN,p); c.restore()
def shade(c,y0,y1,a): c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y1),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[skia.Color(0,0,0,0),skia.Color(0,0,0,int(a)),skia.Color(0,0,0,0)])))
def bg(c,v=30): c.clear(DARK); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540,820),1150,[skia.Color(v+34,v+34,v+37),skia.Color(12,12,13)])))
# ---------- type
@functools.lru_cache(None)
def glyphs(t,f,size,col,glow):   # word as a picture; origin = right edge on the baseline
    if re.search('[\u0600-\u06ff]',t): t=re.sub(r'\d+',lambda q:q[0][::-1],t)   # shaping runs right to left, digits must not
    w=Word(t,f,size); p=w.path(0); b=p.computeTightBounds(); m=120 if glow else 40; s=skia.Surface(int(b.width()+2*m),int(b.height()+2*m)); c=s.getCanvas(); c.translate(m-b.left(),m-b.top())
    for sg,k in (((46,.5),(15,.5)) if glow else ((12,.6),)): c.drawPath(p,skia.Paint(Color=col if glow else BK,Alphaf=k,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,sg)))
    c.drawPath(p,skia.Paint(Color=col,AntiAlias=True)); return s.makeImageSnapshot(),b.left()-m,b.top()-m,w.w(0),b.centerX(),b.width()
def fit(t,f,size,mx=950):
    w=glyphs(t,f,size,YEL,False)[5]; return size if w<=mx else int(size*mx/w)
def big(c,t,g0,g1,txt,size,base,f=SE,col=YEL,cx=540,kick=()):
    if t<g0-.02 or t>g1+.12: return
    size=fit(txt,f,size,950 if cx==540 else 420); im,l,tp,_,mid,_w=glyphs(txt,f,size,col,col==YEL); u=prog(t,g0-.02,.30); e=out(u); q=prog(t,g1,.12); a=min(1,u*3)*(1-q); s=1+.0*u
    for k in kick:
        if t>=k: s=1+.16*math.exp(-(t-k)*11)
    s*=1+.02*prog(t,g0,2.5); pt=skia.Paint(Alphaf=a); bl=(1-e)*26+q*14
    if bl>.6: pt.setImageFilter(skia.ImageFilters.Blur(bl*.25,bl))
    c.save(); c.translate(cx,base+(1-e)*150-q*30); c.scale(s,s); c.drawImage(im,l-mid,tp,LIN,pt); c.restore()
def row(c,t,g1,items,base,size=76,cx=540,gap=.24,thin=True):   # items (text, time); right to left, each word fades up with its sound
    G=[(glyphs(x,MD if n%2==0 or not thin else LI,size,WH,False),k) for n,(x,k) in enumerate(items)]; tot=sum(g[3] for g,_ in G)+gap*size*(len(G)-1); x=cx+tot/2; q=prog(t,g1,.12)
    for g,k in G:
        u=prog(t,k-.02,.18)
        if u>0:
            e=out(u); pt=skia.Paint(Alphaf=u*(1-q)); bl=(1-e)*9
            if bl>.5: pt.setImageFilter(skia.ImageFilters.Blur(bl,bl))
            c.drawImage(g[0],x+g[1],base+g[2]+(1-e)*24-q*18,LIN,pt)
        x-=g[3]+gap*size
# captions over the speaker: (start, end, white words, yellow lines[(text,time,size,font,colour)])
CAP=[(0,1.98,[],[('كارثة!',0,310)]),
(4.78,6.2,[('عن',4.78),('ميعاد',4.95)],[('تسديده',5.25,260),('100%',5.72,190,BO,WH)]),
(6.3,7.32,[('اعرف',6.3),('إن',6.5),('ده',6.62)],[]),(7.41,8.72,[('عمره',7.41),('في',7.66),('حياته',7.76)],[('ما هيوصل',8.04,250)]),(8.8,9.42,[],[('لأي حاجة',8.8,260)]),
(9.5,12.5,[('عمره',9.5),('في',9.9),('حياته',10.15),('ما',10.75),('هيبقى',10.95),('عنده',11.35)],[('Financial',11.72,185,BO),('Freedom',12.2,185,BO,WH)]),
(27.0,27.62,[],[('هو غلبك',27.15,270)]),(27.72,29.28,[('وبعدها',99)],[('هيقوى عليك',27.76,240)]),(29.5,31.2,[('عمرك',29.55)],[('ما هتغلبه',30.1,265)]),
(31.3,32.72,[('النهاردة',31.3),('لو',31.8),('حتى',32.0)],[('بياخد',32.5,250)]),(32.8,33.5,[],[('20 ألف',32.86,270)]),(33.52,34.12,[('بيصرفهم',33.52)],[('كلهم',33.86,270)]),(34.16,34.8,[('ويبقى',34.16)],[('شاطر',34.5,280)]),
(37.95,39.45,[('بيتعلم',38.2),('منها',38.56)],[('كل يوم',38.8,280)]),
(46.66,49.2,[('مثلًا',47.8),('أنا',48.05),('داخل',48.25),('في',48.5)],[('مصنع',48.68,290)]),
(52.55,53.72,[('هرجع',52.98)],[('بيتنا',53.35,280)]),(54.15,55.34,[('هقعد',54.18),('على',54.42),('القهوة',54.56)],[('هلعب طاولة',54.88,240)]),
(55.44,57.2,[('ده',56.4),('بقى',56.52),('حتى',56.66),('لو',56.8)],[('حوّش',56.92,280)]),(57.28,58.7,[],[('10 آلاف',57.3,270),('من الـ20 ألف',57.9,120,MD,WH)]),
(58.8,59.96,[('مش',58.84),('هيبقى',58.98),('عنده',59.3)],[('Freedom',59.6,200,BO)]),
(60.04,61.98,[('بس',60.04),('عمّال',60.25)],[('بيغلّي',60.6,250),('في تمنه',61.0,190,SE,WH)]),
(66.88,68.85,[('مش',66.9),('شرط',67.15)],[('تحوّش',67.85,280)]),(68.95,71.5,[('المهم',68.95)],[('تغلّي نفسك',70.57,265)]),(71.6,73.35,[('أو',71.6)],[('تحوّش',71.76,270)]),(73.4,75.5,[('أو',99),('كومبو',73.4)],[('ما بينهم كلهم',73.8,240)])]
def captions(c,t):
    for a,b,w,y in CAP:
        if a-.05<=t<=b+.12:
            w=[q for q in w if q[1]<90]; n=len(y); base=1390 if n<2 else 1330; base-=60*('بيغلّي'==y[0][0] if y else 0); k=min(prog(t,a,.2),1-prog(t,b,.12)); shade(c,760,1840,200*k)
            if w:
                if len(w)>4: row(c,t,b,w[:3],base-300,74,thin=False); row(c,t,b,w[3:],base-205,74,thin=False)
                else: row(c,t,b,w,base-232 if y else base-60,82 if y else 110,thin=False)
            for i,q in enumerate(y): txt,k,s=q[:3]; big(c,t,k,b,txt,s,base+i*(170 if q[-2:]==(MD,WH) else 190 if q[-1]==BO or 'Fin' in y[0][0] else 235),*(q[3:]),kick=(.86,1.52) if txt=='كارثة!' else ())
# ---------- inserts
def i_card(c,t):
    a=1.98; bg(c); d=t-a; e=out(prog(t,a,.7)); c.save(); c.translate(540,690+(1-e)*760+14*math.sin(d*1.5)); c.rotate(lerp(38,-3,e)+2.2*math.sin(d*1.1)); s=lerp(1.5,1.22,e)*(1+.03*d); c.scale(s,s)
    c.drawRect(skia.Rect.MakeXYWH(-330,300,660,60),skia.Paint(Color=BK,Alphaf=.55,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,50))); c.drawImageRect(pic('cardonly'),skia.Rect.MakeXYWH(-540,-480,1080,960),LIN,skia.Paint())
    x=prog(t,3.0,.9)*1500-750   # a glint passes over the card
    c.restore(); b=3.88; row(c,t,b,[('اللي',2.97),('أخّر',3.12)],1290,84); big(c,t,2.0,b,'الكريدت كارد',205,1490); row(c,t,4.74,[('ده',3.93)],1290,90); big(c,t,4.05,4.74,'يوم',320,1540)
def i_fall(c,t):
    k=prog(t,15.15,1.15); n=min(15,int(k*15.99)); hit=t-16.3; s=1.12+.03*(t-13)+(.05*math.exp(-hit*9) if hit>0 else 0); dx,dy=((16*math.exp(-hit*8)*math.sin(hit*70),22*math.exp(-hit*8)*math.cos(hit*61)) if hit>0 else (0,0))
    c.clear(BK); c.save(); c.translate(540+dx,960+dy); c.scale(s,s); im=pic('fall%02d'%n); c.drawImageRect(im,skia.Rect.MakeXYWH(-540,-1180,1080,1920),LIN,skia.Paint()); c.drawRect(skia.Rect.MakeXYWH(-540,730,1080,400),skia.Paint(Color=skia.Color(120,120,120)))
    c.restore()
    if hit>0:
        for i in range(12): a=math.pi*(i+.5)/12; r=lerp(120,620,out(c01(hit/.8))); c.drawCircle(480-r*math.cos(a),1330-60*math.sin(a)*(1+hit),34+60*c01(hit),skia.Paint(Color=skia.Color(190,190,190),Alphaf=.30*(1-c01(hit/.85)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26)))
    shade(c,960,1950,235); row(c,t,14.25,[('معمول',13.5),],1275,84); big(c,t,13.9,15.1,'عشان تغلبه',235,1490)
    row(c,t,16.2,[('لو',15.2)],1265,84); big(c,t,15.4,16.24,'غلبك',290,1500); big(c,t,16.31,17.26,'باي باي',300,1520)
def i_690(c,t):
    bg(c,16); a=23.88; put(c,'cardonly',0,130-20*(t-a),1080,960,.34,rot=-6+1.5*(t-a),s=1.25); up=out(prog(t,a+.05,.95)); dn=io(prog(t,26.0,.5)); v=700*up-10*dn; col=WH if dn<.02 else YEL
    s=str(int(round(v))); f=glyphs(s,BO,360,col,col==YEL); k=1+.12*math.exp(-max(0,t-26.5)*9)*(t>26.5); c.save(); c.translate(540,1010); c.scale(k,k); c.drawImage(f[0],f[1]-f[4],f[2],LIN,skia.Paint()); c.restore()
    L=150; wd=780; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(L,1130,wd,34),17,17),skia.Paint(Color=WH,Alphaf=.18,AntiAlias=True)); x=wd*up-wd*.055*dn; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(L+wd-x,1130,x,34),17,17),skia.Paint(Color=YEL,AntiAlias=True))
    row(c,t,25.72,[('سددهم',24.5),('كلهم',24.9)],1340,96); row(c,t,27,[('لو',25.84),('سددت',26.0)],1340,96)
    if t>26.5: row(c,t,27,[('ناقص',26.55),('10',26.65),('جنيه',26.75)],1450,58)
def man(c,x,y,h,a=1,sq=0): put(c,'stand',x-h/2*.5,y-h*.815,h*.5,h,a,s=1,py=.815)
def i_tower(c,t):
    bg(c); n=5; TT=[34.9,35.35,35.85,36.4,36.95]; up=sum(io(prog(t,k,.26)) for k in TT); H0=112; base=1130; k=1+.02*(t-34.8); c.save(); c.translate(540,900); c.scale(k,k); c.translate(-540,-900)
    c.drawOval(skia.Rect.MakeXYWH(250,base-20,580,110),skia.Paint(Color=BK,Alphaf=.5,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,24)))
    for i,k_ in enumerate(TT):   # blocks are pushed in from the sides, the man rides up on top
        u=out(prog(t,k_,.3)); 
        if t>=k_: d=(1 if i%2 else -1)*(1-u)*900; put(c,'cube',540-230+d+(-1)**i*7,base-260-H0*i,460,460,1)
    man(c,540,base+36-H0*up,400); c.restore()
    row(c,t,35.75,[('لأنه',34.84),],1330,84); big(c,t,35.1,35.82,'بيبني نفسه',230,1530); big(c,t,36.0,37.9,'Invest',230,1470,BO); row(c,t,37.9,[('في',36.55),('نفسه',36.68)],1600,88)
def i_360(c,t):
    bg(c); a=39.5; k=1+.03*(t-a); c.translate(540,960); c.scale(k,k); c.translate(-540,-960); u=io(prog(t,39.75,1.15)); cx,cy=540,690; rx,ry=390,150; man(c,cx,cy+70,560)
    p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx-rx,cy-ry+60,cx+rx,cy+ry+60),90,359.9*max(u,.001)); q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(cx-rx,cy-ry+60,cx+rx,cy+ry+60)); st=lambda col,w,al,b=0: skia.Paint(Color=col,Alphaf=al,AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b) if b else None)
    c.drawPath(q,st(WH,5,.18)); c.drawPath(p,st(YEL,26,.5,18)); c.drawPath(p,st(YEL,14,1))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0,0,W,cy+60)); man(c,cx,cy+70,560); c.restore()
    an=math.radians(90+360*u); X,Y=cx+rx*math.cos(an),cy+60+ry*math.sin(an); c.drawCircle(X,Y,24,skia.Paint(Color=WH,AntiAlias=True))
    row(c,t,42.1,[('وعامل',39.5),('مركز',39.7)],1120,84); g=glyphs('%d°'%round(360*u),BO,300,YEL,True); c.drawImage(g[0],540+g[1]-g[4],1375+g[2],LIN,skia.Paint(Alphaf=prog(t,39.75,.15))); row(c,t,42.1,[('في',41.2),('شغلانته',41.36)],1510,90)
def i_clock(c,t):
    a=49.27; s=1.17+.03*(t-a); c.save(); c.translate(540,960); c.scale(s,s); c.translate(-540,-960); put(c,'face',0,-140,W,HH); u=io(prog(t,50.5,1.05)); X,Y=.5085*W,.5135*HH-140; pend=2.2*math.exp(-max(0,t-51.55)*7)*math.sin((t-51.55)*40)*(t>51.55)
    for n,ang in(('hour',240+270*u+pend),('minute',360*9*u+pend*2)):
        c.save(); c.translate(X,Y); c.rotate(ang); c.translate(-X,-Y); put(c,n,0,-140,W,HH); c.restore()
    c.restore(); shade(c,900,2000,245); row(c,t,50.5,[('الساعة',49.32)],1290,84); big(c,t,49.6,50.5,'8 هاوصل',250,1500); row(c,t,52.45,[('الساعة',50.9)],1290,84); big(c,t,51.35,52.45,'5 همشي',260,1500)
# ---------- split scenes: the speaker shrinks into a card, the drawing lives under it
CARD=(70,120,940,800)
def split(c,t,a,b,z1=1.5,cx=.42):
    u=io(prog(t,a,.42))*(1-io(prog(t,b-.34,.34))); c.clear(DARK); return u
def card_on(c,t,u,z0=1.1):
    if 65.6<t<67: z0,u_=1.62,u
    cam(c,t,tuple(lerp(p,q,u) for p,q in zip((0,0,W,HH),CARD)),lerp(z0,1.63 if 65.6<t<67 else 1.5,u),lerp(.42,.415,u),.03*u,56*u)
def s_cal(c,t):
    a,b=17.26,23.88; u=split(c,t,a,b); e=back(prog(t,20.5,.5)) if t>20.5 else 0; mid=lerp(540,805,io(prog(t,20.35,.45)))
    if t>20.45: sw=7*math.exp(-(t-20.5)*2.6)*math.sin((t-20.5)*9); put(c,'calendar',-215,1030-(1-e)*-1000,960,853,u,rot=sw,py=.08)
    q=out(prog(t,17.35,.6)); o=io(prog(t,20.3,.4)); put(c,'cardonly',70,940+(1-q)*500+o*900,940,836,.55*u,rot=lerp(16,-3,q)+20*o+(t-17.3)) if o<1 else None
    big(c,t,19.38,b-.3,'700',215,1450,BO,YEL,mid if t>20.35 else 541); row(c,t,b-.3,[('عليك',18.3)],1210,84,mid); row(c,t,b-.3,[('جنيه',19.72)],1600,96,mid)
    card_on(c,t,u)
def s_stairs(c,t):
    a,b=42.1,46.62; u=split(c,t,a,b); e=out(prog(t,a+.15,.55)); y=985+(1-e)*500; put(c,'steps',0,y,1080,960,u); hop=[43.0,43.6,44.2,44.8,45.4]; k=sum(io(prog(t,h,.36)) for h in hop); hp=sum(math.sin(math.pi*prog(t,h,.36)) for h in hop)*26
    dx,dy=105.5,-60; k0=k-2.6; put(c,'man',dx*k0,y+dy*k0-hp,1080,960,u); g=1+.0*k
    row(c,t,44.85,[('عمّال',42.1),('بيغلّي',42.9),('في',43.9)],1040,74); big(c,t,44.2,44.88,'قيمة نفسه',190,1215); row(c,t,b-.3,[('وقيمته',44.96),('السوقية',45.3)],1040,74); big(c,t,45.65,b-.3,'بتزيد',210,1215); card_on(c,t,u)
def s_money(c,t):
    a,b=62.02,66.83; u=split(c,t,a,b)
    for i,(k,txt,x,y,s) in enumerate(((63.45,'30',235,1405,115),(64.15,'50',520,1300,140),(64.8,'60',822,1180,185))):
        if t>k-.1:
            e=back(prog(t,k-.1,.42)); n='money%d'%i; c.save(); c.clipRect(skia.Rect.MakeLTRB(0,960,W,1920)); fl=1010+[.655,.64,.625][i]*960; c.translate(0,fl); c.scale(1,max(.02,e)); c.translate(0,-fl); put(c,n,0,1010,1080,960,min(1,u*1.2)*min(1,prog(t,k-.1,.08))); c.restore(); big(c,t,k,b-.3,txt,s,y,BO,YEL if i==2 else WH,x)
    big(c,t,62.3,63.2,'20 ألف',270,1420); row(c,t,65.5,[('هيبقوا',63.12)],1040,76,cx=330); row(c,t,b-.3,[('هيبقى',65.72),('عنده',65.95)],1035,72,cx=300); big(c,t,66.05,b-.3,'surplus',120,1165,BO,YEL,300)
    card_on(c,t,u)
# ---------- shots
def g(z0,z1,punch=()):
    def f(c,t,a,b):
        z=lerp(z0,z1,(t-a)/(b-a))
        for k,v in punch: z+=v*out(prog(t,k,.22))
        sh=sum(9*math.exp(-(t-k)*12)*math.sin((t-k)*75) for k in(0,.86,1.52) if a==0 and t>=k); c.save(); c.translate(sh,-sh*.6); cam(c,t,(-12,-12,W+24,HH+24),z); c.restore(); captions(c,t)
    return f
ins=lambda fn:(lambda c,t,a,b:fn(c,t))
SH=[(0,g(1.08,1.12,((.86,.12),(1.52,.14))),''),(1.98,ins(i_card),'T'),(4.76,g(1.04,1.10,((7.41,.10),(8.8,.14))),'T'),(9.74,g(1.0,1.1,((11.72,.08),)),'P'),(13.0,ins(i_fall),'T'),(17.26,ins(s_cal),'P'),(23.88,ins(i_690),'T'),(26.9,g(1.12,1.18,((27.76,.10),)),'T'),(29.44,g(1.05,1.18),'P'),(31.24,g(1.02,1.10,((32.86,.10),(33.86,.08))),'P'),(34.82,ins(i_tower),'T'),(37.9,g(1.1,1.18,((38.8,.08),)),'T'),(39.5,ins(i_360),'T'),(42.1,ins(s_stairs),'P'),(46.62,g(1.04,1.14,((48.68,.10),)),'P'),(49.27,ins(i_clock),'T'),(52.5,g(1.0,1.12,((54.88,.08),)),'T'),(55.42,g(1.05,1.12,((56.92,.08),(57.3,.08))),'P'),(58.78,g(1.05,1.12),'P'),(60.0,g(1.04,1.12,((60.6,.08),)),'P'),(62.02,ins(s_money),'P'),(66.83,g(1.5,1.55),'P'),(68.9,g(1.06,1.2,((70.57,.14),(73.8,.08))),'P')]
TILES=[(0,0,540,640,0),(540,640,540,640,.05),(0,1280,540,640,.10),(540,0,540,640,.13),(0,640,540,640,.17),(540,1280,540,640,.21)]; TD=.42
def scene(c,i,t): c.save(); SH[i][1](c,t,SH[i][0],SH[i+1][0] if i+1<len(SH) else DUR); c.restore()
def frame(c,t):
    i=max(j for j in range(len(SH)) if SH[j][0]<=t+1e-6)
    d=t-SH[i][0]
    if SH[i][2]=='T' and d<TD:
        s=skia.Surface(W,HH); scene(s.getCanvas(),i,t); new=s.makeImageSnapshot(); q=SH[i][0]-.02; s2=skia.Surface(W,HH); scene(s2.getCanvas(),i-1,q); c.drawImage(s2.makeImageSnapshot(),0,0)
        for n,(x,y,w,h,k) in enumerate(TILES):
            u=io(prog(d,k,.21))
            if u<=0: continue
            r=[skia.Rect.MakeXYWH(x,y,w*u,h),skia.Rect.MakeXYWH(x,y+h*(1-u),w,h*u),skia.Rect.MakeXYWH(x+w*(1-u),y,w*u,h),skia.Rect.MakeXYWH(x,y,w,h*u)][n%4]; z=1+.12*(1-u); c.save(); c.clipRect(r); c.translate(540,960); c.scale(z,z); c.translate(-540,-960); c.drawImage(new,0,0,LIN); c.restore()
    else: scene(c,i,t)
    if t>DUR-.12: c.drawPaint(skia.Paint(Color=BK,Alphaf=prog(t,DUR-.12,.11)))
def main():
    if sys.argv[4]=='kinds':
        p=None
        for k in range(int(DUR*FPS)):
            q=kind(srcf(k/FPS)); i=max(j for j in range(len(SH)) if SH[j][0]<=k/FPS+1e-6)
            if q!=p: print('%.2f %s (shot from %.2f)'%(k/FPS,q,SH[i][0])); p=q
    elif sys.argv[4]=='still':
        for x in sys.argv[5].split(','): s=skia.Surface(W,HH); frame(s.getCanvas(),float(x)); s.makeImageSnapshot().save(OUT+'/k%06.2f.png'%float(x),skia.kPNG)
    elif sys.argv[4]=='part':
        i,n=int(sys.argv[5]),int(sys.argv[6]); N=int(DUR*FPS); a,b=N*i//n,N*(i+1)//n; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','%dx%d'%(W,HH),'-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',OUT+'/p%03d.mp4'%i],stdin=subprocess.PIPE); s=skia.Surface(W,HH)
        for k in range(a,b): cv=s.getCanvas(); cv.save(); cv.clear(BK); frame(cv,k/FPS); cv.restore(); p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait()
if __name__=='__main__': main()
