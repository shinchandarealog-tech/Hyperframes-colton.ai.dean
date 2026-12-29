"""voice + song + sfx on the 125 BPM grid. usage: mix.py <song stereo 48k wav> <vo wav> <workspace assets dir> <out.wav>
The song is the client's choice (copyrighted) and is not stored in git."""
import sys,subprocess,numpy as np
song,vo,A,out=sys.argv[1:5];SR=48000;END=78.72;N=int(END*SR);B=.48
def rd(f,ch=2): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
db=lambda d:10**(d/20)
def put(y,x,t,g=1,fi=.004,fo=.02):
    x=x.copy();a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]
    i=int(round(t*SR));
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(y)-i);y[i:i+n]+=x[:n]*g
# --- song: ONE continuous sung take, no edits. 151.20 -> 229.92 puts the "udi udi jaye" chorus (205.92) exactly on the drop (54.72)
s=rd(song);M=s[int(151.2*SR):int(151.2*SR)+N].copy();a=int(.05*SR);M[:a]*=np.linspace(0,1,a)[:,None]
# --- voice: split after "...try करके देखे" so the chorus can hit for 8 beats
v=rd(vo,1);k=int(54.745*SR);V=np.zeros((N,1),np.float32);put(V,v[:k],0);put(V,v[k:],54.745+3.84)
# level: steady and low while anyone is talking, one slow swell at the chorus and one at the logo (no pumping between words)
kf=[(0,-14.5),(54.05,-14.5),(54.72,-6),(58.0,-6),(58.62,-14.5),(75.9,-14.5),(76.5,-6),(END,-6)]
t=np.arange(N)/SR;d=np.interp(t,*zip(*kf));w=np.interp(d,[-14.5,-6],[1,0])[:,None]
eq=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","equalizer=f=2200:t=q:w=0.7:g=-6,highpass=f=70","-f","f32le","-"],input=M.tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2)[:N]
M=((M*(1-w)+eq*w)*db(d)[:,None]).astype(np.float32)   # presence dip leaves room for the words
f=int(1.1*SR);M[-f:]*=np.linspace(1,0,f)[:,None]**1.2
# --- sfx, placed by their loudest point. (file, peak s, beat, gain dB, max len)
X=np.zeros((N,2),np.float32);K=A+"/sfx/kit/transitions/";W=A+"/sfx/transitions/"
import json,os
for fn,pk,b,gd,ml in json.load(open(os.path.dirname(os.path.abspath(__file__))+"/sfx.json")):
    x=rd(f"{A}/{fn}");x=x[:int(ml*SR)] if ml else x;x/=np.abs(x).max()+1e-6;pk=np.abs(x).max(1).argmax()/SR if pk is None else pk;put(X,x,b*B-pk,db(gd),.004,.06)
V=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5","-f","f32le","-"],input=V.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,1)[:N]
V=V*db(-15.4)/np.sqrt((V[int(1*SR):int(54*SR)]**2).mean())   # evened out, then everything goes up together
y=V+M+X
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","volume=1.0dB,alimiter=limit=0.77:attack=2:release=60:level=false","-c:a","pcm_s16le",out],input=y.astype(np.float32).tobytes(),check=True)
r=lambda z,a,b:round(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
print('voice',r(V,0,54),'music under',r(M,1,54),'drop',r(M,54.8,58.5),'sfx',r(X,0,78))
