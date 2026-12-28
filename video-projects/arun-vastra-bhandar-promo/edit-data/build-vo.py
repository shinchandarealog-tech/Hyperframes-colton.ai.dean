"""Clean-take voiceover. usage: build-vo.py <raw vo> <out.wav>; writes vo-map.json next to this file"""
import sys,json,os,subprocess,numpy as np
SR=48000
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(raw,np.float32)
# (label, source in, source out, pause after)
S=[("hook",3.10,6.28,.12),("hook2",6.63,8.46,.26),("name",8.99,11.56,.20),("queue",13.00,19.19,.26),("crowd",19.68,22.84,.14),
("trust",23.32,27.32,.34),("collection",46.05,50.72,.12),("explore",51.10,54.86,.26),("gents",62.17,67.40,.26),
("ladies",67.90,72.05,.0),("ladies2",78.845,82.30,.30),("safari",85.03,88.65,.14),("vip",89.08,91.63,.26),("pack",92.26,95.57,.32),
("try",96.64,97.53,.07),("try2",97.83,101.50,.28),("fabric",103.97,108.44,.18),("genuine",109.72,113.43,.34),("cta",133.86,142.11,.14),("cta2",142.50,144.44,.0)]
TEMPO=1.05
# pauses: comma-type joins 0.07 s, sentence ends 0.16 s, hard joins 0; silence inside a segment is squeezed to 0.09 s
G={"hook":.07,"hook2":.15,"name":.12,"queue":.16,"crowd":.07,"trust":.18,"collection":.07,"explore":.16,"gents":.16,"ladies":0,"ladies2":.18,"safari":.08,"vip":.14,"pack":.18,"try":.05,"try2":.16,"fabric":.10,"genuine":.18,"cta":.07,"cta2":0}
def squeeze(s,keep=.09,lim=.13):
    h=int(.01*SR); e=np.array([np.sqrt((s[k:k+h]**2).mean()) for k in range(0,len(s)-h,h)]); q=e<10**(-38/20); o=[];k=0;last=0
    while k<len(q):
        if q[k]:
            j=k
            while j<len(q) and q[j]: j+=1
            edge=k==0 or j==len(q); d=(j-k)*h; want=int((.02 if edge else keep)*SR)
            if d>int((.02 if edge else lim)*SR):
                a=k*h; b=j*h
                if k==0: cut=(0,b-want)
                elif j==len(q): cut=(a+want,len(s))
                else: cut=(a+want//2,b-want//2)
                o.append(s[last:cut[0]].copy()); last=cut[1]
            k=j
        else: k+=1
    o.append(s[last:].copy()); n=int(.004*SR)
    for r in o:
        if len(r)>2*n: r[:n]*=np.linspace(0,1,n); r[-n:]*=np.linspace(1,0,n)
    return np.concatenate(o)
out=[np.zeros(int(.08*SR),np.float32)];m=[];t=.08
for l,a,b,_ in S:
    g=G[l]; s=squeeze(x[int(a*SR):int(b*SR)])
    m.append(dict(id=l,src=a,start=round(t/TEMPO,3),end=round((t+len(s)/SR)/TEMPO,3))); out+=[s,np.zeros(int(g*SR),np.float32)]; t+=len(s)/SR+int(g*SR)/SR
y=np.concatenate(out)
p=subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",
f"atempo={TEMPO},highpass=f=75,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7","-ar","48000",sys.argv[2]],input=y.tobytes(),check=True)
json.dump(m,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"vo-map.json"),"w"),indent=0)
print(round(t/TEMPO,2)); [print(q) for q in m]
