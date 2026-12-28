"""Original festive Indian bed (santoor / dholak / tanpura / ghungroo). usage: music-bed.py <seconds> <out.wav>"""
import sys, numpy as np, wave
SR=44100; D=float(sys.argv[1]); N=int((D+3)*SR); rng=np.random.default_rng(7)
L=np.zeros(N); R=np.zeros(N); BPM=104; b=60/BPM; bar=4*b
def add(s,t,g=1,pan=0.):
    i=int(t*SR)
    if i<0 or i+len(s)>N: return
    s=s[:N-i]; L[i:i+len(s)]+=s*g*np.cos((pan+1)*np.pi/4); R[i:i+len(s)]+=s*g*np.sin((pan+1)*np.pi/4)
def f(m): return 440*2**((m-69)/12)
def pluck(m,dur=1.6,br=1.0):
    t=np.arange(int(dur*SR))/SR; o=np.zeros_like(t); fr=f(m)
    for n in range(1,13):
        if fr*n>12000: break
        for d in (-.0009,.0011): o+=np.sin(2*np.pi*fr*n*(1+d+.00012*n*n)*t)*np.exp(-t*(2.2+1.1*n))/n**(1.25/br)
    o[:60]*=np.linspace(0,1,60); o+=rng.standard_normal(len(t))*np.exp(-t*400)*.15
    return o*.4*np.minimum(1,(dur-t)*8)
def tan(m,dur=4):
    t=np.arange(int(dur*SR))/SR; o=np.zeros_like(t)
    for n in range(1,16):
        o+=np.sin(2*np.pi*f(m)*n*t+n*n*.3)*np.exp(-t*.9)*np.exp(-((n-(2+9*np.exp(-t*1.1)))/3.5)**2)
    return o*.12*np.minimum(1,t*30)*np.minimum(1,(dur-t)*3)
def dha(lo=78,g=1):
    t=np.arange(int(.42*SR))/SR; fr=lo*(1+.9*np.exp(-t*28)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*9)*g
def na(fr=430):
    t=np.arange(int(.16*SR))/SR; return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*1.52*t)+.3*np.sin(2*np.pi*fr*2.31*t))*np.exp(-t*38)+rng.standard_normal(len(t))*np.exp(-t*260)*.4
def ghu(g=1):
    t=np.arange(int(.12*SR))/SR; o=sum(np.sin(2*np.pi*q*t+i) for i,q in enumerate((5200,6350,7480,8900)))
    return o*np.exp(-t*45)*.12*g
def manj():
    t=np.arange(int(1.6*SR))/SR; return sum(np.sin(2*np.pi*q*t)*a for q,a in ((2350,1),(3530,.6),(5290,.35)))*np.exp(-t*3.6)*.12
# D bilawal-bhupali phrases (2 bars, eighth notes; 0 = rest)
A=[74,0,76,78,81,0,83,81, 78,0,76,78,74,0,0,0]
B=[81,0,83,86,83,81,78,0, 76,78,81,78,76,0,74,0]
C=[78,78,81,0,83,81,86,0, 88,86,83,81,83,0,81,0]
E_=[86,0,83,81,78,0,81,78, 76,0,78,76,74,0,69,74]
seq=[A,A,B,E_,C,B,A,E_]; chords=[(50,57,66),(50,57,66),(47,54,62),(45,57,64),(43,55,59),(50,57,66),(47,54,62),(45,57,64)]
nb=int(D/bar)+2
for k in range(nb):
    T=k*bar
    for j,m in enumerate((57,62,62,50)): add(tan(m),T+j*b,.55,(-.4,.3,.4,-.2)[j])
    c=chords[(k//2)%8]
    for j in range(8): add(pluck(c[(0,2,1,2,0,2,1,2)[j]],1.2,.8),T+j*b/2,.16,-.35)
    if k<nb-2:
        ph=seq[(k//2)%8]; ph=ph[:8] if k%2==0 else ph[8:]
        for j,m in enumerate(ph):
            if m:
                tt=T+j*b/2+rng.normal(0,.004); add(pluck(m),tt,.42,.25); add(pluck(m,.5),tt+b/4,.12,.5)
                add(pluck(m),tt+b*.75,.09,-.6)
    if k>=2:   # keherwa: dha ge na ti na ka dhi na
        for j,(l,h) in enumerate(((1,1),(.55,0),(0,.9),(0,.35),(.0,.8),(.35,.3),(.8,.0),(0,.9))):
            tt=T+j*b/2+rng.normal(0,.003)
            if l: add(dha(80 if j<4 else 92),tt,.75*l)
            if h: add(na(),tt,.2*h,.15)
        for j in range(16): add(ghu((1,.35,.6,.35)[j%4]),T+j*b/4,.32,.45)
    if k%4==0: add(manj(),T,.6,-.3)
# light hall
ir=int(1.3*SR); t=np.arange(ir)/SR
for ch,s in ((L,1),(R,2)):
    r=np.random.default_rng(s).standard_normal(ir)*np.exp(-t*4.5); r[:400]=0; r=np.convolve(r,np.ones(6)/6,'same')
    n=len(ch)+ir; F=int(2**np.ceil(np.log2(n))); w=np.fft.irfft(np.fft.rfft(ch,F)*np.fft.rfft(r,F),F)[:len(ch)]
    ch+=w/np.abs(w).max()*np.abs(ch).max()*.16
x=np.stack([L,R],1)[:int(D*SR)]; x=np.tanh(x/np.abs(x).max()*1.5)*.8
n=int(.4*SR); x[:n]*=np.linspace(0,1,n)[:,None]; n=int(2.2*SR); x[-n:]*=np.linspace(1,0,n)[:,None]
w=wave.open(sys.argv[2],'wb'); w.setparams((2,2,SR,0,'NONE','')); w.writeframes((x*32767).astype('<i2').tobytes())
