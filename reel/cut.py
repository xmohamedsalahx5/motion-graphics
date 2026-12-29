"""cut.py SRC OUT: the raw cut of cut.json (guest only), vertical, no design. Shots of the host are covered by a card where the insert will go."""
import json, sys, subprocess, numpy as np, cv2, soundfile as sf, skia, os
H=os.path.dirname(os.path.abspath(__file__)); src,out=sys.argv[1:3]; S=[(float(a),float(b),t) for a,b,t in json.load(open(H+'/cut.json'))]; FPS=25; W,HH=1080,1920
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','2','-ar','48000',out+'.wav'],check=True); y,sr=sf.read(out+'.wav')
A=[]; T=[]; pos=0; GAP=0
for a,b,_ in S:
    n0=round(pos/sr*FPS); x=y[int(a*sr):int(b*sr)].copy(); k=int(.012*sr); x[:k]*=np.linspace(0,1,k)[:,None]; x[-k:]*=np.linspace(1,0,k)[:,None]; T.append(pos/sr); A.append(x); pos+=len(x)
a=np.concatenate(A); sf.write(out+'.wav',a,sr); D=pos/sr; print('duration %.2f'%D)
json.dump([[round(t,2),*s] for t,s in zip(T,S)],open(out+'.json','w'),ensure_ascii=False)
c=cv2.VideoCapture(src); w,h=int(c.get(3)),int(c.get(4)); F=[]; need=[]
for i in range(int(D*FPS)):
    t=i/FPS; j=max(k for k in range(len(T)) if T[k]<=t); need.append(min(S[j][0]+t-T[j],S[j][1]-.04))
def ref(t): c.set(cv2.CAP_PROP_POS_MSEC,t*1000); return cv2.resize(c.read()[1],(64,36)).astype(float)
R={'guest':ref(142.),'host':ref(32.),'wide':ref(52.)}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,HH),'-r',str(FPS),'-i','-','-i',out+'.wav','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
card=None; log=[]; last=-9
for i,t in enumerate(need):
    f=round(t*FPS)
    if not 0<f-last<12: c.set(cv2.CAP_PROP_POS_FRAMES,f)
    else:
        for _ in range(f-last-1): c.grab()
    if f!=last: im=c.read()[1]; last=f
    s=cv2.resize(im,(64,36)).astype(float); k=min(R,key=lambda q:np.abs(s-R[q]).mean()); k='label' if k=='guest' and 158.2<t<162.9 else k; log.append(k)   # label: the show's own pop-up is on screen, so crop above it
    cw=h*9/16; z=.66 if k=='label' else 1; cw*=z; x0=(.265 if k=='wide' else .39 if k=='label' else .42)*w-cw/2
    if k=='host':
        if card is None:
            sk=skia.Surface(W,HH); cv=sk.getCanvas(); cv.clear(skia.Color(22,22,24)); sys.path.insert(0,H+'/../engine'); from type_ar import Word
            wd=Word('هنا لقطة توضيحية',H+'/../fonts/private/GraphikArabic-Light.otf',72,None); P=wd.path(0); b=P.computeTightBounds(); cv.translate(540-b.centerX(),960-b.centerY()); cv.drawPath(P,skia.Paint(Color=skia.Color(200,200,200),AntiAlias=True)); card=sk.toarray(colorType=skia.kBGRA_8888_ColorType)[:,:,:3].copy()
        o=card
    else: o=cv2.resize(im[:int(h*z),int(x0):int(x0+cw)],(W,HH),interpolation=cv2.INTER_CUBIC)
    p.stdin.write(np.ascontiguousarray(o).tobytes())
p.stdin.close(); p.wait()
r=[]; [r.append([k,i/FPS]) for i,k in enumerate(log) if i==0 or log[i-1]!=k]; print([(k,round(t,2)) for k,t in r]); print({k:round(log.count(k)/FPS,1) for k in set(log)})
