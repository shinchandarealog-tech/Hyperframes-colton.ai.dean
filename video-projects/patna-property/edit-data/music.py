"""Original premium real-estate BGM (synthesised, no samples or licence issues). ~96 BPM, A minor / C major."""
import numpy as np,wave,sys
SR=44100;CUT=29/30;BAR=(49.8-CUT)/20;B=BAR/4;END=54.5-CUT;N=int(END*SR);rng=np.random.default_rng(11);L=np.zeros(N);R=np.zeros(N)
t_=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def add(x,at,g=1,p=0):
    i=int(at*SR)
    if i>=N:return
    x=x[:N-i];L[i:i+len(x)]+=x*g*np.sqrt(1-p);R[i:i+len(x)]+=x*g*np.sqrt(1+p)
def piano(m,d=2.2):
    t=t_(d);x=sum(np.sin(2*np.pi*f(m)*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.6+.9*k))/k**1.35 for k in range(1,7) if f(m)*k<9000)
    return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.1)
def strings(m,d):
    t=t_(d);v=1+.0025*np.sin(2*np.pi*5*t);ph=np.cumsum(v)/SR
    x=sum(np.sin(2*np.pi*f(m)*k*(1+dt)*ph+o)/k**1.5 for k in(1,2,3,4)for dt,o in((-.003,0),(.003,2)))
    return x*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6)*.5
def bass(m,d):
    t=t_(d);w=2*np.pi*f(m)*t;return(np.sin(w)+.35*np.sin(2*w)+.1*np.sin(3*w))*np.minimum(1,t/.01)*np.exp(-t*1.4)*np.minimum(1,(d-t)/.04)
def noise(d,lo,hi=11000):
    x=rng.standard_normal(int(d*SR));X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);X[(q<lo)|(q>hi)]=0;return np.fft.irfft(X,len(x))
tk=t_(.4);K=np.sin(2*np.pi*(46*tk+8*(1-np.exp(-tk*26))))*np.exp(-tk*9)
th=t_(.07);H=noise(.07,6500)*np.exp(-th*60)
tc=t_(.2);C=noise(.2,1300,8000)*np.exp(-tc*28)*.35
CH=[(45,[57,60,64,69]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])] # Am F C G
ARP=[0,2,1,3,2,1,3,2]
for b in range(20):
    T=b*BAR;r,c=CH[b%4];g=b>=3 and b not in(15,)
    for i,m in enumerate(c):add(strings(m+12*(i==0),BAR+.7),T,.05 if g else .042,(i-1.5)*.25)
    for e,i in enumerate(ARP):add(piano(c[i]+12),T+e*B/2,(.17 if e%4==0 else .11),.3*(-1)**e)
    add(piano(r,3),T,.12)
    if g:
        for q,d in((0,1.6),(1.75,.7),(2.5,1.4)):add(bass(r-(12 if r>45 else 0),d*B),T+q*B,.30)
        for q in range(4):add(K,T+q*B,.36)
        for q in(1,3):add(C,T+q*B,.22)
        for q in range(4):add(H,T+(q+.5)*B,.10,.3)
    if b%4==3 and b>=7:
        for i,m in enumerate([79,83,86,91]):add(piano(m,1.2),T+(2+i*.5)*B,.06,.4)
T=49.8-CUT
for m in(48,60,64,67,72):add(strings(m,4.7),T,.06)
for i,m in enumerate([48,60,67,72,76,79,84]):add(piano(m,4),T+i*.09,.15,(i-3)*.12)
add(K,T,.4)
for ch in(L,R):
    d=ch.copy()
    for ms,g in((43,.2),(71,.16),(113,.12),(173,.09),(257,.06)):k=int(ms*SR/1000);ch[k:]+=d[:-k]*g
x=np.tanh(np.stack([L,R],1));n=np.arange(N)/SR;x*=(np.minimum(1,n/.2)*np.clip((END-n)/2.4,0,1))[:,None];x*=.8/np.abs(x).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
