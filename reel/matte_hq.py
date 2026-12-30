"""matte_hq.py SRC BIREFNET.onnx OUT step phase : fine cut-out (hair, shoulders, mic arm) of every step-th source frame shown with something behind the speaker."""
import sys, os, cv2, numpy as np, openvino as ov
S,M,O=sys.argv[1:4]; step,ph=int(sys.argv[4]),int(sys.argv[5]); sys.argv=['x',S,'.','.']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import reel as Q
SHOW=[(0,1.98),(6.18,12.95),(26.98,34.92),(37.84,39.48),(42.04,49.36),(52.4,62.06),(66.7,74.74)]   # reel times where graphics pass behind him
N=sorted({Q.srcf(k/25) for a,b in SHOW for k in range(int(a*25),int(b*25)+1)}); N=[f for f in N if Q.kind(f)!='host']; K=[f for i,f in enumerate(N) if i==0 or f-1 not in N or f+1 not in N or f%step==0][ph::1]
print(len(N),'frames,',len(K),'keys',flush=True); core=ov.Core(); m=core.compile_model(M,'CPU',{'INFERENCE_PRECISION_HINT':'bf16','PERFORMANCE_HINT':'LATENCY'})
for n,f in enumerate(K):
    fn=O+'/%05d.png'%f
    if os.path.exists(fn): continue
    im=cv2.resize(Q.grab(f),(1920,1080),interpolation=cv2.INTER_CUBIC) if Q.grab(f).shape[0]<1080 else Q.grab(f); x0=140 if Q.kind(f)=='guest' else 0; q=cv2.resize(im[:,x0*3//2:x0*3//2+1080],(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255; q=((q-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    y=m(q)[0][0,0]; a=1/(1+np.exp(-y)); A=np.zeros((1440,2560),np.uint8); A[:,x0*2:x0*2+1440]=(cv2.resize(a,(1440,1440),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8); cv2.imwrite(fn+'.t.png',A); os.rename(fn+'.t.png',fn)
print('done')
