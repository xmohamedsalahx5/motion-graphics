"""film.py SRC MATTE OUT still t,t | part i n : the whole reel. pro.py holds the engine and the opening; the rest of the scenes are here."""
import pro as A
from pro import *
END=74.74; GRN=rgba(46,160,96); GD=rgba(16,74,46); PX=lambda *a:skia.Path()
# ---------- drawn once
def zig(w,h,s=26):
    p=skia.Path(); p.moveTo(0,0); p.lineTo(w,0); p.lineTo(w,h-s); n=int(w//s); [p.lineTo(w-(i+1)*w/n,h-(0 if i%2==0 else s)) for i in range(n)]; p.close(); return p
def d_receipt(c,w,h):
    c.drawPath(zig(w,h),pt(WH)); txt(c,'كشف حساب',SE,104,INK,w/2,150); txt(c,'الكريدت كارد',MD,48,GREY,w/2,226)
    for y in(280,760,1240): [c.drawLine(50+i*28,y,64+i*28,y,pt(INK,.55,stroke=4,round=False)) for i in range(int((w-100)//28))]
    txt(c,'عليك',MD,66,INK,w-60,372,'r'); txt(c,'جنيه',MD,66,INK,w/2,712); txt(c,'اليوم',MD,66,INK,w-60,852,'r'); r=np.random.default_rng(5); x=90
    while x<w-90: b=int(r.integers(4,15)); c.drawRect(skia.Rect.MakeXYWH(x,1290,b,120),pt(INK)); x+=b+int(r.integers(5,13))
def d_note(c,w,h):
    c.clipRRect(rr(0,0,w,h,16),True); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(w,h)],[rgba(206,236,208),rgba(150,208,164),rgba(190,228,196)])))
    for i in range(26): p=skia.Path(); p.moveTo(-20,i*16-40); p.cubicTo(w*.3,i*16-120+i*6,w*.6,i*16+110-i*5,w+20,i*13); c.drawPath(p,pt(GD,.16,stroke=1.6))
    c.drawRRect(rr(14,14,w-28,h-28,10),pt(GD,.8,stroke=4)); c.drawCircle(w/2,h/2,96,pt(GD)); c.drawCircle(w/2,h/2,84,pt(rgba(206,236,208),stroke=3)); txt(c,'100',BO,82,rgba(214,242,216),w/2,h/2+18); txt(c,'جنيه',MD,34,rgba(214,242,216),w/2,h/2+58)
    for x,y in((78,64),(w-78,h-40)): txt(c,'100',BO,50,GD,x,y)
def d_clock(c,w,h):
    r=w/2; c.drawCircle(r,r,r,pt(INK)); c.drawCircle(r,r,r-34,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((r*.8,r*.7),r*1.3,[WH,rgba(226,223,214)])))
    for i in range(60): q=math.pi*i/30; a=r-60; b=a-(44 if i%5==0 else 18); c.drawLine(r+a*math.sin(q),r-a*math.cos(q),r+b*math.sin(q),r-b*math.cos(q),pt(INK,stroke=11 if i%5==0 else 4))
    for i in range(1,13): q=math.pi*i/6; txt(c,str(i),BO,72,INK,r+(r-162)*math.sin(q),r-(r-162)*math.cos(q)+26)
def d_punch(c,w,h):
    c.drawRRect(rr(0,0,w,h,34),pt(rgba(255,252,240))); c.drawRRect(rr(0,0,w,110,34),pt(INK)); c.drawRect(skia.Rect.MakeXYWH(0,70,w,40),pt(INK)); txt(c,'كارت الحضور',SE,70,YEL,w/2,78)
    for y in(150,320): c.drawRRect(rr(40,y,w-80,144,20),pt(INK,.35,stroke=4))
    txt(c,'حضور',MD,56,INK,w-80,240,'r'); txt(c,'انصراف',MD,56,INK,w-80,410,'r')
def tilebase(c,w,h,col): c.drawRRect(rr(0,0,w,h,56),pt(col))
def d_home(c,w,h):
    tilebase(c,w,h,YEL); p=skia.Path(); p.moveTo(w/2,70); p.lineTo(w-60,210); p.lineTo(60,210); p.close(); c.drawPath(p,pt(INK)); c.drawPath(p,pt(INK,stroke=22)); c.drawRect(skia.Rect.MakeXYWH(100,205,w-200,165),pt(INK)); c.drawRRect(rr(w/2-34,262,68,110,8),pt(YEL)); [c.drawRRect(rr(x,250,44,44,6),pt(YEL)) for x in(124,w-168)]
def d_cafe(c,w,h):
    tilebase(c,w,h,WH); p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(96,190,200,160),70,70); c.drawRect(skia.Rect.MakeXYWH(96,190,200,70),pt(INK)); c.drawPath(p,pt(INK)); c.drawOval(skia.Rect.MakeXYWH(286,206,86,96),pt(INK,stroke=24)); c.drawOval(skia.Rect.MakeXYWH(108,180,176,30),pt(rgba(124,72,34))); c.drawRRect(rr(66,366,270,20,10),pt(INK))
    for i in range(3): q=skia.Path(); x=140+i*56; q.moveTo(x,160); q.cubicTo(x-34,130,x+34,110,x,70); c.drawPath(q,pt(INK,.55,stroke=12))
def d_tawla(c,w,h):
    tilebase(c,w,h,rgba(120,66,32)); c.drawRRect(rr(34,34,w-68,h-68,20),pt(rgba(238,208,156)))
    for i in range(6):
        x=46+i*(w-92)/6; b=(w-92)/6
        for up in(0,1): p=skia.Path(); y0,y1=(44,190) if up else(h-44,h-190); p.moveTo(x,y0); p.lineTo(x+b,y0); p.lineTo(x+b/2,y1); p.close(); c.drawPath(p,pt((INK,RED)[(i+up)%2]))
    for x,y,co in((76,76,WH),(76,122,WH),(190,h-76,INK),(190,h-122,INK),(190,h-168,INK),(318,76,INK)): c.drawCircle(x,y,25,pt(co)); c.drawCircle(x,y,16,pt(GREY,.7,stroke=4))
def d_tag(c,w,h):
    p=skia.Path(); p.moveTo(w*.28,0); p.lineTo(w*.72,0); p.lineTo(w,h*.2); p.lineTo(w,h-30); p.lineTo(w-30,h); p.lineTo(30,h); p.lineTo(0,h-30); p.lineTo(0,h*.2); p.close(); c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,0),(w,h)],[rgba(255,250,110),rgba(255,234,10),rgba(238,204,0)]))); c.drawCircle(w/2,h*.13,34,pt(rgba(20,20,22))); c.drawCircle(w/2,h*.13,44,pt(rgba(170,136,0),stroke=9)); txt(c,'تمنه',SE,190,INK,w/2,h*.46)
A.DRAW.update(receipt=d_receipt,note=d_note,clock=d_clock,punch=d_punch,home=d_home,cafe=d_cafe,tawla=d_tawla,tag=d_tag)
# ---------- shared moves
def drop(c,cam,p,r,w,h,z,a=.3,rad=40): at(c,cam,(p[0]+z*.2,p[1]+z*.32,p[2]+z),lambda c:c.drawRRect(rr(-w/2,-h/2,w,h,rad),pt(BK,a,blur=28+z*.08)),r)
def eye(c,t,T,col,cy=760,ring=INK):
    if T-.12<t<T: c.drawPaint(pt(col,eio(prog(t,T-.12,.11),2)))
    elif T<=t<T+.44:
        u=out(prog(t,T-.01,.42)); h=1500*u; q=skia.Path(); q.addRect(skia.Rect.MakeWH(W,HH)); b=skia.Rect.MakeXYWH(540-900*u,cy-h,1800*u,2*h); q.addOval(b); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q,pt(col)); c.drawOval(b,pt(ring,1-u*.6,stroke=34*(1-u)+1))
def lens(t,a,b,start,k=1.): return keys(t,[(a,start),(b,(0,0,-1000,0,0,-90))],2.2)   # from behind him to filling the lens
def away(t,T,side=1): return keys(t,[(T,(0,0,-1000,0,0,-90)),(T+.55,(1600*side,-320,-300,30,150*side,-20))],2.)
def slam(c,t,a,b,s,size,y,col=YEL,x=540,f=SE,tilt=-3,frm=1.9):
    if a<=t<b+.1:
        u=spring(t,a,2.3,9); sz=int(size*min(1,960/flat(s,f,size,col)[5])); g=glyphs(s,f,sz,col,False) if col!=INK else flat(s,f,sz,col); k=lerp(frm,1,u); m=g[4]; c.save(); c.translate(x,y); c.rotate(tilt); c.scale(k,k); c.drawImage(g[0],g[1]-m,g[2],LIN,skia.Paint(Alphaf=min(1,(t-a)*14)*(1-prog(t,b,.1)))); c.restore()
def cap(c,t,L):
    for a,b,w,y in L:
        if a-.05<=t<=b+.12:
            k=min(prog(t,a,.2),1-prog(t,b,.12)); shade(c,820,1960,215*k); row(c,t,b,w,1122 if y else 1340,86 if y else 118,thin=False) if w else None
            for q in y: big(c,t,q[1],b,q[0],q[2],1400,*(q[3:]))
def notes(c,cam,t,t0,seed,n,spd=900,z=(200,900),out_=None,fr=0):
    r=np.random.default_rng(seed)
    for i in range(n):
        x,z0,ph,a,b,g,d=r.uniform(-620,620),r.uniform(*z),r.uniform(0,2.4),*r.uniform(-200,200,3),r.uniform(.7,1.3); u=(t-t0)*spd*d/(1400)-ph*.35
        if u<0: continue
        y=-1500-z0*.6+u*3000; yy=y if out_ is None or t<out_ else y-(t-out_)**2*5200*d
        if abs(yy)<2300: slab(c,cam,(x+70*math.sin(t*2+ph*5),yy,z0),(a+t*120*d,b*.4+t*70,g+t*30),'note',.62,620,290,2,edge=GD)
def num(c,v,size,col,y,x=0): txt(c,v,BO,size,col,x,y)
# ---------- 18.9 the bill prints itself
def s_bill(c,t):
    y,z,rx,ry,rz=keys(t,[(19.02,(140,878,0,0,0)),(19.62,(-150,470,-4,6,-1.5)),(20.15,(-130,540,-2,2,-.6)),(20.62,(400,420,4,-6,1.4)),(22.3,(420,520,1,-2,.4)),(23.3,(360,430,0,0,0)),(23.64,(340,360,0,0,0)),(23.9,(2300,240,0,0,0))],2.6); dx,dy=shake(t,[(19.4,.7),(21.62,.7),(23.4,.8)],16); cam=Cam(dx+6*math.sin(t*1.7),y+dy,z,rx,ry,rz)
    c.drawPaint(pt(YEL)); 
    def rings(c): [c.drawCircle(0,0,200+i*170+(t*110)%170,pt(INK,.055,stroke=34)) for i in range(22)]
    at(c,cam,(0,300,900),rings)
    for i,(cx,cy,cz) in enumerate(((-560,-500,300),(570,-160,420),(-590,520,200),(560,900,340),(-500,1250,420))): coin(c,cam,(cx,cy+30*math.sin(t*1.6+i),cz),(30+50*t,t*70+i*40,i*25),1.15,sh=130)
    pr=keys(t,[(18.9,900),(19.3,560),(20.3,480),(20.7,0)],2.); pr=0; w,h=800,1460; p=(0,140,120); q0=eio(prog(t,19.02,.4),2); r=(2*math.sin(t)*q0,(-3+3*math.sin(t*.8))*q0,0); at(c,cam,(70,260,420),lambda c:c.drawPath(zig2(w,h),pt(BK,.28,blur=46)),r); at(c,cam,p,lambda c:img(c,surf('receipt',w,h,1.6),w,h),r)
    def on(c):
        c.translate(0,-h/2)
        if t>19.12:   # digits roll like a till
            for i,dg in enumerate('700'):
                u=eio(prog(t,19.12+.07*i,.5),2.4); x=(i-1)*178; c.save(); c.clipRect(skia.Rect.MakeXYWH(x-100,420,200,218)); v=(1-u)*(8+i*3); k=int(v); fr=v-k; [txt(c,str((int(dg)+k+q)%10),BO,270,INK,x,622-(q-fr)*230) for q in(0,1)]; c.restore()
            u=eio(prog(t,19.7,.3),2)
            if u>0: c.drawLine(290,662,290-580*u,652,pt(RED,stroke=14))
        # split-flap day
        n=21+4*eio(prog(t,20.75,.86),1.4); a=int(n); fr=n-a
        for q,(x,ww) in enumerate(((190,300),(-160,330))):
            c.drawRRect(rr(x-ww/2,890,ww,300,28),pt(INK)); 
            if q==0:
                txt(c,str(a if fr<.5 else a+1),BO,220,YEL if t>21.6 else WH,x,1118); f_=abs(math.cos(math.pi*fr)); c.drawRect(skia.Rect.MakeXYWH(x-ww/2,1036,ww,7),pt(rgba(70,70,76)))
                if 0<fr<1: c.drawRect(skia.Rect.MakeXYWH(x-ww/2,890,ww,150*(1-f_)),pt(rgba(60,60,66)))
            elif t<=23.33: [c.drawCircle(x-70+q_*70,1040,13,pt(WH,.25+.35*math.sin(t*7-q_)**2)) for q_ in range(3)]
            elif t>23.33: u=spring(t,23.34,2.2,8); c.save(); c.translate(x,1040); c.scale(1,max(.01,u)); txt(c,'مايو',SE,170,YEL,0,40); c.restore()
    at(c,cam,p,on,r)
def zig2(w,h): p=zig(w,h); p.offset(-w/2,-h/2); return p
# ---------- 23.9 seven notes, then one ten short
def s_pay(c,t):
    dx,dy=shake(t,[(24.96,1.2),(26.34,1.8)],24); z=keys(t,[(23.8,-160),(24.8,60),(25.7,110),(26.62,130),(27.08,1300)],2.4); cam=Cam(dx,dy-20,z,0,0,.8*math.sin(t*1.3)); bad=prog(t,26.3,.16)
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540,760),1300,[skia.Color(int(lerp(34,150,bad)),int(lerp(96,26,bad)),int(lerp(62,22,bad))),skia.Color(10,int(lerp(26,10,bad)),16)])))
    for i in range(-2,14): c.drawLine(i*160-(t*70)%160,0,i*160-300-(t*70)%160,HH,pt(WH,.03,stroke=50,round=False))
    for i in range(7):
        a=23.92+.105*i; u=spring(t,a,1.5,7); 
        if t<a: continue
        r=(lerp(60,8,u),lerp((-1)**i*70,-8+2*math.sin(t*1.5+i),u),lerp((-1)**i*90,-26+i*8.5,u)); p=(lerp((-1)**i*900,-150+i*52,u),lerp(-900,-520+22*abs(i-3)-6*math.sin(t*1.6+i*.5),u),200-i*34)
        if i==6 and t>26.3: f=t-26.3; p=(p[0]+f*900,p[1]-f*500+f*f*3400,p[2]-200*f); r=(r[0]+f*300,r[1]+f*200,r[2]+f*200)
        slab(c,cam,p,r,'note',1.08,620,290,3,edge=GD,sh=70)
    v=700*eio(prog(t,23.95,.75),1.6)-10*eio(prog(t,26.16,.2),2)
    def n_(c): k=1+.16*hit(t,26.36,7)+.06*hit(t,24.96,7); c.scale(k,k); g=glyphs(str(int(round(v))),BO,400,WH if bad<.5 else YEL,bad>=.5); c.drawImage(g[0],g[1]-g[4],g[2],LIN,skia.Paint())
    at(c,cam,(0,190,-60),n_); at(c,cam,(0,310,-60),lambda c:txt(c,'جنيه',MD,86,WH,0,0,a=.8*(1-prog(t,25.8,.14))))
    if 24.96<t<26.0:   # paid stamp
        u=spring(t,24.96,2.4,10); a=1-prog(t,25.86,.12)
        def st(c): k=lerp(2.4,1,u); c.scale(k,k); c.drawRRect(rr(-330,-105,660,210,34),pt(rgba(120,240,160),a,stroke=15)); txt(c,'سددهم كلهم',SE,128,rgba(120,240,160),0,42,a=a)
        at(c,cam,(0,490,-80),st,(0,0,-7))
    if t>25.95: row(c,t,27.2,[('لو',25.95),('سددت',26.02)],1390,96,thin=False)
    if t>26.34:
        def mi(c): k=max(.01,spring(t,26.34,2.2,8)); c.scale(k,k); c.drawRRect(rr(-250,-72,500,144,72),pt(RED)); txt(c,'ناقص 10',SE,92,WH,0,30)
        at(c,cam,(0,560,-80),mi,(0,0,-4))
# ---------- 26.8 the card towers over him, bigger on every hit
def s_loom(c,t):
    H_=[(27.35,1.),(27.93,1.1),(28.59,1.6)]; z=1.08+.03*(t-26.8)+.07*sum(spring(t,a,2.6,9) for a,_ in H_); dx,dy=shake(t,H_,26); k=.95+sum(.26*spring(t,a,2.2,8) for a,_ in H_); fl=max(hit(t,a,5) for a,_ in H_)
    def beh(c):
        c.drawPaint(pt(RED,.14+.42*fl)); [c.drawLine(540,620,540+2200*math.cos(q),620+2200*math.sin(q),pt(RED,.16,stroke=70)) for q in [i*math.pi/9+t*.25 for i in range(18)]]; at(c,Cam(),(0,-300,220),lambda c:c.drawRRect(rr(-CW/2,-CH/2,CW,CH,40),pt(RED,.7,blur=70)),(0,0,-8),k)
        slab(c,Cam(),(0,-300+18*math.sin(t*2)+500*(1-out(prog(t,26.98,.6))),200),(10*math.sin(t*1.4),-14+12*math.sin(t*1.1),-8),k=k,th=20)
    who(c,t,z,dx,dy,0,beh,.34,.4); cap(c,t,[(27.12,27.62,[],[('هو غلبك',27.2,280)]),(27.68,28.52,[],[('هيقوى عليك',27.70,250)]),(28.59,29.30,[],[('أقوى عليك',28.6,275)])])
def s_never(c,t):
    def beh(c):
        c.drawPaint(pt(RED,.10+.3*hit(t,30.5,4))); k=1.05+.05*(t-29.4); slab(c,Cam(),(250,-330,300),(8*math.sin(t*1.5),-24+8*math.sin(t),-10),k=k,th=20)
    who(c,t,1.0+.06*(t-29.4)+.08*spring(t,30.5,2.4,9),*shake(t,[(30.5,1.2)],22),0,beh,.7,.5); cap(c,t,[(29.62,31.12,[('عمرك',29.62)],[('ما هتغلبه',30.3,285)])])
# ---------- 31.2 the salary rains in and leaves just as fast
def s_salary(c,t):
    z=1.04+.03*(t-31.2)+.09*spring(t,33.0,2.4,9); v=20000*eio(prog(t,32.95,.42),1.8)*(1-eio(prog(t,33.86,.5),1.6)); dx,dy=shake(t,[(33.02,.9),(33.95,1.1)],20)
    def beh(c):
        notes(c,Cam(),t,31.5,4,26,1200,(300,1100),33.86)
        if t>32.9: s='{:,}'.format(int(v)); g=glyphs(s,BO,250,YEL if t<33.9 else RED,True); c.drawImage(g[0],540+g[1]-g[4],330+g[2],LIN,skia.Paint(Alphaf=prog(t,32.9,.1)))
    who(c,t,z,dx,dy,0,beh,.42,.6); notes(c,Cam(),t,31.6,9,5,1500,(-600,-300),33.86)
    cap(c,t,[(31.3,32.7,[('النهاردة',31.3),('لو',31.89),('حتى',32.05)],[('بياخد',32.62,255)]),(32.95,33.45,[],[('20 ألف جنيه',32.98,255)]),(33.5,34.08,[('مصرفهم',33.5)],[('كلهم',33.9,285)]),(34.14,34.86,[('ويبقى',34.14)],[('شاطر',34.55,290)])])
    if t>34.5: X=lens(t,34.42,34.88,(-330,-420,2300,20,60,200)); slab(c,Cam(),X[:3],X[3:],'you',edge=rgba(170,140,0)) if t>34.66 else None
# ---------- 34.88 you, being upgraded
SK=[('شغلانته',35.3,-1,-1),('Invest',35.88,1,-1),('خبرة',36.5,-1,1),('مهارة',37.05,1,1)]
def s_build(c,t):
    y,z,rx,ry,rz=keys(t,[(34.88,(0,0,0,0,0)),(35.5,(40,-60,-5,9,-1.5)),(36.4,(30,60,5,-9,1.5)),(37.4,(10,-20,-2,3,0)),(37.86,(0,0,0,0,0))],2.4); dx,dy=shake(t,[(a,.6) for _,a,_,_ in SK],14); cam=Cam(dx,y+dy,z,rx,ry,rz); c.save(); paper(c,Cam(dx,y+dy,z,rx,ry,rz)); lv=sum(spring(t,a+.12,1.8,8) for _,a,_,_ in SK)
    def orb(c): [c.drawCircle(0,0,r_,pt(INK,.16,stroke=4)) for r_ in(430,560,700)]; [c.drawCircle(r_*math.cos(t*s+o),r_*math.sin(t*s+o),13,pt(col)) for r_,s,o,col in((430,1.4,0,RED),(560,-1.,2,INK),(700,.8,4,YEL),(560,-1.,5,RED))]
    at(c,cam,(0,-90,420),orb,(0,0,0)); K=[(34.88,(0,0,-1000,0,0,-90)),(35.36,(0,-90,60,-6,16,-4)),(37.52,(0,-90,30,6,-10,2)),(37.86,(0,0,-1000,0,0,-90))]; X=keys(t,K,2.2); e=lv/4
    for i in range(4):   # layers stack up under the card as he grows
        u=spring(t,SK[i][1]+.12,1.8,8)
        if u>.02: at(c,cam,(0,X[1]+lerp(700,46*(i+1),u),X[2]+50*(i+1)),lambda c:c.drawRRect(rr(-CW/2,-CH/2,CW,CH,40),pt((INK,RED,rgba(60,60,66),rgba(255,200,0))[i])),X[3:],.98)
    slab(c,cam,X[:3],X[3:],'you',edge=rgba(170,140,0),sh=300 if t>35 else None)
    for i,(s,a,sx,sy) in enumerate(SK):
        if t<a: continue
        u=spring(t,a,1.7,7)*(1-eio(prog(t,37.45,.3),2)); p=(sx*lerp(1100,265,u),(-90)+sy*lerp(700,430,u)+10*math.sin(t*2+i),-60)
        def chip(c): c.drawRRect(rr(-215,-66,430,132,66),pt((INK,RED)[i%2])); txt(c,s,SE if i!=1 else BO,84 if i!=1 else 76,YEL if i%2==0 else WH,0,28)
        drop(c,cam,p,(0,0,sx*4),430,132,160,.25,66); q=p; at(c,cam,(p[0]*.75,-90+sy*270,60),lambda c:c.drawCircle(0,0,16,pt(INK))); at(c,cam,p,chip,(0,-sx*10,sx*4*sy))
    word3(c,cam,t,34.98,'بيبني نفسه',250,(0,600,-20),a1=35.80); word3(c,cam,t,35.9,'Invest',240,(0,570,-20),f=BO,a1=37.0); word3(c,cam,t,36.6,'في نفسه',140,(0,725,-20),a1=37.0); word3(c,cam,t,37.1,'في شغلانة معينة',150,(0,600,-20),a1=37.48)
    def meter(c): [c.drawRRect(rr(-420+i*106,-26,92,52,14),pt(YEL if i<8*e+.01 else INK,1 if i<8*e+.01 else .16)) for i in range(8)]; [c.drawRRect(rr(-420+i*106,-26,92,52,14),pt(INK,stroke=5)) for i in range(8)]
    if 35.12<t<37.56: at(c,cam,(0,-700,0),meter); c.restore()
# ---------- 37.85 one square a day
def s_daily(c,t):
    def beh(c):
        k=int(105*eio(prog(t,38.0,1.35),1.3)); r=np.random.default_rng(2); c.save(); c.translate(0,-60*(t-37.8))
        for i in range(105):
            x,y=i%7,i//7; g=float(r.uniform(.45,1)); on=i<k; f=hit(t,38.0+1.35*i/105,6) if on else 0; c.drawRRect(rr(1080-150-x*150+6,90+y*150,126,126,24),pt(YEL if on else WH,(g*.9 if on else .06)+.0*f)); 
        c.restore()
    who(c,t,1.1+.05*(t-37.8)+.08*spring(t,38.85,2.4,9),0,0,0,beh,.4,.5); cap(c,t,[(38.05,39.4,[('عمّال',38.05),('بيتعلم',38.25),('منها',38.6)],[('كل يوم',38.86,290)])])
    if t<38.42: X=away(t,37.86); slab(c,Cam(),X[:3],X[3:],'you',edge=rgba(170,140,0))
# ---------- 39.45 full circle
def s_ring(c,t):
    u=eio(prog(t,39.85,1.0),2.2); cam=Cam(0,20*math.sin(t),keys(t,[(39.45,-500),(40.0,0),(41.7,110),(42.06,1150)],2.4),-4+3*math.sin(t),6*math.sin(t*1.2),0); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540,860),1200,[rgba(60,60,68),rgba(12,12,14)]))); rr_=(66,0,0)
    def disc(c):
        for i in range(72): q=math.pi*i/36; on=i/72<u; a,b=(560,640) if i%9==0 else(590,640); c.drawLine(a*math.sin(q),-a*math.cos(q),b*math.sin(q),-b*math.cos(q),pt(YEL if on else WH,1 if on else .25,stroke=12 if i%9==0 else 7))
        o=skia.Rect.MakeLTRB(-500,-500,500,500); c.drawArc(o,-90,360*u,False,pt(YEL,.6,blur=26,stroke=46)); c.drawArc(o,-90,360*u,False,pt(YEL,stroke=26)); c.drawCircle(0,0,500,pt(WH,.13,stroke=5)); w=skia.Path(); w.moveTo(0,0); w.arcTo(o,-90+360*u-50,50,False); w.close(); c.drawPath(w,skia.Paint(AntiAlias=True,Color=YEL,Alphaf=.16*(u<1))); [c.drawCircle(0,0,500+((t*260+i*130)%520),pt(YEL,.22*(1-((t*260+i*130)%520)/520),stroke=6)) for i in range(4)]
    at(c,cam,(0,170,100),disc,rr_); slab(c,cam,(0,-200+14*math.sin(t*2.4),0),(6*math.sin(t*2),360*eio(prog(t,39.8,1.1),2.4)+12*math.sin(t*1.7),-4),'you',k=.74,th=22,edge=rgba(170,140,0))
    k=1-prog(t,41.86,.12); s='%d°'%round(360*u)
    if k>0: g=glyphs(s,BO,300,YEL,True); c.save(); c.translate(540,1385); q=1+.1*hit(t,40.8,7); c.scale(q,q); c.drawImage(g[0],g[1]-g[4],g[2],LIN,skia.Paint(Alphaf=k*prog(t,39.6,.15))); c.restore()
    row(c,t,41.86,[('وعامل',39.5),('مركز',39.68)],1130,92,thin=False); row(c,t,41.86,[('في',40.75),('شغلانته',41.38)],1505,96,thin=False)
# ---------- 42.06 his price on the market
def s_market(c,t):
    r=np.random.default_rng(7); n=8; V=[1080]; [V.append(V[-1]-float((-1 if i in(2,5) else 1)*r.uniform(110,215))) for i in range(n)]
    def beh(c):
        c.save(); c.translate(-20*(t-42),40*(t-42)); [c.drawLine(-200,i*170-400,1700,i*170-400,pt(WH,.08,stroke=2)) for i in range(16)]
        for i in range(n):
            a=42.15+i*.45; u=spring(t,a,1.8,8)
            if t<a: continue
            y0,y1=V[i],V[i+1]; up=y1<y0; col=YEL if up else RED; x=50+i*138; yy=lerp(y0,y1,u); c.drawLine(x,min(y0,yy)-52*u,x,max(y0,yy)+40*u,pt(col,stroke=10)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x-48,min(y0,yy)-4,x+48,max(y0,yy)+4),8,8),pt(col))
        c.restore()
        for i in range(3):
            y=1500-((t*420+i*640)%1900); p=skia.Path(); p.moveTo(880+i*60-60,y+90); p.lineTo(940+i*60-60,y); p.lineTo(1000+i*60-60,y+90); c.drawPath(p,pt(YEL,.85*prog(t,44.9,.3),stroke=30))
    z=1.08+.035*(t-42)+.08*spring(t,44.41,2.3,9)+.07*spring(t,46.17,2.3,9); who(c,t,z,*shake(t,[(44.43,.6),(46.18,.8)],16),0,beh,.4,.55); cap(c,t,[(42.2,44.05,[('وعمّال',42.2)],[('بيغلّي',43.5,290)]),(44.12,44.86,[('في',44.1)],[('قيمة نفسه',44.36,265)]),(44.94,45.98,[('وقيمته',44.94)],[('السوقية',45.3,275)]),(46.05,46.62,[],[('بتزيد',46.1,310)])])
# ---------- 46.6 the factory rises behind him
def s_factory(c,t):
    def beh(c):
        u=[spring(t,48.1+i*.09,1.5,6.5) for i in range(5)]; L=[(-40,330,820),(230,300,560),(470,280,700),(700,250,480),(880,300,860)]
        for i,(x,w,h) in enumerate(L):
            y=1500-h*u[i]
            if i in(0,2,4):
                for q in(.25,.62): 
                    cx=x+w*q; c.drawRect(skia.Rect.MakeXYWH(cx,y-250*u[i],54,280),pt(rgba(70,68,72))); c.drawRect(skia.Rect.MakeXYWH(cx,y-250*u[i]+24,54,26),pt(YEL))
                    for s in range(7): v=(t*.5+s/7+i*.13)%1; c.drawCircle(cx+27+v*150,y-250*u[i]-v*430,24+v*96,pt(rgba(190,188,184),.30*(1-v)*min(1,u[i]),blur=12))
            c.drawRect(skia.Rect.MakeXYWH(x,y,w-14,1200),pt(rgba(46,45,50))); p=skia.Path(); [ (p.moveTo(x+k*(w-14)/3,y),p.lineTo(x+k*(w-14)/3,y-60),p.lineTo(x+(k+1)*(w-14)/3,y),p.close()) for k in range(3)]; c.drawPath(p,pt(rgba(46,45,50)))
            [c.drawRRect(rr(x+34+k%3*(w-80)/3,y+60+k//3*110,(w-80)/3-26,60,6),pt(YEL,.75 if (k*7+i)%4 else .2)) for k in range(12)]
    who(c,t,1.05+.04*(t-46.6)+.09*spring(t,48.75,2.3,9),*shake(t,[(48.77,.7)],16),0,beh,.5,.5); cap(c,t,[(47.75,49.2,[('مثلًا',47.8),('أنا',48.08),('داخل',48.28)],[('في مصنع',48.58,285)])])
    if t>48.9: X=keys(t,[(48.86,(420,-420,2200,0,-50,-60)),(49.34,(0,-60,-1240,0,0,0))],2.2); clock3(c,Cam(),X[:3],X[3:],t)
def clock3(c,cam,p,r,t,k=1.):
    sh=r; [at(c,cam,p,lambda c:c.drawCircle(0,0,430,pt(rgba(60,60,66))),r,k,24-5*i) for i in range(5)]; at(c,cam,p,lambda c:img(c,surf('clock',860,860,1.6),860,860),r,k); u=eio(prog(t,50.4,1.15),2.2)
    def h(c):
        for ang,l,w,back_ in((240+270*u,215,30,30),(3240*u,315,18,50)): c.save(); c.rotate(ang); c.drawRRect(rr(-w/2+7,-l+9,w,l+back_,w/2),pt(BK,.22,blur=7)); c.drawRRect(rr(-w/2,-l,w,l+back_,w/2),pt(INK)); c.restore()
        c.save(); c.rotate(t*360/3); c.drawLine(0,60,0,-330,pt(RED,stroke=7)); c.restore(); c.drawCircle(0,0,28,pt(RED)); c.drawCircle(0,0,10,pt(WH))
    at(c,cam,p,h,r,k,-14)
def s_shift(c,t):
    dx,dy=shake(t,[(49.72,1.),(51.4,1.1)],18); z,rx,ry,rz=keys(t,[(49.34,(0,0,0,0)),(50.2,(60,-3,5,-1)),(51.2,(20,4,-6,1)),(52.5,(120,0,0,0))],2.4); cam=Cam(dx,dy,z,rx,ry,rz); d=eio(prog(t,50.4,1.15),2.2); paper(c,cam); kc=lerp(1,.8,eio(prog(t,49.4,.5),2)); c.drawPaint(pt(rgba(30,24,70),.0+.28*math.sin(math.pi*d)*0+.20*d))
    for i in range(3): sx=lerp(-700,700,d); 
    at(c,cam,(lerp(-620,620,d),-560-260*math.sin(math.pi*d),500),lambda c:(c.drawCircle(0,0,150,pt(YEL)),c.drawCircle(0,0,210,pt(YEL,.35,blur=40))))
    X=keys(t,[(49.34,(0,-60,-1240,0,0,0)),(49.84,(0,-440,60,8,-10,-2)),(52.4,(0,-440,60,-4,10,2))],2.2); drop(c,cam,X[:3],X[3:],640,640,240,.3,320) if t>49.5 else None; clock3(c,cam,X[:3],X[3:],t,kc)
    u=spring(t,49.45,1.4,6.5); p=(0,lerp(1500,175,u),-10); r=(-6,5*math.sin(t*1.2),-3); drop(c,cam,p,r,700,430,200,.28,30); at(c,cam,p,lambda c:img(c,surf('punch',820,500,1.8),820,500),r,.86)
    for s,w,a,y in(('8:00','هاوصل',49.68,-28),('5:00','همشي',51.36,142)):
        if t>a:
            def st(c): k=lerp(2.2,1,spring(t,a,2.4,10)); c.scale(k,k); txt(c,s,BO,112,RED,-190,40)
            at(c,cam,p,lambda c:(c.translate(0,y),st(c)),r,.86,-6); 
    slam(c,t,49.7,50.34,'8 هاوصل',190,1600,INK,tilt=-2); slam(c,t,51.38,52.6,'5 همشي',190,1600,INK,tilt=-2)
# ---------- 52.5 home, cafe, backgammon
def s_idle(c,t):
    T_=[('home',53.4,(110,-650,-60)),('cafe',54.5,(400,-470,-120)),('tawla',55.02,(230,-190,-180))]
    def beh(c):
        for i,(n,a,p) in enumerate(T_):
            if t>a: u=spring(t,a,1.7,7); q=(lerp(p[0]+900,p[0],u),p[1]+12*math.sin(t*2+i*2),p[2]+260); rr3=(8*math.sin(t+i),lerp(120,-16+8*math.sin(t*1.3+i),u),lerp(60,(-8,7,-5)[i],u)); drop(c,Cam(),q,rr3,400,400,150,.5,56); at(c,Cam(),q,lambda c:c.drawRRect(rr(-200,-200,400,400,56),pt(rgba(120,110,60))),rr3,1,16); at(c,Cam(),q,lambda c:img(c,surf(n,400,400),400,400),rr3)
    who(c,t,1.0+.03*(t-52.4),0,0,0,beh,.8,.7); cap(c,t,[(52.66,53.68,[('هرجع',53.0)],[('بيتنا',53.4,290)]),(53.75,54.86,[('هقعد',53.78),('على',54.3)],[('القهوة',54.5,285)]),(54.94,55.4,[],[('هلعب طاولة',54.98,250)])])
# ---------- 55.42 ten out of twenty
def s_half(c,t):
    def beh(c):
        for i in range(20):
            x,y=i%4,i//4; a=55.55+.03*i; u=spring(t,a,1.8,8); on=i<10 and t>56.9+.05*i; k=spring(t,56.9+.05*i,2.2,8) if on else 0
            if t>a: c.save(); c.translate(150+x*260,150+y*225-40*(t-55.4)); c.scale(max(.01,u*(1+.0*k)),max(.01,u)); c.rotate(360*k if on else 0); c.drawCircle(0,0,96,pt(WH,.12)); c.drawCircle(0,0,96,pt(WH,.4,stroke=5)); (img(c,surf('coin',160,160),200*k,200*k) if k>.05 else None); c.restore()
    who(c,t,1.06+.035*(t-55.4)+.08*spring(t,56.95,2.3,9),*shake(t,[(56.95,.7)],16),0,beh,.42,.55); cap(c,t,[(55.6,56.55,[('حتى',56.2),('لو',56.42)],[]),(56.6,57.4,[],[('حوّش 10 آلاف',56.62,250)]),(57.55,58.7,[('من',57.58)],[('الـ20 ألف',57.8,270)])])
def s_nofree(c,t):
    def beh(c):
        for s,a,y,col in(('Financial',58.8,480,YEL),('Freedom',59.4,645,WH)):
            u=spring(t,a,1.9,8); im,l,tp,w,mid,bw=flat(s,BO,int(230*fitk(s,585)),col)
            if t>=a: c.save(); c.clipRect(skia.Rect.MakeLTRB(0,y+tp-30,W,y+tp+im.height()+10)); c.translate(0,(1-u)*260); c.drawImage(im,754+l-mid,y+tp,LIN,skia.Paint()); c.restore()
    who(c,t,1.05+.05*(t-58.7),*shake(t,[(59.7,.9)],18),0,beh,.7,.5); v=eio(prog(t,59.64,.2),2)
    if v>0: p=skia.Path(); p.moveTo(1050,560); p.lineTo(lerp(1050,300,v),lerp(560,680,v)); c.drawPath(p,pt(RED,.6,blur=20,stroke=40)); c.drawPath(p,pt(RED,stroke=26))
    cap(c,t,[(58.86,59.98,[],[('مش هيبقى عنده',58.88,235)])])
# ---------- 60.0 the price tag climbs
def tag3(c,cam,p,r,t,k=1.):
    w,h=560,760; [at(c,cam,p,lambda c:c.drawRRect(rr(-w/2+6,-h/2+130,w-12,h-140,30),pt(rgba(170,140,0))),r,k,16-4*i) for i in range(4)]; at(c,cam,p,lambda c:img(c,surf('tag',w,h),w,h),r,k)
    def face(c):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-230,60,460,280))
        for i in range(4): y=330-((t*330+i*110)%440); q=skia.Path(); q.moveTo(-110,y+60); q.lineTo(0,y-20); q.lineTo(110,y+60); c.drawPath(q,pt(INK,1-abs(y-170)/260 if abs(y-170)<260 else 0,stroke=34))
        c.restore()
    at(c,cam,p,face,r,k)
def s_tag(c,t):
    sw=26*math.exp(-(t-60)*1.3)*math.sin((t-60)*6.5)+5*math.sin(t*2); y=lerp(-1500,-330,spring(t,60.05,1.2,4.5)); k=1.0+.10*spring(t,60.66,2.2,8)+.10*spring(t,61.16,2.2,8)+.12*spring(t,61.63,2.2,8)
    def beh(c):
        c.drawPaint(pt(YEL,.10)); at(c,Cam(),(230,y,240),lambda c:c.drawLine(0,-300*k,0,-2200,pt(WH,.7,stroke=7)),(0,0,sw*.4)); 
        if t<61.72: tag3(c,Cam(),(230,y,240),(4*math.sin(t*2),20*math.sin(t*1.8),sw),t,k)
    who(c,t,1.05+.04*(t-60)+.06*spring(t,60.66,2.3,9),0,0,0,beh,.42,.55); cap(c,t,[(60.04,61.05,[('بس',60.04),('عمّال',60.25)],[('بيغلّي',60.6,290)]),(61.12,61.95,[('في تمنه',61.12)],[('كل يوم',61.46,280)])])
    if t>=61.72: X=keys(t,[(61.72,(230,-330,240,0,10,4)),(62.02,(0,60,-1290,0,0,0))],2.2); tag3(c,Cam(),X[:3],X[3:],t,k)
# ---------- 62.0 twenty becomes thirty, fifty, sixty
COL=[('20',62.1,-660,1.,INK),('30',63.66,-220,1.5,INK),('50',64.31,220,2.5,INK),('60',64.96,660,3.,YEL)]; UN=330
def s_grow(c,t):
    x,y,z,rx,ry,rz=keys(t,[(62.02,(-640,-160,300,0,0,0)),(62.7,(-600,-160,380,0,-8,0)),(63.45,(-560,-170,300,0,-8,0)),(63.9,(-210,-260,130,0,-6,-1)),(64.55,(200,-430,60,-2,0,0)),(65.2,(440,-560,0,-3,6,1)),(65.6,(420,-540,60,-3,6,1)),(66.2,(0,-330,-900,0,0,0)),(66.62,(0,-330,-860,0,0,0)),(66.84,(640,-650,700,0,0,0))],2.4); dx,dy=shake(t,[(63.7,.7),(64.35,.9),(65.0,1.2),(66.1,1.)],20); cam=Cam(x+dx,y+dy,z,rx,ry,rz); paper(c,Cam(x+dx,y+dy,z,rx,ry,rz)); at(c,cam,(0,300,300),lambda c:c.drawRect(skia.Rect.MakeXYWH(-4000,0,8000,3400),pt(INK,.07))); at(c,cam,(0,300,60),lambda c:c.drawLine(-1300,0,1300,0,pt(INK,stroke=12)))
    sp=spring(t,66.06,1.6,7)
    for i,(s,a,cx,hh,col) in enumerate(COL):
        if t<a-.1: continue
        u=spring(t,a-.1,1.6,6.5); h=max(4,hh*UN*u); w=330; ex=max(0,(hh-1)*UN) if i else 0
        at(c,cam,(cx+50,300,240),lambda c:c.drawRect(skia.Rect.MakeXYWH(-w/2,-h,w,h),pt(BK,.2,blur=34)))
        for d in range(8): at(c,cam,(cx,300,150-d*18),lambda c:c.drawRRect(rr(-w/2,-h,w,h,16),pt(rgba(196,164,0) if col==YEL else rgba(62,62,68))))
        def face(c):
            c.drawRRect(rr(-w/2,-h,w,h,16),pt(col)); n=int(h//66); [c.drawLine(-w/2+26,-j*66-33,w/2-26,-j*66-33,pt(WH if col!=YEL else INK,.13,stroke=5)) for j in range(n)]
            if sp>0 and i: eh=ex*sp; c.drawRRect(rr(-w/2,-hh*UN,w,eh,16),pt(YEL)); c.drawRRect(rr(-w/2,-hh*UN,w,eh,16),pt(INK,stroke=8))
        at(c,cam,(cx,300,14),face); v=20 if i==0 else round(lerp(int(COL[i-1][0]),int(s),min(1,eio(prog(t,a-.08,.34),2)))); at(c,cam,(cx,300-h-50,0),lambda c:(c.scale(1+.25*hit(t,a,7),1+.25*hit(t,a,7)),txt(c,str(v),BO,190,INK,0,0),None)); at(c,cam,(cx,300-h-250,0),lambda c:txt(c,'ألف',MD,70,INK,0,0) if i==0 else None)
        for j in range(3 if i else 0): coin(c,cam,(cx-90+j*90,300-h-330-60*j-40*math.sin(t*3+j)-lerp(500,0,spring(t,a+.08*j,1.5,6)),-20),(60+30*math.sin(t*2+j),t*120+j*50,0),.8)
    if t>66.0:
        def ln(c): q=eio(prog(t,66.02,.3),2); [c.drawLine(960-j*60,0,960-j*60-34,0,pt(RED,stroke=14)) for j in range(int(33*q))]
        at(c,cam,(0,300-UN,-20),ln); g=spring(t,66.1,1.9,8); at(c,cam,(-190,-1190,-40),lambda c:(c.scale(max(.01,g),max(.01,g)),c.drawRRect(rr(-560,-190,1120,380,90),pt(INK)),txt(c,'Surplus',BO,270,YEL,0,92)),(0,0,-5))
    slam(c,t,62.16,62.95,'الـ20 ألف',200,330,INK,tilt=-2); slam(c,t,63.08,64.22,'هيبقوا',210,330,INK,tilt=-2); slam(c,t,65.92,66.72,'هيبقى عنده',175,1560,INK,tilt=-2)
# ---------- 66.8 not saving: raising yourself
def s_save(c,t):
    def beh(c):
        im,l,tp,w,mid,bw=flat('تحوّش',SE,470,WH); [c.drawImage(im,540+l-mid+(-1)**i*(60*(t-67)),260+i*470+tp,LIN,skia.Paint(Alphaf=.16*prog(t,66.9,.4))) for i in range(4)]
    who(c,t,1.6+.03*(t-66.8),0,0,0,beh,.42,.5); cap(c,t,[(66.95,68.7,[('مش',66.95),('شرط',67.13)],[('تحوّش',67.8,300)])]); v=eio(prog(t,68.12,.24),2)
    if v>0 and t<68.8: a=1-prog(t,68.7,.1); p=skia.Path(); p.moveTo(880,1290); p.lineTo(lerp(880,200,v),lerp(1290,1410,v)); c.drawPath(p,pt(RED,.6*a,blur=20,stroke=40)); c.drawPath(p,pt(RED,a,stroke=26))
def s_worth(c,t):
    T=[(70.42,1.),(70.98,1.2)]; u=spring(t,70.38,1.4,6)
    def beh(c):
        c.drawPaint(pt(YEL,.05+.30*max(hit(t,a,4) for a,_ in T))); 
        if t>70.3: [c.drawLine(540,560,540+2200*math.cos(q),560+2200*math.sin(q),pt(YEL,.17*u,stroke=80)) for q in [i*math.pi/9+t*.3 for i in range(18)]]; at(c,Cam(),(0,-330,300),lambda c:c.drawRRect(rr(-CW/2,-CH/2,CW,CH,40),pt(YEL,.55*u,blur=80)),(0,0,-6),1.25); slab(c,Cam(),(0,lerp(900,-330,u),300),(8*math.sin(t*1.6),lerp(200,14*math.sin(t*1.2),u),-6),'you',k=1.25+.14*spring(t,70.95,2.2,8),th=22,edge=rgba(170,140,0))
        else: [c.drawLine(-100,300+i*230+80*math.sin(t+i),1200,200+i*230,pt(YEL,.10*prog(t,69.1,.6),stroke=4)) for i in range(6)]
    who(c,t,1.06+.03*(t-68.9)+.10*spring(t,70.42,2.3,9),*shake(t,T,20),0,beh,.4,.55); cap(c,t,[(68.95,70.25,[],[('المهم',68.96,290)]),(70.35,71.48,[],[('تغلّي نفسك',70.4,275)])])
def s_combo(c,t):
    m=eio(prog(t,73.2,.34),2.4); b=spring(t,73.5,1.8,7)
    def beh(c):
        c.drawPaint(pt(YEL,.06+.4*hit(t,73.52,3.5)))
        if t>73.5: [c.drawLine(540,600,540+2200*math.cos(q),600+2200*math.sin(q),pt(YEL,.20*b,stroke=80)) for q in [i*math.pi/9+t*.3 for i in range(18)]]
        for n,a,sx,rz in(('you',71.5,1,7),('note',71.74,-1,-9)):
            if t<a: continue
            u=spring(t,a,1.5,6.5); y_=n=='you'; x=lerp(sx*1300,lerp(320*sx,130 if y_ else 300,m),u); yy=lerp(-420,-560 if y_ else -270,m); w,h=(CW,CH) if y_ else(620,290); slab(c,Cam(),(x,yy+14*math.sin(t*2+sx),250 if y_ else 170),(8*math.sin(t*1.5),sx*lerp(-24,-6,m),lerp(rz,-6 if y_ else 5,m)),n,k=(.85 if y_ else 1.1)*(1+.16*b),w=w,h=h,th=14,edge=rgba(170,140,0) if y_ else GD)
    who(c,t,1.08+.03*(t-71.5)+.09*spring(t,73.52,2.3,9),*shake(t,[(73.52,1.3)],22),0,beh,.42,.55)
    cap(c,t,[(71.55,72.95,[('أو',71.55)],[('تحوّش',71.72,290)]),(73.2,73.76,[],[('كومبو',73.24,310)]),(73.82,75.5,[('ما',73.82),('بينهم',74.0)],[('كلهم',74.2,300)])])
# ---------- the running order
def s_back2(c,t):
    who(c,t,1.12+.03*(t-17.2)+.4*(1-out(prog(t,17.16,.55)))+.07*spring(t,18.24,2.3,9),0,0,0,lambda c:None,1,1); cap(c,t,[(17.42,18.12,[],[('الكريدت كارد',17.42,225)]),(18.2,19.1,[],[('عليك',18.22,300)])])
    if t<17.75: x=keys(t,[(17.2,(0,0,-900,0,0,-90)),(17.75,(1500,-300,-300,30,150,-20))],2.); slab(c,Cam(),x[:3],x[3:],k=.92)
    if t>18.72: u=eio(prog(t,18.72,.3),2.2); c.save(); c.translate(540,lerp(2700,960,u)); c.rotate(10*(1-u)); c.scale(1.9,1.9); c.drawPath(zig2(800,1460),pt(BK,.4,blur=30)); img(c,surf('receipt',800,1460,1.6),800,1460); c.restore()
SEQ=[(0,None),(17.24,s_back2),(19.02,s_bill),(23.88,s_pay),(27.04,s_loom),(29.44,s_never),(31.24,s_salary),(34.88,s_build),(37.86,s_daily),(39.45,s_ring),(42.08,s_market),(46.62,s_factory),(49.34,s_shift),(52.46,s_idle),(55.42,s_half),(58.78,s_nofree),(60.0,s_tag),(62.02,s_grow),(66.84,s_save),(68.9,s_worth),(71.5,s_combo)]
CUTW=[(9.74,1),(29.44,-1),(46.62,1),(52.46,-1),(58.78,1)]; EYES=[(27.04,INK),(42.08,rgba(18,18,20)),(66.84,YEL)]
def whip(t):
    for T,s in CUTW:
        if T-.2<t<T: return -1500*s*((t-T+.2)/.2)**2.6
        if T<=t<T+.24: return 1500*s*(1-(t-T)/.24)**2.6
    return 0
def draw(c,t):
    if t<17.24: A.draw(c,t); return
    i=max(j for j,q in enumerate(SEQ) if q[0]<=t+1e-6); SEQ[i][1](c,t)
    if 23.72<t<24.02: pass
    for T,col in EYES: eye(c,t,T,col,ring=YEL if col!=YEL else INK)
    if 39.2<t<39.45: u=eio(prog(t,39.2,.24),2); q=skia.Path(); q.addRect(skia.Rect.MakeWH(W,HH)); q.addCircle(540,760,1500*(1-u)); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q,pt(rgba(14,14,16))); c.drawCircle(540,760,1500*(1-u),pt(YEL,stroke=16))
    for T in(31.24,46.62,55.42,60.0,68.9): c.drawPaint(pt(WH,.22*hit(t,T,16))) if 0<=t-T<.3 else None
    if t>END-.2: c.drawPaint(pt(BK,prog(t,END-.2,.18)))
FASTS=A.FASTS[:-1]+[(15.1,17.8),(18.2,18.4),(18.7,19.6),(20.2,20.65),(21.9,24.95),(24.95,25.15),(26.1,27.45),(27.3,27.5),(27.9,28.1),(28.55,28.8),(30.48,30.7),(31.5,34.4),(34.6,35.5),(35.85,36.0),(36.5,36.65),(37.05,37.2),(37.86,38.45),(39.2,41.0),(41.7,42.5),(48.1,48.4),(48.88,49.85),(50.4,51.55),(53.38,53.6),(54.48,54.7),(55.0,55.25),(56.88,57.5),(60.0,60.6),(61.6,62.5),(63.5,65.3),(65.6,67.2),(70.35,70.75),(71.5,72.0),(73.2,73.75)]
PEAK=[(1.56,2.0),(3.2,3.62),(4.95,5.4),(6.02,6.12),(12.78,13.02),(16.6,16.95),(17.2,17.62),(18.74,19.02),(23.6,23.96),(26.8,27.04),(34.66,34.95),(37.5,38.3),(39.45,39.6),(41.9,42.08),(49.05,49.6),(61.8,62.1),(65.75,66.1),(66.7,66.84)]
GAP=1.10; GA,GB=21.95,22.25
def src(t): return t if t<GA else GA+(t-GA)*(GB+GAP-GA)/(GB-GA) if t<GB else t+GAP   # reel time -> time of the uncut voice
def frame2(t0):
    t=src(t0)
    A.S=A.S or skia.Surface(W,HH); S=A.S; n=1 if whip(t) else 18 if any(a<=t<=b for a,b in PEAK) else 7 if any(a<=t<=b for a,b in FASTS) else 1; acc=None
    for i in range(n):
        c=S.getCanvas(); c.save(); c.clear(BK); draw(c,min(END-.001,max(0,src(t0+(i/n-.5)*.019*(n>1))))); c.restore(); q=S.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); acc=q if acc is None else acc+q
    acc/=n; w=whip(t)
    if w: d=min(abs(t-T) for T,_ in CUTW); v=int(min(700,abs(whip(t+.01)-whip(t-.01)) if d>.02 else 330))|1; acc=np.roll(acc,int(w),1); q=np.concatenate([acc[:,-700:],acc,acc[:,:700]],1); q=cv2.blur(cv2.blur(q,(v,1)),(max(1,v//2)|1,1)); acc=q[:,700:-700]
    a=acc.clip(0,255).astype(np.uint8); c=S.getCanvas(); c.save(); c.drawImage(skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType),0,0); c.drawImageRect(GR[int(t*25)%5],skia.Rect.MakeWH(W,HH),LIN,None); c.restore(); return S
if __name__=='__main__':
    if sys.argv[4]=='still':
        for x in sys.argv[5].split(','): frame2(float(x)).makeImageSnapshot().save(OUT+'/n%06.2f.png'%float(x),skia.kPNG)
    else:
        i,n=int(sys.argv[5]),int(sys.argv[6]); N=int((END-GAP)*FPS); a,b=N*i//n,N*(i+1)//n; fn=OUT+'/f%03d'%i; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','%dx%d'%(W,HH),'-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',fn+'.tmp.mp4'],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(frame2(k/FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait(); os.rename(fn+'.tmp.mp4',fn+'.mp4')
