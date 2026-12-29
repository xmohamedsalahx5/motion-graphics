"""audio.py CUTWAV OUT: his voice + generated effects + a quiet bed that ducks under him."""
import sys, os, subprocess, re, numpy as np, soundfile as sf; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../engine'); import sound as S; from scipy import signal
SR=48000; src,out=sys.argv[1:3]; v=out+'.voice.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-af','highpass=f=75,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-2','-ar',str(SR),v],check=True); x,_=sf.read(v); D=len(x)/SR
S.cue(0,x,20*np.log10(np.abs(x).max()))
code=open(H+'/reel.py').read(); sh=[(float(a),k) for a,k in re.findall(r"\((\d+(?:\.\d+)?),(?:g\((?:[^'])*?\)|ins\(\w+\)),'([TP]?)'\)",code)]; print(len(sh),'shots')
for t,k in sh:
    if k=='T':
        S.cue(t-.12,S.air(.5,400,6500,.55),-17)
        for i in range(6): S.cue(t+(0,.05,.10,.13,.17,.21)[i]+.08,S.click(700+90*i),-27,(-.4,.4)[i%2])
    elif t: S.cue(t-.06,S.air(.3,700,5000,.5),-24)
for t in (0,.86,1.52): S.cue(t,S.thud(),-10)
for t in (2.0,4.05,5.25,8.04,8.8,11.72,13.9,15.4,19.38,27.15,27.76,30.1,32.86,33.86,34.5,38.8,45.65,48.68,49.6,51.35,53.35,54.88,56.92,57.3,59.6,60.6,62.3,66.05,67.85,70.57,71.76,73.8): S.cue(t,S.thud(),-19); S.cue(t,S.pop(300),-27)
S.cue(15.3,S.air(1.0,120,1500,.92),-15); S.cue(16.3,S.thud(),-7); S.cue(16.3,S.bp(S.nz(.9),60,900)*np.exp(-S.T(.9)/.18),-12)
for i in range(16): S.cue(23.95+.9*(i/16)**.7,S.click(1500+25*i),-27)
S.cue(24.9,S.glass(1500),-22); S.cue(26.5,S.thud(),-13); S.cue(26.5,S.marimba(196),-18); S.cue(26.62,S.marimba(165),-18)
S.cue(20.5,S.wood(180),-18)
for i,t in enumerate((34.9,35.35,35.85,36.4,36.95)): S.cue(t+.12,S.wood(170+26*i),-15,(-.35,.35)[i%2])
S.cue(39.75,S.air(1.2,900,7000,.8),-21); S.cue(40.9,S.glass(2100),-20)
for i,t in enumerate((43.0,43.6,44.2,44.8,45.4)): S.cue(t+.3,S.marimba((262,294,330,392,440)[i]),-20)
for i in range(22): S.cue(49.4+.14*i,S.click(2200 if i%2 else 1700),-25,.2)
for i,(t,n) in enumerate(((63.4,2),(64.1,4),(64.75,6))):
    for k in range(n): S.cue(t+.045*k,S.click(500+60*k),-21); S.cue(t+.045*k,S.bp(S.nz(.05),2000,9000)*np.linspace(1,0,2400),-27)
    S.cue(t+.05*n,S.glass(1600+260*i),-22)
S.cue(70.57,S.glass(1320),-23)
# bed: slow minor chords and a soft pulse, 90 bpm
n=int(D*SR); t=np.arange(n)/SR; b=np.zeros(n); bar=60/90*4; ch=[(110,164.8,220,261.6),(87.3,174.6,220,261.6),(130.8,196,261.6,329.6),(98,146.8,196,246.9)]
for i in range(int(D/bar)+1):
    a,z=int(i*bar*SR),min(n,int((i+1)*bar*SR+.6*SR)); u=np.arange(max(0,z-a))/SR
    if len(u)==0: break
    e=np.minimum(1,u/.7)*np.clip((bar+.6-u)/.6,0,1); b[a:z]+=e*sum(np.sin(2*np.pi*f*u+.3*np.sin(2*np.pi*.4*u))+.35*np.sin(4.01*np.pi*f*u) for f in ch[i%4])*.11
    for k in range(8):
        p=a+int(k*bar/8*SR); q=np.arange(int(.35*SR))/SR; m=min(len(q),n-p)
        if m>0: b[p:p+m]+=(.30*np.sin(2*np.pi*ch[i%4][0]*q)*np.exp(-q/.09)*(k%2==0)+.10*np.sin(2*np.pi*ch[i%4][1+k%3]*2*q)*np.exp(-q/.06))[:m]
b=signal.sosfilt(signal.butter(2,2600,fs=SR,output='sos'),b); env=signal.sosfiltfilt(signal.butter(1,3,fs=SR,output='sos'),np.abs(x)); duck=1-.55*np.clip(env/np.percentile(env,85),0,1); b=b*duck*np.minimum(1,t/1.5)*np.clip((D-t)/1.2,0,1); S.cue(0,b,-21)
S.mix(out,D); m,_=sf.read(out); r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9); print('voice rms %.1f, bed rms %.1f, length %.2f'%(r(x),r(b/np.abs(b).max()*10**(-21/20)),len(m)/SR))
