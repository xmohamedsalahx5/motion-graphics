"""pro.py SRC MATTE OUT still t,t | part i n : opening of the reel rebuilt as connected scenes with a real camera, depth and motion blur."""
import sys, math, os, subprocess, functools, numpy as np, cv2, skia
import reel as Q
from reel import *
MT=sys.argv[2]; END=18.3; F=1600.; R_=math.radians; INK=skia.Color(18,18,20); RED=skia.Color(236,44,36); PAPER=skia.Color(240,237,228); GREY=skia.Color(150,147,140); rgba=skia.Color; rr=lambda x,y,w,h,r:skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)
def pt(col,a=1.,blur=0,stroke=0,round=True):
    p=skia.Paint(Color=col,AntiAlias=True); p.setAlphaf(a*skia.ColorGetA(col)/255)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap if round else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
# ---------- easing: every move leaves fast and settles long, nothing ever fully stops
def eio(x,k=3.2): x=c01(x); return x**k/(x**k+(1-x)**k)
def spring(t,a,f=2.6,d=6.): x=t-a; return 0. if x<=0 else 1-math.exp(-d*x)*(math.cos(2*math.pi*f*x)+d/(2*math.pi*f)*math.sin(2*math.pi*f*x))
def keys(t,K,k=3.2):   # [(time, value or tuple)]: eased between keys
    if t<=K[0][0]: return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b: e=eio((t-a)/(b-a),k); return tuple(lerp(p,q,e) for p,q in zip(u,v)) if isinstance(u,tuple) else lerp(u,v,e)
    return K[-1][1]
hit=lambda t,a,k=9: math.exp(-(t-a)*k) if t>=a else 0.
def shake(t,hits,amp=26): return tuple(sum(amp*g*hit(t,a,9)*math.sin((t-a)*w+q) for a,g in hits) for w,q in((71,0),(57,1)))
# ---------- a small 3D stage: flat pictures placed anywhere in space, seen through one camera
def rot(x,y,z):
    cx,sx,cy,sy,cz,sz=[f(R_(v)) for v in(x,y,z) for f in(math.cos,math.sin)]; return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
class Cam:
    def __init__(s,x=0,y=0,z=0,rx=0,ry=0,rz=0): s.p=np.array([x,y,z],float); s.R=rot(rx,ry,rz).T
    def m(s,p,r=(0,0,0),k=1.,n=0.):   # screen matrix for a plane at p, turned by r, scaled k, lifted n along its own normal
        A=rot(*r); o=s.R@(np.array(p,float)+A@np.array([0,0,n])-s.p); a,b=s.R@A[:,0]*k,s.R@A[:,1]*k; H=np.array([[540*a[2]+F*a[0],540*b[2]+F*b[0],540*(F+o[2])+F*o[0]],[960*a[2]+F*a[1],960*b[2]+F*b[1],960*(F+o[2])+F*o[1]],[a[2],b[2],F+o[2]]]); 
        if F+o[2]<60: return None
        H/=H[2,2]; M=skia.Matrix(); M.setAll(*H.ravel()); return M
def at(c,cam,p,fn,r=(0,0,0),k=1.,n=0.):
    M=cam.m(p,r,k,n)
    if M is None: return
    c.save(); c.concat(M); fn(c); c.restore()
@functools.lru_cache(None)
def surf(name,w,h,ss=2):   # drawn once, big, then only moved
    s=skia.Surface(int(w*ss),int(h*ss)); c=s.getCanvas(); c.scale(ss,ss); DRAW[name](c,w,h); return s.makeImageSnapshot()
def img(c,i,w,h,a=1.,blur=0): 
    p=skia.Paint(Alphaf=a,AntiAlias=True)
    if blur: p.setImageFilter(skia.ImageFilters.Blur(blur,blur))
    c.drawImageRect(i,skia.Rect.MakeXYWH(-w/2,-h/2,w,h),LIN,p)
def txt(c,t,f,size,col,x=0,y=0,al='c',a=1.,ls=None):   # plain centred word
    im,l,tp,w,mid,_=flat(t,f,size,col); c.drawImage(im,x+l-(mid if al=='c' else 0 if al=='r' else mid-_/2 if False else mid-_ / 2),y+tp,LIN,skia.Paint(Alphaf=a))
@functools.lru_cache(None)
def flat(t,f,size,col):
    if re.search('[\u0600-\u06ff]',t): t=re.sub(r'\d+',lambda q:q[0][::-1],t)
    w=Word(t,f,size); p=w.path(0); b=p.computeTightBounds(); s=skia.Surface(int(b.width()+12),int(b.height()+12)); c=s.getCanvas(); c.translate(6-b.left(),6-b.top()); c.drawPath(p,pt(col)); return s.makeImageSnapshot(),b.left()-6,b.top()-6,w.w(0),b.centerX(),b.width()
# ---------- drawn once: the card, the coin, the calendar, paper
CW,CH=860,542
def d_card(c,w,h):
    c.clipRRect(rr(0,0,w,h,38),True); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(w,h)],[rgba(58,58,64),rgba(20,20,23),rgba(10,10,12),rgba(38,38,43)],[0,.42,.7,1])))
    for i in range(46): p=skia.Path(); p.moveTo(-40,h*.2+i*13); p.cubicTo(w*.3,h*.2+i*13-190+i*3,w*.6,h*.2+i*13+170-i*4,w+40,h*.1+i*11); c.drawPath(p,pt(rgba(255,255,255,17),stroke=1.2))
    c.drawCircle(w*.98,h*1.02,330,pt(YEL)); c.drawCircle(w*.98,h*1.02,252,pt(rgba(14,14,16))); c.drawCircle(w*.98,h*1.02,196,pt(YEL,.9)); c.drawCircle(w*.98,h*1.02,140,pt(rgba(14,14,16)))
    c.drawRRect(rr(66,176,128,98,18),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(66,176),(194,274)],[rgba(255,236,160),rgba(206,160,60),rgba(250,222,130)])))
    for a in((66,208,110,208),(66,242,110,242),(150,208,194,208),(150,242,194,242)): c.drawLine(*a,pt(rgba(90,62,10),stroke=2.5))
    c.drawRRect(rr(110,192,40,66,10),pt(rgba(90,62,10),stroke=2.5))
    for i in range(4): p=skia.Path(); p.addArc(skia.Rect.MakeXYWH(196-i*15+10,225-i*15-14,28+i*30,28+i*30),-48,96); c.drawPath(p,pt(rgba(235,235,238),stroke=5.5))
    txt(c,'credit card',BO,50,WH,66,96,'l'); x=66
    for g_ in('5019','7000','2505','0690'):
        for dx,co in((2.5,rgba(0,0,0)),(-1.2,rgba(255,255,255)),(0,rgba(206,206,212))): txt(c,g_,MD,54,co,x+dx,352+dx,'l')
        x+=162
    txt(c,'VALID THRU',MD,16,rgba(170,170,176),66,418,'l'); txt(c,'12/29',MD,34,rgba(226,226,230),66,458,'l'); c.drawRRect(rr(1.5,1.5,w-3,h-3,37),pt(rgba(255,255,255,70),stroke=2.5))
def d_you(c,w,h):
    c.clipRRect(rr(0,0,w,h,38),True); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(w,h)],[rgba(255,250,120),rgba(255,236,20),rgba(240,205,0)])))
    for i in range(14): c.drawCircle(w*.16,h*1.1,120+i*52,pt(rgba(18,18,20,20),stroke=9))
    c.drawRRect(rr(60,96,250,350,30),pt(INK)); c.drawCircle(185,222,62,pt(YEL)); c.save(); c.clipRRect(rr(60,96,250,350,30),True); c.drawOval(skia.Rect.MakeXYWH(72,312,226,260),pt(YEL)); c.restore(); txt(c,'إنت',SE,230,INK,570,330)
    for i,ww in enumerate((330,220)): c.drawRRect(rr(400,390+i*34,ww,16,8),pt(INK,.35))
    c.drawRRect(rr(2,2,w-4,h-4,36),pt(rgba(255,255,255,150),stroke=3))
def d_coin(c,w,h):
    r=w/2; c.drawCircle(r,r,r-2,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,0),(w,h)],[rgba(255,248,140),rgba(255,226,10),rgba(214,168,0)]))); c.drawCircle(r,r,r*.8,pt(rgba(150,112,0),stroke=5)); c.drawCircle(r+2,r+2,r*.8,pt(rgba(255,255,220,150),stroke=2)); txt(c,'ج',SE,int(w*.52),rgba(120,88,0),r,r*1.18)
def d_paper(c,w,h):
    c.clear(PAPER); n=np.random.default_rng(3).normal(0,5,(h//2,w//2)); n=cv2.resize(cv2.GaussianBlur(n,(0,0),.8)*2.2,(w,h)); a=np.zeros((h,w,4),np.uint8); a[...,3]=np.clip(np.abs(n),0,26); a[...,:3]=0; c.drawImage(skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType),0,0)
def d_cal(c,w,h):
    c.drawRRect(rr(0,0,w,h,44),pt(WH)); c.save(); c.clipRRect(rr(0,0,w,h,44),True); c.drawRect(skia.Rect.MakeXYWH(0,0,w,150),pt(INK)); c.restore(); txt(c,'مايو',SE,104,YEL,w-60,104,'r'); 
    for i in range(2): c.drawRRect(rr(60+i*70,54,46,46,23),pt(WH,.16)); 
    for d in range(1,32):
        x,y=cell(d); txt(c,str(d),MD,46,INK if d>=25 else GREY,x+w/2,y+h/2+17)
        if d<25: c.drawLine(x+w/2-26,y+h/2+22,x+w/2+26,y+h/2-22,pt(rgba(150,147,140),.6,stroke=3))
def cell(d): i=d+3; return (3-i%7)*124,(i//7)*124-600/2+118   # right-to-left week, relative to the board centre
DRAW=dict(card=d_card,you=d_you,coin=d_coin,paper=d_paper,cal=d_cal); 
def slab(c,cam,p,r,name='card',k=1.,w=CW,h=CH,th=13,edge=rgba(64,64,70),sh=None,a=1.):   # a card with thickness, a moving reflection and a soft shadow
    if sh is not None: at(c,cam,(p[0]+sh*.22,p[1]+sh*.34,p[2]+sh),lambda c:c.drawRRect(rr(-w/2,-h/2,w,h,40),pt(BK,.34,blur=26+sh*.10)),r,k)
    A=rot(*r); N=cam.R@A[:,2]; front=(cam.R@(np.array(p,float)-cam.p)+np.array([0,0,F]))@N>0
    for i in range(6): at(c,cam,p,lambda c:c.drawRRect(rr(-w/2,-h/2,w,h,38),pt(edge)),r,k,(1 if front else -1)*th*(1-i/6.))
    im=surf(name,w,h); g=(r[1]*1.7+r[0]*1.2+r[2]*.6)/60
    def face(c):
        img(c,im,w,h); c.save(); c.clipRRect(rr(-w/2,-h/2,w,h,38),True); x=((g+.35)%1.6-.8)*w*1.5; W2=skia.Color(255,255,255,0)
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(x-230,-150),(x+230,150)],[W2,rgba(255,255,255,70 if name=='card' else 120),rgba(255,255,255,16),rgba(255,255,255,46),W2],[0,.4,.55,.7,1]))); c.restore()
    if front: at(c,cam,p,face,r,k)
def coin(c,cam,p,r,k=1.,blur=0,sh=None):
    if sh: at(c,cam,(p[0]+sh*.22,p[1]+sh*.34,p[2]+sh),lambda c:c.drawCircle(0,0,72,pt(BK,.28,blur=22)),r,k)
    for i in range(6): at(c,cam,p,lambda c:c.drawCircle(0,0,78,pt(rgba(176,132,0))),r,k,(i-2.5)*4)
    fr=cam.R@rot(*r)[:,2]; at(c,cam,p,lambda c:(c.scale(-1 if fr[2]>0 else 1,1),img(c,surf('coin',160,160),160,160,blur=blur)),r,k,11 if fr[2]>0 else -11)
# ---------- the speaker as two layers, so things can pass between him and the room
@functools.lru_cache(None)
def room(kd): return cv2.GaussianBlur(cv2.resize(cv2.imread(MT+'/room_%s.png'%kd),(2560,1440),interpolation=cv2.INTER_CUBIC),(0,0),3).astype(np.float32)/255
@functools.lru_cache(6)
def layers(f):   # the frame, him alone with the room's colour taken out of his edges, the thin rim that catches light, and his soft shadow
    im=Q.grab(f); kd=Q.kind(f); y=cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb); soft=im.shape[0]<1000; y[...,0]=cv2.bilateralFilter(y[...,0],5,9 if soft else 5,3 if soft else 1.5); y[...,1:]=cv2.GaussianBlur(cv2.medianBlur(y[...,1:],5 if soft else 3),(0,0),1.2 if soft else .8); q=cv2.resize(cv2.cvtColor(y,cv2.COLOR_YCrCb2BGR),(2560,1440),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; g=cv2.GaussianBlur(q,(0,0),2.2); q=np.clip(q+(.30 if soft else .22)*(q-g),0,1); gr=lambda x:np.clip((x-.5)*1.1+.49,0,1)
    a=cv2.imread(MT+'/%05d.png'%f,0); has=a is not None; a=np.zeros((1440,2560),np.uint8) if a is None else a; a=a.astype(np.float32)/255; A=a[...,None]
    if has: e=((a>.01)&(a<.985))[...,None]; F=np.where(e,np.clip((q-(1-A)*room(kd))/np.maximum(A,.12),0,1),q); inner=cv2.blur(q*(A>.95),(15,15))/np.maximum(cv2.blur((a>.95).astype(np.float32),(15,15)),.02)[...,None]; k=np.clip((.75-A)/.6,0,1); F=np.where(e,F*(1-k)+np.minimum(inner,1)*k,F); F=gr(F)
    else: F=gr(q)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA),(0,0),7),(2560,1440)); rim=a*np.clip(1-b,0,1)*1.5; q=gr(q)
    mk=lambda x:skia.Image.fromarray(x.copy(),colorType=skia.kBGRA_8888_ColorType); full=mk(np.dstack([(q*255).astype(np.uint8),np.full(q.shape[:2],255,np.uint8)])); man=mk(np.dstack([(F*A*255).astype(np.uint8),(a*255).astype(np.uint8)])); r8=(np.clip(rim,0,1)*255).astype(np.uint8); rimI=mk(np.dstack([r8]*4)); sh=cv2.GaussianBlur(cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA),(0,0),9); s8=(sh*255).astype(np.uint8); return full,man,kd,rimI,mk(np.dstack([s8*0]*3+[s8]))
def who(c,t,z=1.1,dx=0,dy=0,rz=0,behind=None,dim=1.,sat=1.,zb=None):
    f=Q.srcf(t)
    if Q.kind(f)=='host': f=next(g for d in range(1,50) for g in (Q.srcf(max(0,t-d/25)),Q.srcf(t+d/25)) if Q.kind(g)!='host')   # never the interviewer, not even for one frame
    full,man,kd,rim,shd=layers(f); cx,cy=(.42,.0) if kd=='guest' else(.255,.12); z=z*(1 if kd=='guest' else 1.22); h=1440.
    def lay(im,z,p,c=c,q=CUB,ds=1.):
        ch=h/z; cw=ch*W/HH; x0=min(max(cx*2560-cw/2,0),2560-cw); y0=min(max(cy*h,0),h-ch); c.drawImageRect(im,skia.Rect.MakeXYWH(x0*ds,y0*ds,cw*ds,ch*ds),skia.Rect.MakeXYWH(0,0,W,HH),q,p)
    c.save(); c.translate(540+dx,960+dy); c.rotate(rz); k=1+.035*(abs(rz)>.01 or abs(dx)<60 and abs(dx)+abs(dy)>1); c.scale(k,k); c.translate(-540,-960); p=skia.Paint()
    if behind:
        s=sat; L=(.2126*(1-s),.7152*(1-s),.0722*(1-s)); M=[(L[0]+s)*dim,L[1]*dim,L[2]*dim,0,0,L[0]*dim,(L[1]+s)*dim,L[2]*dim,0,0,L[0]*dim,L[1]*dim,(L[2]+s)*dim,0,0,0,0,0,1,0]; p.setColorFilter(skia.ColorFilters.Matrix(M))
    lay(full,z,p)
    if behind:
        behind(c); lay(shd,z,skia.Paint(Alphaf=.55),q=LIN,ds=.25); lay(man,z,skia.Paint())
        s_=skia.Surface(135,240); k_=s_.getCanvas(); k_.scale(.125,.125); k_.clear(BK); behind(k_)   # what is behind him spills softly onto his edges
        c.saveLayer(None,skia.Paint(BlendMode=skia.BlendMode.kScreen,Alphaf=.42)); lay(rim,z,skia.Paint(),q=LIN); c.drawImageRect(s_.makeImageSnapshot(),skia.Rect.MakeWH(W,HH),LIN,skia.Paint(BlendMode=skia.BlendMode.kSrcIn,ImageFilter=skia.ImageFilters.Blur(34,34))); c.restore()
    c.restore()
# ---------- 1. "karetha" three times: the word lives behind him and multiplies on each hit
HK=[(0.,.8),(.86,1.),(1.52,1.35)]
def s_open(c,t):
    n=sum(t>=a for a,_ in HK); z=1.06+.03*t+sum(.10*spring(t,a,3.2,9) for a,_ in HK[1:]); dx,dy=shake(t,HK,24); fl=max(hit(t,a,7) for a,_ in HK)
    def beh(c):
        c.drawPaint(pt(RED,.16+.5*fl)); rows={1:[(700,0)],2:[(440,0),(960,1)],3:[(200,1),(610,0),(1020,1),(1430,0)]}[n]; last=HK[n-1][0]; e=spring(t,last,2.6,8)
        for i,(y,o) in enumerate(rows):
            sz=430; im,l,tp,w,mid,_=flat('كارثة',SE,sz,YEL); d=(-1)**i*(60+190*(t-last))*(n>1); c.save(); c.translate(540+d,y); s=lerp(1.5,1.,e); c.scale(s,s)
            for k in((0,) if n==1 else(-1,0,1)): 
                if o: q=pt(YEL,.75,stroke=3.5); c.save(); c.translate(k*(w+90)-mid,0); c.drawPath(Word('كارثة',SE,sz).path(0),q); c.restore()
                else: c.drawImage(im,l-mid+k*(w+90),tp,LIN)
            c.restore()
        if 1.46<t<1.70: slab(c,Cam(),carry(t)[:3],carry(t)[3:6])
    who(c,t,z,dx,dy,1.1*math.sin(t*2.1)*0,beh,.42-.12*min(1,t),.35); shade(c,900,1960,210)
    k=1+.14*fl; c.save(); c.translate(540,1400); c.scale(k,k); im=glyphs('كارثة!',SE,250,YEL,True); c.drawImage(im[0],im[1]-im[4],im[2],LIN,skia.Paint(Alphaf=prog(t,.02,.1)*(1-prog(t,1.62,.14)))); c.restore()
# the card that carries us from the studio into the paper world: one unbroken move, 1.50 -> 3.0
def carry(t): 
    K=[(1.46,(330,-420,2300,24,-62,-250,1.)),(1.98,(0,0,-820,0,0,-90,1.)),(2.62,(0,-10,0,16,-24,-9,1.)),(3.25,(10,-16,-40,-10,18,-4,1.))]; return keys(t,K,2.2)
def paper(c,cam):
    at(c,cam,(0,1500,900),lambda c:c.drawImageRect(surf('paper',900,1600,1),skia.Rect.MakeXYWH(-3000,-5200,6000,10600),LIN,None)); 
    def grid(c):
        for i in range(-16,17): c.drawLine(i*150,-3600,i*150,6600,pt(INK,.075,stroke=2.2))
        for i in range(-24,45): c.drawLine(-2400,i*150,2400,i*150,pt(INK,.075,stroke=2.2))
    at(c,cam,(0,0,880),grid)
def hl(c,t,a,x,y,w,h):   # marker stroke that swipes in from the right
    u=eio(prog(t,a,.32),2.4); 
    if u>0: c.save(); c.translate(x,y); c.skew(-.12,0); c.drawRRect(rr(w/2-w*u,-h/2,w*u,h,12),pt(YEL)); c.restore()
def word3(c,cam,t,a,s,size,p,col=INK,f=SE,r=(0,0,0),al='c',a1=99):   # headline: rises out of a slot, letterpress style
    u=spring(t,a,1.7,7.5)
    if t<a: return
    def fn(c):
        im,l,tp,w,mid,bw=flat(s,f,size,col); c.save(); c.clipRect(skia.Rect.MakeLTRB(-1400,tp-30,1400,tp+im.height()+20)); c.translate(0,(1-u)*(im.height()+40)); c.drawImage(im,l-mid,tp,LIN,skia.Paint(Alphaf=1-prog(t,a1,.15))); c.restore()
    at(c,cam,p,fn,r)
def s_world(c,t):
    # camera path through three stations: card, calendar, payment
    x,y,z,rx,ry,rz=keys(t,[(1.98,(0,0,0,0,0,0)),(2.75,(0,10,60,0,0,0)),(3.08,(0,36,60,-3,3,.6)),(3.72,(0,1560,130,7,-6,-1.2)),(3.98,(30,1590,240,5,-4,-1)),(4.42,(150,1850,520,-3,-7,-1.6)),(4.88,(158,1862,590,-2,-9,-2.2)),(5.5,(0,3300,40,0,-3,0)),(6.02,(0,3300,150,0,0,0)),(6.3,(0,3372,1120,0,0,0))],2.7); dx,dy=shake(t,[(4.03,1.1),(5.74,.5)],16)
    cam=Cam(x+dx+7*math.sin(t*1.9),y+dy+6*math.cos(t*1.6),z,rx,ry,rz); paper(c,cam)
    for i,(cx,cy,cz,sp) in enumerate(((-560,-620,420,70),(520,560,300,-95),(-470,830,-260,60),(560,1120,260,80),(-600,2300,300,-70),(560,2560,-200,88),(-420,3000,360,-60),(470,3730,200,75))): coin(c,cam,(cx,cy+34*math.sin(t*1.7+i),cz),(28+sp*(t-2)*.5,t*sp,i*20),1.1,sh=(880-cz)*.35)
    # station 1
    word3(c,cam,t,2.0,'الكريدت',330,(0,-420,330)); word3(c,cam,t,2.62,'كارد',400,(0,660,330))
    X=carry(t); 
    if t<4.0: slab(c,cam,(X[0],X[1]+8*math.sin(t*3),X[2]),X[3:6],sh=330 if t>2.0 else None)
    # station 2: the month, the due day, and the one day that ruins it
    if 2.9<t<5.6:
        B=(0,1620,120); br=(3,-3,0); u=spring(t,3.2,1.5,6.5); br=(3+(1-u)*24,-3,0); at(c,cam,(60,1760,480),lambda c:c.drawRRect(rr(-450,-420,900,900,50),pt(BK,.26,blur=60)),br); at(c,cam,B,lambda c:img(c,surf('cal',900,900),900,900),br)
        word3(c,cam,t,3.16,'أخّر',300,(0,1020,40)); X25,Y25=cell(25); X26,Y26=cell(26); d=(900-900)/2
        def ring(c):
            q=skia.Path(); q.addOval(skia.Rect.MakeXYWH(X25-52,Y25-46,104,98)); m=skia.PathMeasure(q,False); L_=m.getLength(); o=skia.Path(); m.getSegment(0,L_*eio(prog(t,3.62,.3),2),o,True); c.drawPath(o,pt(rgba(30,160,90),stroke=9))
        at(c,cam,B,ring,br,1,-3)
        if t>3.98:
            e=spring(t,4.03,2.2,7); zz=-(60+150*e); at(c,cam,(B[0]+X26,B[1]+Y26+60,60),lambda c:c.drawRRect(rr(-72,-72,144,144,26),pt(BK,.4*e,blur=24)),br); 
            for i in range(6): at(c,cam,(B[0]+X26,B[1]+Y26,B[2]+zz),lambda c:c.drawRRect(rr(-66,-66,132,132,24),pt(rgba(150,20,16))),br,lerp(.7,1.3,e),18-3*i)
            def tile(c): c.drawRRect(rr(-66,-66,132,132,24),pt(RED)); txt(c,'26',BO,72,WH,0,25)
            at(c,cam,(B[0]+X26,B[1]+Y26,B[2]+zz),tile,(3+10*(1-e),-3,-6*(1-e)),lerp(.7,1.3,e)); 
            for i in range(10): q=2*math.pi*i/10; l=eio(prog(t,4.03,.4),2); at(c,cam,(B[0]+X26,B[1]+Y26,20),lambda c:c.drawLine((110+90*l)*math.cos(q),(110+90*l)*math.sin(q),(120+130*l)*math.cos(q),(120+130*l)*math.sin(q),pt(RED,(1-l)**.6*(l>0),stroke=8)),(0,0,0))
            def tag(c): v=spring(t,4.1,1.9,8); c.scale(v,v) if v>.01 else c.scale(.01,.01); c.drawRRect(rr(-235,-62,470,124,62),pt(INK)); txt(c,'متأخر يوم',BO,72,YEL,0,24)
            at(c,cam,(B[0]+X26-25,B[1]+Y26+188,-120),tag,(0,-4,2))
    # station 3: due date and full payment
    if t>4.6:
        at(c,cam,(0,3000,300),lambda c:None); 
        def l1(c): hl(c,t,5.12,0,-34,760,190); txt(c,'تسديده',SE,250,INK,0,34,a=prog(t,5.08,.08))
        word3(c,cam,t,4.86,'عن ميعاد',150,(0,2880,120)); at(c,cam,(0,3080,60),l1); v=eio(prog(t,5.32,.62),2.2)
        def bar(c): c.drawRRect(rr(-420,-62,840,124,62),pt(INK)); c.save(); c.clipRRect(rr(-404,-46,808,92,46),True); c.drawRRect(rr(404-808*v,-46,808,92,46),pt(YEL)); [c.drawLine(404-i*60+(t*150)%60,-60,364-i*60+(t*150)%60,60,pt(rgba(235,205,0),stroke=16)) for i in range(16) if 404-i*60>404-808*v+50]; c.restore()
        at(c,cam,(30,3420,240),lambda c:c.drawRRect(rr(-420,-62,840,124,62),pt(BK,.3,blur=34))); at(c,cam,(0,3372,40),bar); at(c,cam,(0,3640,-30),lambda c:txt(c,'%d%%'%round(100*v),BO,270,INK,0,0,a=prog(t,5.3,.1)))
        for i in range(14):   # confetti of paid receipts off the full bar
            u=prog(t,5.92,.9); q=i*2.399; 
            if u>0: at(c,cam,(math.cos(q)*760*out(u),3372+math.sin(q)*620*out(u)+500*u*u,-100-40*i),lambda c:c.drawRRect(rr(-24,-13,48,26,5),pt((YEL,INK,RED)[i%3],1-u**3)),(300*u+i*40,420*u,i*50))
# ---------- 2. back to him: yellow opens like an eye, a line climbs behind his head and breaks
def chart(c,t):
    g_=prog(t,6.3,.4)
    for i in range(9): c.drawLine(0,140+i*170,W,140+i*170,pt(WH,.10*g_,stroke=2)); c.drawLine(i*170-60*(t-6),0,i*170-60*(t-6),HH,pt(WH,.07*g_,stroke=2))
    P=[(-40,1280),(120,1130),(230,1190),(360,900),(470,960),(620,620),(720,700),(860,330)]; 
    def line(P,u,col,w):
        p=skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; m=skia.PathMeasure(p,False); o=skia.Path(); m.getSegment(0,m.getLength()*u,o,True); e=m.getPosTan(m.getLength()*u); 
        c.drawPath(o,pt(col,.55,blur=22,stroke=w*1.6)); c.drawPath(o,pt(col,stroke=w)); return o,(e[0] if isinstance(e,tuple) else e)
    u=eio(prog(t,6.45,1.75),1.7)
    if u>0:
        o,e=line(P,u,YEL,17); f=skia.Path(o); f.lineTo(e.x(),HH); f.lineTo(-40,HH); f.close(); c.drawPath(f,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,300),(0,1500)],[rgba(255,240,20,95),rgba(255,240,20,0)]))); 
        if t<8.74: c.drawCircle(e.x(),e.y(),19+7*math.sin(t*16),pt(WH)); c.drawCircle(e.x(),e.y(),60,pt(YEL,.5,blur=26))
    v=eio(prog(t,8.72,.42),1.6)
    if v>0: c.drawPaint(pt(RED,.32*hit(t,8.74,3))); line([(860,330),(905,760),(960,700),(1010,1500),(1060,2100)],v,RED,22)
def s_guest(c,t):
    z=1.05+.05*(t-6.2)+.13*spring(t,7.41,2.2,9)*0+.16*eio(prog(t,8.70,.24),2); dx,dy=shake(t,[(8.86,1.2)],24); z+=.5*(1-out(prog(t,6.16,.5)))
    who(c,t,z,dx,dy,0,lambda c:chart(c,t),lerp(.8,.34,prog(t,6.3,.5)),.6); captions2(c,t)
def captions2(c,t):
    CAP_=[(6.34,7.3,[('اعرف',6.34),('إن',6.52),('ده',6.64)],[]),(7.38,8.7,[('عمره',7.38),('في',7.62),('حياته',7.74)],[('ما هيوصل',8.04,265)]),(8.78,9.62,[],[('لأي حاجة',8.8,290)])]
    for a,b,w,y in CAP_:
        if a-.05<=t<=b+.12:
            k=min(prog(t,a,.2),1-prog(t,b,.12)); shade(c,820,1960,215*k); row(c,t,b,w,1122 if y else 1330,86 if y else 118,thin=False) if w else None
            for s,q,z in y: big(c,t,q,b,s,z,1400)
# ---------- 3. wide shot: the dream stands behind him, then gets struck out
def s_wide(c,t):
    z=1.0+.035*(t-9.7)+.10*eio(prog(t,11.6,.8),2)
    def beh(c):
        for i in range(6):   # slow outlined rows for depth
            c.save(); c.translate(540+(-1)**i*(90*(t-9.7)-120),260+i*330); p=Word('FREEDOM',BO,300); w=p.w(0); q=p.path(0); [ (c.save(),c.translate(w/2+k*(w+70),0),c.drawPath(q,pt(WH,.075*prog(t,9.7,.4),stroke=3)),c.restore()) for k in(-1,0,1)]; c.restore()
        for s,a,y,col,dx in(('Financial',11.70,480,YEL,214),('Freedom',12.2,645,WH,214)):
            u=spring(t,a,1.6,7); sz=int(230*fitk(s,585)); im,l,tp,w,mid,bw=flat(s,BO,sz,col)
            if t>=a: c.save(); c.clipRect(skia.Rect.MakeLTRB(0,y+tp-30,W,y+tp+im.height()+10)); c.translate(0,(1-u)*260); c.drawImage(im,540+dx+l-mid,y+tp,LIN,skia.Paint()); c.restore()
    who(c,t,z,0,0,0,beh,.75,.55); shade(c,800,1700,200)
    row(c,t,12.86,[('عمره',9.8),('في',10.05),('حياته',10.2)],1165,84,thin=False); big(c,t,10.8,12.86,'ما هيبقى عنده',215,1400)
    v=eio(prog(t,12.52,.24),2)
    if v>0: p=skia.Path(); p.moveTo(1050,560); p.lineTo(lerp(1050,300,v),lerp(560,680,v)); c.drawPath(p,pt(RED,.6,blur=20,stroke=40)); c.drawPath(p,pt(RED,stroke=26))
def fitk(s,w): return w/flat(s,BO,230,YEL)[5]
# ---------- 4. you against the card: the dividing line is the score
def s_vs(c,t):
    a=13.0; y=keys(t,[(12.9,960),(14.1,960),(14.36,980),(14.62,560),(15.2,600),(15.42,640),(15.66,1240),(16.05,1210),(16.2,1290),(16.42,1560),(16.6,1560),(16.8,2300)],2.0); hits=[(13.0,1.5),(14.58,1.6),(15.62,2.),(16.32,1.),(16.72,1.4)]; dx,dy=shake(t,hits,24); sl=170; cl=eio(prog(t,12.80,.2),2.6)
    top=skia.Path(); [getattr(top,m)(*q) for m,q in(('moveTo',(-80,-400)),('lineTo',(W+80,-400)),('lineTo',(W+80,y-sl)),('lineTo',(-80,y+sl)))]; top.close(); bot=skia.Path(); [getattr(bot,m)(*q) for m,q in(('moveTo',(-80,y+sl)),('lineTo',(W+80,y-sl)),('lineTo',(W+80,2500)),('lineTo',(-80,2500)))]; bot.close(); cam=Cam(0,0,0,0,0,0); o=(1-cl)*1500
    c.save(); c.translate(540+dx,960+dy); c.rotate(.5*math.sin(t*1.7)); c.scale(1.05+.012*(t-13),1.05+.012*(t-13)); c.translate(-540,-960)
    # top half: the card's side
    c.save(); c.translate(0,-o); c.clipPath(top,True); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540,420),1100,[rgba(66,66,74),rgba(15,15,17)])))
    for i in range(-3,16): c.save(); c.translate(i*150-(t*130)%150,0); c.drawLine(300,-100,-160,1900,pt(WH,.035,stroke=46,round=False)); c.restore()
    big_=lambda s,yy,col,al: [c.drawImage(flat(s,SE,330,col)[0],540-flat(s,SE,330,col)[0].width()/2+k*1500-((t*170)%1500),yy,LIN,skia.Paint(Alphaf=al)) for k in(0,1,2)]
    c.restore()
    # bottom half: your side
    c.save(); c.translate(0,o); c.clipPath(bot,True); c.drawPaint(pt(YEL))
    for i in range(18): c.drawCircle(540,1700,120+i*95+(t*90)%95,pt(rgba(18,18,20),.06,stroke=22))
    c.restore()
    if cl>=1:
        e=eio(prog(t,14.30,.28),2.4); r=hit(t,14.6,4)*(t>=14.6); atk=eio(prog(t,15.30,.32),2.6); fall=max(0,t-15.62)
        # card: recoils when hit, then dives onto you
        cy=y-430-90*e+(t>=14.6)*(-150*math.sin(min(1,(t-14.6)/.5)*math.pi)*1)+atk*150*(1-prog(t,15.62,.4)); cz=100-260*atk*(1-prog(t,15.62,.5))-lerp(0,900,eio(prog(t,16.72,.5),2)); st=keys(t,[(16.55,0),(16.85,1)]); cy=lerp(min(cy,900),960,st); s=spring(t,13.02,1.6,6)
        slab(c,cam,(lerp(70,0,st),cy-960,cz),(14*math.sin(t*2)*(1-st)+46*r,-20+10*math.sin(t*1.5)+40*r-0*atk,-9+22*r*math.sin(t*30)*.5+14*atk*(1-prog(t,15.7,.3))+st*-81),k=.92*s,sh=240)
        yy=y+470-300*e*(1-prog(t,14.62,.45))+fall*fall*2600; 
        if yy<2900: slab(c,cam,(-60-fall*300,yy-960,40-200*e*(1-prog(t,14.62,.4))),(-10+8*math.sin(t*1.8)-fall*260,18-26*e*(1-prog(t,14.62,.4)),7-fall*150),'you',k=.86*s,edge=rgba(170,140,0),sh=200)
        for a0,yy0,col in((14.6,520,YEL),(15.62,1200,RED)):   # sparks and a shock ring at each blow
            u=prog(t,a0,.55)
            if 0<u<1: 
                c.drawCircle(540,yy0,80+900*out(u),pt(WH,(1-u)**2,stroke=60*(1-u)+2))
                for i in range(26): q=i*2.399; d=(260+(i*83%420))*out(u); l=70*(1-u); c.drawLine(540+math.cos(q)*d,yy0+math.sin(q)*d+260*u*u,540+math.cos(q)*(d+l),yy0+math.sin(q)*(d+l)+260*u*u,pt((col,WH)[i%2],1-u*u,stroke=11*(1-u)+1))
        v=spring(t,13.05,2.0,7)*(1-eio(prog(t,14.2,.18),2))
        if v>.01: c.save(); c.translate(540,960); c.rotate(-9+30*(1-v)); c.scale(v,v); c.drawCircle(12,16,150,pt(BK,.4,blur=22)); c.drawCircle(0,0,148,pt(RED)); c.drawCircle(0,0,130,pt(WH,stroke=6)); txt(c,'VS',BO,150,WH,0,54); c.restore()
    c.restore()
    if cl<1: return
    for s,a0,b0,size,yy,col in(('عشان تغلبه',14.5,15.12,240,1500,INK),('لو غلبك',15.2,16.04,270,300,YEL),('باي',16.14,16.98,430,470,YEL),('باي',16.56,16.98,430,900,WH)):
        if a0<=t<b0+.1:
            u=spring(t,a0,2.4,9); im,l,tp,w,mid,bw=flat(s,SE,fit2(s,size),col); k=lerp(2.1,1,u); c.save(); c.translate(540,yy); c.rotate(-4*(1-u)-3); c.scale(k,k)
            if col!=INK: g__=glyphs(s,SE,fit2(s,size),col,False); c.drawImage(g__[0],g__[1]-g__[4],g__[2],LIN,skia.Paint(Alphaf=min(1,(t-a0)*14)*(1-prog(t,b0,.1))))
            else: c.drawImage(im,l-mid,tp,LIN,skia.Paint(Alphaf=min(1,(t-a0)*14)*(1-prog(t,b0,.1))))
            c.restore()
    f=max(hit(t,14.6,12),hit(t,15.62,12)); c.drawPaint(pt(WH,.55*f)) if f>.02 else None
def fit2(s,size): w=flat(s,SE,size,INK)[5]; return size if w<950 else int(size*950/w)
# ---------- 5. the winning card swings away and he is right behind it
def s_back(c,t):
    who(c,t,1.12+.03*(t-17.2)+.4*(1-out(prog(t,17.16,.55))),0,0,0,lambda c:None,1,1); shade(c,1000,2100,190*prog(t,17.5,.3)); big(c,t,17.42,19,'الكريدت كارد',215,1560)
    x=keys(t,[(17.2,(0,0,-900,0,0,-90)),(17.75,(1500,-300,-300,30,150,-20))],2.); slab(c,Cam(),x[:3],x[3:],k=.92) if t<17.75 else None
def scene2(c,t):
    if t<1.98: s_open(c,t)
    elif t<6.2: s_world(c,t)
    elif t<9.74: s_guest(c,t)
    elif t<12.9: s_wide(c,t)
    elif t<17.24: s_vs(c,t) if t<17.16 or 1 else None
    else: s_back(c,t)
    if 12.8<=t<12.9: pass
    if 1.70<=t<1.98:   # the card leaves from behind his head and swallows the lens
        X=carry(t)
        slab(c,Cam(),X[:3],X[3:6],sh=None)
    if 5.98<t<6.62:   # paid bar floods the frame, then opens on him
        if t<6.2: c.drawPaint(pt(YEL,eio(prog(t,6.08,.11),2)))
        else:
            u=out(prog(t,6.19,.42)); q=skia.Path(); q.addRect(skia.Rect.MakeWH(W,HH)); h=1500*u; q.addOval(skia.Rect.MakeXYWH(540-900*u,760-h,1800*u,2*h)); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q,pt(YEL)); c.drawOval(skia.Rect.MakeXYWH(540-900*u,760-h,1800*u,2*h),pt(INK,1-u*.6,stroke=34*(1-u)+1))
FASTS=[(0,.2),(.84,1.06),(1.44,2.75),(3.0,3.75),(3.95,4.5),(4.8,5.55),(5.9,6.75),(8.66,9.0),(9.5,9.98),(12.72,13.35),(14.2,15.0),(15.1,17.95)]
def whip(t,T=9.74,d=.2):   # camera whip across the cut, both sides stay live
    if T-d<t<T: return -1500*((t-T+d)/d)**2.6
    if T<=t<T+d*1.2: return 1500*(1-(t-T)/(d*1.2))**2.6
    return 0
def draw(c,t):
    scene2(c,t)
    if 12.78<t<12.9: s_vs_over(c,t)
def s_vs_over(c,t): s_vs(c,t)
GR=[skia.Image.fromarray(np.dstack([np.full((960,540,3),v,np.uint8)*(a[...,None]>0),a]).copy(),colorType=skia.kRGBA_8888_ColorType) for v,a in ((0,np.random.default_rng(i).integers(0,13,(960,540)).astype(np.uint8)) for i in range(5))]
S=None
def frame2(t):
    global S; S=S or skia.Surface(W,HH); n=1
    if any(a<=t<=b for a,b in FASTS): n=1 if whip(t) else 22 if any(a<=t<=b for a,b in ((1.56,2.0),(3.2,3.62),(4.95,5.4),(6.02,6.12),(12.78,13.02),(16.6,16.95),(17.2,17.62))) else 9
    acc=np.zeros((HH,W,4),np.float32)
    for i in range(n):
        c=S.getCanvas(); c.save(); c.clear(BK); draw(c,min(END-.001,max(0,t+(i/n-.5)*.019*(n>1)))); c.restore(); acc+=S.toarray(colorType=skia.kRGBA_8888_ColorType)
    acc/=n; w=whip(t)
    if w: v=int(min(700,abs(whip(t+.01)-whip(t-.01) if abs(t-9.74)>.02 else 330)))|1; acc=np.roll(acc,int(w),1); q=np.concatenate([acc[:,-700:],acc,acc[:,:700]],1); q=cv2.blur(cv2.blur(q,(v,1)),(max(1,v//2)|1,1)); acc=q[:,700:-700]
    a=acc.clip(0,255).astype(np.uint8); c=S.getCanvas(); c.save(); c.drawImage(skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType),0,0); c.drawImageRect(GR[int(t*25)%5],skia.Rect.MakeWH(W,HH),LIN,None); c.restore(); return S
if __name__=='__main__':
    if sys.argv[4]=='still':
        for x in sys.argv[5].split(','): frame2(float(x)).makeImageSnapshot().save(OUT+'/n%06.2f.png'%float(x),skia.kPNG)
    else:
        i,n=int(sys.argv[5]),int(sys.argv[6]); N=int(END*FPS); a,b=N*i//n,N*(i+1)//n; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','%dx%d'%(W,HH),'-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',OUT+'/n%03d.mp4'%i],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(frame2(k/FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait()
