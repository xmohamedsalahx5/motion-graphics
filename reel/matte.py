"""matte.py SRC MODEL OUT k n [T1]: cut the speaker out of every source frame the reel uses (alpha pngs). k of n workers, one cut at a time."""
import sys, json, os, cv2, numpy as np, onnxruntime as ort; S,M,O=sys.argv[1:4]; k,n=int(sys.argv[4]),int(sys.argv[5]); T1=float(sys.argv[6]) if len(sys.argv)>6 else 1e9
C=[(float(a),float(b),c) for a,b,c in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cut.json'))]; o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1; s=ort.InferenceSession(M,o); t=0; cap=cv2.VideoCapture(S)
for i,(a,b,_) in enumerate(C):
    if t<T1 and i%n==k:
        r=[np.zeros([1,1,1,1],np.float32)]*4; f0,f1=int(a*25)-6,int(b*25)+14; cap.set(cv2.CAP_PROP_POS_FRAMES,max(0,f0)); prev=None
        for f in range(max(0,f0),f1):
            ok,im=cap.read()
            if not ok: break
            g=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(32,18)).astype(float)
            if prev is not None and np.abs(g-prev).mean()>14: r=[np.zeros([1,1,1,1],np.float32)]*4   # new angle: forget the old one
            new=prev is None or r[0].size==1; prev=g; x=(im[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
            for _ in range(3 if new else 1): _,al,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.375],np.float32)))
            cv2.imwrite(O+'/%05d.png'%f,(al[0,0]*255).astype(np.uint8))
    t+=b-a
