"""proaudio.py CUTWAV OUT : voice and sound design for the rebuilt opening (18.3 s), or the whole reel when given its length."""
import sys, os, subprocess, numpy as np, soundfile as sf; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../engine'); import sound as S; from scipy import signal
SR=48000; src,o=sys.argv[1:3]; D=float(sys.argv[3]) if len(sys.argv)>3 else 18.3; v=o+'.voice.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-t',str(D),'-ac','1','-af','highpass=f=75,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-2','-ar',str(SR),v],check=True); x,_=sf.read(v); GAP=1.10 if D>20 else 0; full=D
if GAP:   # the silence before 'May'
    a,b=int(22.17*SR),int((22.17+GAP)*SR); f_=240; q=np.linspace(0,1,f_); x=np.concatenate([x[:a-f_],x[a-f_:a]*(1-q)+x[b-f_:b]*q,x[b:]]); D-=GAP; _cue=S.cue; S.cue=lambda t,*k,**w:_cue(t if t<21.95 else max(21.95,t-GAP),*k,**w)
S.cue(0,x,20*np.log10(np.abs(x).max()))
T=lambda d:np.arange(int(d*SR))/SR
def boom(d=.9,f=48,drive=2.4): t=T(d); return np.tanh(drive*np.sin(2*np.pi*(f*t+70*(1-np.exp(-t*26))/26*2.2))*np.exp(-t*5.2))+.25*S.bp(S.nz(d),900,5200)*np.exp(-t*60)
def swoosh(d,a,b,peak=.6,pan=0): return S.air(d,a,b,peak)
def riser(d): t=T(d); return (S.bp(S.nz(d),1200,9000)*.7+.35*signal.sawtooth(2*np.pi*np.cumsum(140*2**(2*t/d))/SR))*(t/d)**2.6
def tear(d=.25): t=T(d); return S.bp(S.nz(d),1500,8000)*(.4+.6*(np.random.default_rng(2).random(len(t)//400+1).repeat(400)[:len(t)]))*np.sin(np.pi*t/d)
def slash(d=.3): t=T(d); return S.bp(S.nz(d),2500,12000)*np.exp(-t*14)*np.minimum(1,t*90)
for t,g in((0,-9),(.86,-8),(1.52,-6)): S.cue(t,boom(),g); S.cue(t,slash(.2),g-12)
S.cue(1.05,riser(.86),-19); S.cue(1.62,swoosh(.62,250,7000,.55),-9); S.cue(1.97,boom(.7,60),-12); S.cue(2.18,swoosh(.7,500,4200,.35),-17)
S.cue(3.12,swoosh(.6,300,6500,.5),-11); S.cue(3.70,S.wood(150),-16); S.cue(3.62,tear(.28),-25)
for i in range(7): S.cue(3.3+.045*i,S.click(1300+80*i),-28,(-.3,.3)[i%2])
S.cue(4.03,boom(.8,55),-9); 
for i in range(2): S.cue(4.04+.13*i,S.bp(signal.square(2*np.pi*620*T(.09)),200,3500)*np.hanning(len(T(.09))),-22)
S.cue(4.12,S.pop(420),-18); S.cue(4.90,swoosh(.6,300,7000,.5),-11); S.cue(5.12,slash(.26),-21)
for i in range(16): S.cue(5.34+.60*(i/16)**.8,S.click(900+70*i),-24)
S.cue(5.93,S.glass(1568),-17); S.cue(5.98,S.glass(2093),-19); S.cue(5.94,riser(.24),-22); S.cue(6.10,swoosh(.55,300,8000,.35),-10); S.cue(6.18,boom(.5,70),-15)
S.cue(6.45,S.bp(S.nz(1.8),300,1400)*np.linspace(0,1,int(1.8*SR))**2,-29)
for i,t in enumerate((6.8,7.1,7.4,7.7,8.0,8.2)): S.cue(t,S.marimba((330,392,440,523,587,659)[i]),-24)
S.cue(8.74,boom(.9,44),-8); t=T(.55); S.cue(8.72,np.sin(2*np.pi*np.cumsum(900*np.exp(-t*4))/SR)*np.exp(-t*4),-23); S.cue(9.52,swoosh(.46,400,9000,.5),-8)
S.cue(11.7,boom(.6,58),-15); S.cue(11.66,swoosh(.35,600,5000,.5),-19); S.cue(12.2,boom(.6,58),-14); S.cue(12.5,slash(.4),-13)
S.cue(12.72,swoosh(.3,500,8000,.85),-10); S.cue(13.0,boom(1.,46,3),-6); S.cue(13.0,S.struck and S.glass(700),-20); S.cue(13.06,S.pop(260),-17)
S.cue(14.28,swoosh(.34,400,7000,.8),-12); S.cue(14.6,boom(.9,52,3),-7); S.cue(14.6,slash(.25),-14)
S.cue(15.28,swoosh(.38,300,8000,.85),-10); S.cue(15.62,boom(1.1,40,3.4),-5); S.cue(15.62,slash(.35),-12); t=T(.9); S.cue(15.72,np.sin(2*np.pi*np.cumsum(520*np.exp(-t*2.4))/SR)*np.exp(-t*3),-24)
S.cue(16.16,boom(.5,60),-10); S.cue(16.58,boom(.6,54),-8); S.cue(16.7,swoosh(.5,300,7000,.6),-11); S.cue(17.2,swoosh(.6,400,8000,.25),-9); S.cue(17.44,S.thud(),-18)
# bed: dark pulse, 96 bpm, thins out under the voice
n=int(D*SR); t=np.arange(n)/SR; b=np.zeros(n); q=60/96
for i in range(int(D/q*2)):
    a=int(i*q/2*SR); u=T(.28); f=(55,55,65.4,49)[(i//16)%4]; m=min(len(u),n-a); y=np.tanh(1.6*signal.sawtooth(2*np.pi*f*u))*np.exp(-u*(11 if i%2 else 7)); y=signal.sosfilt(signal.butter(2,420,fs=SR,output='sos'),y); b[a:a+m]+=y[:m]*(.9 if i%4==0 else .5)
    h=S.bp(S.nz(.05),6000,14000)*np.exp(-T(.05)*80); m=min(len(h),n-a); b[a:a+m]+=.10*h[:m]*(i%2)
for i,ch in enumerate(((110,130.8,164.8),(110,130.8,164.8),(130.8,164.8,196),(98,123.5,146.8))*12):
    a=int(i*8*q/2*2*SR/2)
    if a<n: u=T(8*q/2); m=min(len(u),n-a); b[a:a+m]+=(sum(np.sin(2*np.pi*f*u+.4*np.sin(2*np.pi*.3*u)) for f in ch)*.09*np.sin(np.pi*u/u[-1]))[:m]
env=signal.sosfiltfilt(signal.butter(1,3,fs=SR,output='sos'),np.abs(x[:n] if len(x)>=n else np.pad(x,(0,n-len(x))))); b*=1-.5*np.clip(env/np.percentile(env,85),0,1); b*=np.clip((D-t)/.6,0,1); exec(open(H+'/filmcues.py').read()) if D>20 else None
S.cue(0,b,-17); S.mix(o,D)
