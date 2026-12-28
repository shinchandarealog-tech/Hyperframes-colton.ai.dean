"""v4 beat cut. usage: build-cut-v4.py <raw dir> <probe.txt> <cache dir> <out.mp4>
Song = 125 BPM -> 1 beat = 0.48 s; every cut sits on a beat. Each shot: HLG->Rec.709 when needed,
crop, speed, then its own LUT (white balance + exposure match + one shared look)."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,subprocess,json,hashlib
import numpy as np
from concurrent.futures import ThreadPoolExecutor
# beat, clip, source in, speed, (zoom,cx,cy)
E=[(0,'3774',5.9,1.2),(2,'0350',.5,1.5),(6,'0394',4.5,.72),(10,'3769',2.2,1),(13,'3773',.6,1.3),(15,'0391',2.2,1.5),
(19,'3774',.8,1.2),(22,'0391',.1,1),(25,'3773',2.0,1),(28,'0394',8.0,1.3),(31,'0356',.6,1.2,(1.25,.5,.9)),(33,'3938',2.4,1,(1.15,.5,.9)),
(35,'0355',.05,1.2,(1.35,.5,1)),(37,'0379',4.4,1.2,(1.25,.5,.9)),(42,'0351',.2,1.4),(45,'0378',.9,1),(47,'0372',.2,1.4),(49,'0376',2.15,1.1,(1.25,.5,.8)),
(55,'0353',.6,1.2),(57,'0354',.05,1.2,(1.25,.5,.9)),(59,'3937',1.2,1.2),(62,'0352',2.4,1),(63,'3937',6.0,1.2),(65,'3927',6.0,1,(1.25,.65,.6)),(67,'0358',.3,1),
(70,'0371',1.4,1.2,(1.3,.4,.85)),(72,'0373',2.4,1.2),(75,'0367',.15,1),(77,'3936',13.42,.75,(1.35,.35,.62)),(80,'0370',2.7,1.3),(82,'0374',.5,1),
(85,'0381',.4,1.2,(1.25,.5,.75)),(88,'0387',.4,1.1),(93,'0383',4.6,1.15),(98,'0384',8.8,1.15),
(105,'3805',19.8,1),(107,'3811',4.2,1),(108,'3870',11.2,1),(110,'3928',8.0,1),(112,'3933',6.0,1),
(114,'3819',3.2,1),(114.5,'3809',6.9,1),(115,'3816',6.8,1),(115.5,'3806',5.0,1),(116,'3817',11.6,1),(116.5,'3811',2.2,1),  # flash cuts on the person, every half beat
(117,'3859',10.2,1),(117.5,'3862',11.6,1),(118,'3859',7.3,1),(118.5,'3870',14.0,1),(119,'3864',8.2,1),(119.5,'3861',8.5,1),
(120,'3903',6.2,1),(120.5,'3928',14.0,1),(121,'3928',5.2,1),(121.5,'3903',10.4,1),
(122,'3823',9.6,1.1),(124,'3831',1.2,1),(126,'3822',2.8,1),(128,'3863',.8,1),(130,'3859',14.6,1),(132,'3864',3.2,1),(134,'3886',1.2,1),(136,'3889',.5,1),
(137,'3903',2.8,1),(139,'3927',.9,1.1,(1.35,.45,.8)),(142,'3891',12.6,1,(1.25,.4,.7)),(143,'3920',13.5,1,(1.3,.55,.6)),
(145,'3936',17.5,1),(147,'0352',.4,1),(148,'0373',1.0,1),(149,'0378',1.5,1),(150,'0388',4.9,1.1,(1.15,.5,.8)),(152,'3768',1.0,1.2),(154,'0395',5.3,1,(1.22,.5,1))]
B=.48; ENDB=164; FPS=30
def main():
    raw,probe,cache,out=sys.argv[1:5]; os.makedirs(cache,exist_ok=True)
    hdr={l.split()[0][4:] for l in open(probe) if 'b67' in l}; dur={l.split()[0][4:]:float(l.split()[1]) for l in open(probe)}
    fr=[round(e[0]*B*FPS) for e in E]+[round(ENDB*B*FPS)]
    lum=np.array([.2126,.7152,.0722]); MX=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
    def hlg(v):
        """iPhone HLG (BT.2020) -> display-referred Rec.709"""
        l=np.where(v<=.5,v*v/3,(np.exp((v-.55991073)/.17883277)+.28466892)/12)
        Y=l@np.array([.2627,.6780,.0593]); l=l*np.maximum(Y,1e-6)[...,None]**.2*1000/203*.66
        l=l@MX.T; m=np.maximum(l.max(-1,keepdims=True),1e-6); k=.55; W=4.2
        t=np.where(m>k,k+(1-k)*(1-np.exp(-(m-k)/(1-k)*1.05))/(1-np.exp(-(W-k)/(1-k)*1.05)),m); l=l*np.minimum(t,1)/m
        Y=(l@lum)[...,None]; l=Y+(l-Y)*np.clip(1-(m-1)*.25,.35,1)   # bright lamps roll to white, not neon
        return np.clip(l,0,1)**(1/2.2)
    def cube(i):
        """match this shot to the shared look, measured on 3 frames"""
        e=E[i];c,s,sp=e[1:4];n=(fr[i+1]-fr[i])/FPS*sp; px=[];H=c in hdr
        nf=f"{cache}/m-{c}-{s}-{sp}-{fr[i+1]-fr[i]}.npy"
        for f in (.1,.5,.85) if not os.path.exists(nf) else ():
            r=subprocess.run(["ffmpeg","-v","error","-ss",str(s+n*f),"-i",f"{raw}/IMG_{c}.MOV","-frames:v","1","-vf",f"scale=136:240:in_color_matrix={'bt2020' if H else 'bt709'},format=rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout
            px.append(np.frombuffer(r,np.uint8).reshape(-1,3)/255)
        if px: np.save(nf,np.concatenate(px))
        x=np.load(nf); x=hlg(x) if H else x
        Y=x@lum;p0,p1=np.percentile(Y,[62,96]);sat=(x.max(1)-x.min(1))/(x.max(1)+1e-3)
        m=(Y>p0)&(Y<=p1)&(x.max(1)<.985)&(sat<.42); w=x[m].mean(0) if m.sum()>300 else np.ones(3)
        w/=w@lum; k=np.clip(w**-.6,.82,1.22)
        Y=np.clip(x*k,0,1)@lum; lo=min(np.percentile(Y,1.5)*.7,.07);hi=np.clip(np.percentile(Y,99),.86,1.0)
        med=np.clip((np.median(Y)-lo)/(hi-lo),.05,.95); g=np.clip(np.log(.52)/np.log(med),.78,1.12 if H else 1.0)
        N=33;q=np.linspace(0,1,N);R=np.stack(np.meshgrid(q,q,q,indexing='ij'),-1)
        v=(hlg(R) if H else R)*k; v=np.clip((v-lo)/(hi-lo),0,None); v=np.where(v>.88,.88+(1-np.exp(-(v-.88)/.12))*.12,v)
        v=np.clip(v,0,1)**g; v=v*.80+(v*v*(3-2*v))*.20                 # gentle contrast
        L=(v@lum)[...,None]; S=((v.max(-1)-v.min(-1))/(v.max(-1)+1e-3))[...,None]
        ns=np.clip(1-S/.22,0,1)*np.clip((L-.55)/.3,0,1)                # near-white walls: pull the tint out
        v=L+(v-L)*(((1.02 if H else 1.13)-.10*S)*(1-.55*ns))
        v=v+(1-L)**3*np.array([-.008,.003,.000])+L**2*(1-L)*np.array([.034,.012,-.026]) # deep-green blacks, golden highs
        v=np.clip(v,0,1).transpose(2,1,0,3).reshape(-1,3)       # red fastest
        o=f"{cache}/g{i:02d}.cube";open(o,'w').write(f"LUT_3D_SIZE {N}\n"+'\n'.join('%.5f %.5f %.5f'%tuple(t) for t in v)+'\n')
        return o,hashlib.md5(v.tobytes()).hexdigest()[:6]
    def seg(i):
        e=E[i];c,s,sp=e[1:4];q,cx,cy=e[4] if len(e)>4 else (1,.5,.5);n=fr[i+1]-fr[i]
        if s+n/FPS*sp>dur[c]-.02: print("SHORT",e,round(dur[c],2),round(s+n/FPS*sp,2));return None
        lut,h=cube(i);o=f"{cache}/{hashlib.md5(repr((e[1:],n,h)).encode()).hexdigest()[:10]}.mp4"
        if not os.path.exists(o):
            w,hh=int(2160/q)//2*2,int(3840/q)//2*2
            subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-ss",str(s),"-i",f"{raw}/IMG_{c}.MOV","-an","-vf",
             f"crop={w}:{hh}:{int((2160-w)*cx)}:{int((3840-hh)*cy)},setpts=PTS/{sp},fps={FPS},scale=1080:1920:flags=bicubic:in_color_matrix={'bt2020' if c in hdr else 'bt709'},format=gbrp10le,lut3d={lut}:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
             "-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","15","-g","15",o+".t.mp4"],check=True)
            k=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",o+".t.mp4"]).decode().strip().strip(','))
            if k!=n: print("FRAMES",e,k,n);return None
            os.rename(o+".t.mp4",o)
        return o
    if len(sys.argv)>5:       # stills only: one graded frame per shot
        def st(i):
            e=E[i];l,_=cube(i);subprocess.run(["ffmpeg","-v","error","-y","-ss",str(e[2]+(fr[i+1]-fr[i])/FPS*e[3]*.5),"-i",f"{raw}/IMG_{e[1]}.MOV","-frames:v","1","-vf",f"scale=216:384:in_color_matrix={'bt2020' if e[1] in hdr else 'bt709'},format=gbrp10le,lut3d={l}:interp=tetrahedral,format=rgb24",f"{sys.argv[5]}/{i:02d}.png"],check=True)
        with ThreadPoolExecutor(4) as p: list(p.map(st,range(len(E))))
        return
    with ThreadPoolExecutor(4) as p: L=list(p.map(seg,range(len(E))))
    if all(L):
        json.dump({str(e[0]):os.path.abspath(a) for e,a in zip(E,L)},open(f"{cache}/map.json","w"))
        open(f"{cache}/l.txt","w").write(''.join(f"file '{os.path.abspath(a)}'\n" for a in L))
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{cache}/l.txt","-c","copy","-movflags","+faststart",out],check=True)
        print("ok",len(E),len({e[1] for e in E}))
if __name__=="__main__": main()
