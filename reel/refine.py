"""refine.py SRC KEYS OUT k n : turn the BiRefNet keys into a steady alpha for every shown frame. Missing frames follow the motion of their neighbours;
pixels where the picture stands still take the middle value of the frames around them, so chair, mic arm and edges never flicker. Also writes the empty room of each angle."""
import sys, os, glob, cv2, numpy as np
S,K,O=sys.argv[1:4]; k,n=int(sys.argv[4]),int(sys.argv[5]); sys.argv=['x',S,'.','.']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import reel as Q
cv2.setNumThreads(1); KEY=sorted(int(f[-9:-4]) for f in glob.glob(K+'/?????.png')); KS=set(KEY); rd=lambda f:cv2.resize(cv2.imread(K+'/%05d.png'%f,0),(1280,720),interpolation=cv2.INTER_AREA); small=lambda f:cv2.resize(Q.grab(f),(1280,720),interpolation=cv2.INTER_AREA); gray=lambda f:cv2.cvtColor(small(f),cv2.COLOR_BGR2GRAY)
if k<0:
    for kd in('guest','wide'):
        F=[f for f in KEY if Q.kind(f)==kd]; F=F[::max(1,len(F)//36)]; X=np.stack([small(f) for f in F]).astype(np.float32); A=np.stack([cv2.dilate(rd(f),np.ones((9,9)))>12 for f in F]); X[A]=np.nan; import warnings; warnings.simplefilter('ignore'); B=np.nanmedian(X,0); hole=np.isnan(B[...,0]).astype(np.uint8); B=cv2.inpaint(np.nan_to_num(B).astype(np.uint8),hole,7,cv2.INPAINT_TELEA); cv2.imwrite(O+'/room_%s.png'%kd,B)
    sys.exit()
N=sorted(KS|{f+1 for f in KEY if f+2 in KS}); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy,xx=np.mgrid[0:720,0:1280].astype(np.float32); cache={}
def alpha(f):
    if f in cache: return cache[f]
    if f in KS: a=cv2.imread(K+'/%05d.png'%f,0).astype(np.float32)
    else:
        g=gray(f); R=[]
        for q in(f-1,f+1): fl=dis.calc(g,gray(q),None); fl=cv2.resize(fl,(2560,1440))*2; Y,X=np.mgrid[0:1440,0:2560].astype(np.float32); R.append(cv2.remap(cv2.imread(K+'/%05d.png'%q,0).astype(np.float32),X+fl[...,0],Y+fl[...,1],cv2.INTER_LINEAR))
        a=(R[0]+R[1])/2
    if len(cache)>12: cache.pop(next(iter(cache)))
    cache[f]=a; return a
for f in N[len(N)*k//n:len(N)*(k+1)//n]:
    kd=Q.kind(f); near=[q for q in range(f-3,f+4) if q in set(N) and Q.kind(q)==kd]; G=np.stack([cv2.GaussianBlur(gray(q),(0,0),1.5) for q in near]).astype(np.float32); mv=cv2.resize(cv2.GaussianBlur(cv2.dilate(G.max(0)-G.min(0),np.ones((7,7))),(0,0),3),(2560,1440)); w=np.clip((mv-5)/7,0,1); a=w*alpha(f)+(1-w)*np.median(np.stack([alpha(q) for q in near]),0)
    if kd=='wide': a[1010:,1000:]=0; a[:,1500:]=0     # table, books and the far side of the room
    a=np.clip((a/255-.10)/.82,0,1); a=cv2.GaussianBlur(a,(0,0),.7); cv2.imwrite(O+'/%05d.png'%f,(a*255).astype(np.uint8))
