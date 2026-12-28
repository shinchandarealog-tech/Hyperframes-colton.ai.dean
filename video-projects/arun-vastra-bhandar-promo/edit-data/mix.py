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
# --- song: instrumental passages under the voice, chorus at the drop and the outro. (video t0, t1, song t)  song beat = odd multiple offset of 0.48
s=rd(song);M=np.zeros((N,2),np.float32)
for a,b,q in ((0,14.4,123.36),(14.4,28.8,237.6),(28.8,43.2,123.36),(43.2,54.72,237.6),(54.72,58.56,205.92),(58.56,72.96,123.36),(72.96,76.32,237.6),(76.32,END,205.92)):
    pre=.24 if q==205.92 else .02
    put(M,s[int((q-pre)*SR):int((q+b-a+.02)*SR)],a-pre,1,.2 if pre>.1 else .02,.02)
# --- voice: split after "...try करके देखे" so the chorus can hit for 8 beats
v=rd(vo,1);k=int(54.745*SR);V=np.zeros((N,1),np.float32);put(V,v[:k],0);put(V,v[k:],54.745+3.84)
# ducking from voice envelope
h=480;e=np.array([np.sqrt((V[i:i+h]**2).mean()) for i in range(0,N,h)]);on=(e>db(-38)).astype(float)
g=np.zeros(len(on));c=0.
for i,x in enumerate(np.maximum.reduce([np.roll(on,-j) for j in range(0,9)])): c+=(x-c)*(.22 if x>c else .045);g[i]=c
duck=np.interp(np.arange(N),np.arange(len(g))*h,g)[:,None]
eq=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","equalizer=f=2200:t=q:w=0.8:g=-5","-f","f32le","-"],input=M.tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2)[:N]
M=(M*db(-3.2)*(1-duck)+eq*db(-14.5)*duck).astype(np.float32)   # room for the voice: dip its presence band too
f=int(.5*SR);M[-f:]*=np.linspace(1,0,f)[:,None]**1.2
# --- sfx, placed by their loudest point. (file, peak s, beat, gain dB, max len)
X=np.zeros((N,2),np.float32);K=A+"/sfx/kit/transitions/";W=A+"/sfx/transitions/"
import json,os
for fn,pk,b,gd,ml in json.load(open(os.path.dirname(os.path.abspath(__file__))+"/sfx.json")):
    x=rd(f"{A}/{fn}");x=x[:int(ml*SR)] if ml else x;x/=np.abs(x).max()+1e-6;put(X,x,b*B-pk,db(gd),.004,.06)
y=V*1.0+M+X
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","volume=-2.6dB,alimiter=limit=0.80:attack=2:release=60:level=false","-c:a","pcm_s16le",out],input=y.astype(np.float32).tobytes(),check=True)
r=lambda z,a,b:round(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
print('voice',r(V,0,54),'music under',r(M,1,54),'drop',r(M,54.8,58.5),'sfx',r(X,0,78))
