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
out=[np.zeros(int(.12*SR),np.float32)];m=[];t=.12
for l,a,b,g in S:
    s=x[int(a*SR):int(b*SR)].copy(); n=int(.008*SR); s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n)
    m.append(dict(id=l,src=a,start=round(t,3),end=round(t+b-a,3))); out+=[s,np.zeros(int(g*SR),np.float32)]; t+=len(s)/SR+int(g*SR)/SR
y=np.concatenate(out)
p=subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",
"highpass=f=75,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7","-ar","48000",sys.argv[2]],input=y.tobytes(),check=True)
json.dump(m,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"vo-map.json"),"w"),indent=0)
print(round(t,2)); [print(q) for q in m]
