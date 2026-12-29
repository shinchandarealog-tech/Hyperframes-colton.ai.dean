"""Original upbeat, fresh BGM (no samples, no licence issues). 113.5 BPM, D major."""
import numpy as np,wave,sys
SR=44100; BAR=44.4/21; B=BAR/4; N=int(49.5*SR); rng=np.random.default_rng(7)
L=np.zeros(N);R=np.zeros(N);t_=lambda d:np.arange(int(d*SR))/SR
def add(x,at,g=1,p=0):
    i=int(at*SR); 
    if i>=N:return
    x=x[:N-i]; L[i:i+len(x)]+=x*g*np.sqrt((1-p)/2)*1.41; R[i:i+len(x)]+=x*g*np.sqrt((1+p)/2)*1.41
f=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.1):  # marimba/kalimba
    t=t_(d);w=2*np.pi*f(m)*t
    return (np.sin(w)*np.exp(-t*5)+.35*np.sin(4*w)*np.exp(-t*16)+.12*np.sin(9.2*w)*np.exp(-t*40))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.05)
def pad(m,d):
    t=t_(d);x=sum(np.sin(2*np.pi*f(m)*k*(1+dt)*t+ph)/k**1.7 for k in (1,2,3) for dt,ph in((-.0025,0),(.0025,1.3)))
    return x*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.4)*.5
def bass(m,d):
    t=t_(d);w=2*np.pi*f(m)*t;return (np.sin(w)+.3*np.sin(2*w)+.12*np.sin(3*w))*np.minimum(1,t/.008)*np.exp(-t*2.2)*np.minimum(1,(d-t)/.03)
def kick():
    t=t_(.35);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*11)
def noise(d,lo):
    x=rng.standard_normal(int(d*SR));X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/SR);X[fr<lo]=0;X[fr>11000]=0;return np.fft.irfft(X,len(x))
def shaker(): t=t_(.09);return noise(.09,5000)*np.exp(-t*55)*np.minimum(1,t/.01)
def clap():
    t=t_(.22);x=noise(.22,1100);e=sum(np.where(t>=o,np.exp(-(t-o)*60),0) for o in(0,.011,.023))+.35*np.exp(-t*20);return x*e*.4
def tabla(m,b=0):
    t=t_(.3);return np.sin(2*np.pi*(f(m)*t+b*(1-np.exp(-t*25))))*np.exp(-t*17)
K,SHK,CL=kick(),shaker(),clap()
CH=[(38,[62,66,69,73]),(43,[62,67,71,74]),(47,[62,66,71,74]),(45,[61,64,69,73])]  # D G Bm A
PAT=[(0,0,12),(1.5,2,12),(2,1,12),(2.5,3,12),(3.5,2,12)]
PAT2=[(0,3,12),(.5,2,12),(1.5,1,12),(2,3,12),(3,2,12),(3.5,1,12)]
for b in range(21):
    T=b*BAR;root,c=CH[b%4]
    lull=b in(10,); full=b>=2 and not lull
    for m in c:add(pad(m,BAR+.35),T,.055,(m%5-2)*.2)
    for q,i,o in(PAT if b%2==0 else PAT2):
        add(pluck(c[i]+o),T+q*B,.20,.25);add(pluck(c[i]+o,.8),T+(q+.75)*B,.05,-.6)
    if full:
        for q,d in((0,1.4),(1.5,.5),(2.5,1.2)):add(bass(root,d*B),T+q*B,.30)
        for q in(0,2):add(K,T+q*B,.5)
        if b>=4:
            for q in(1,3):add(CL,T+q*B,.20,.05)
            for q,m,v in((.75,57,.10),(1.5,62,.09),(2.75,57,.10),(3.25,62,.08),(3.5,64,.08)):add(tabla(m,2),T+q*B,v,-.3)
        for e in range(8):add(SHK,T+e*B/2,.10 if e%2 else .06,.35)
for i,m in enumerate([50,62,66,69,74,78]):add(pad(m,4.9) if m<70 else pluck(m,2.5),44.4,.07 if m<70 else .16,(i-2.5)*.15)
for i,m in enumerate([74,78,81,86,90]):add(pluck(m,2),44.4+i*B/2,.15,(-1)**i*.4)
add(K,44.4,.45);add(bass(38,2.5),44.4,.3)
for ch in(L,R): # small room
    d=ch.copy()
    for ms,g in((37,.16),(61,.12),(97,.08),(149,.05)):
        k=int(ms*SR/1000);ch[k:]+=d[:-k]*g
x=np.tanh(np.stack([L,R],1)*1.1);n=np.arange(N)/SR
x*=(np.minimum(1,n/.25)*np.clip((49.5-n)/2.2,0,1))[:,None];x*=.8/np.abs(x).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
