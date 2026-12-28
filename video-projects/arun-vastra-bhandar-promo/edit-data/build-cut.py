"""Rough cut from raw clips. usage: build-cut.py <raw dir> <seg cache dir> <out.mp4> [only,ids]
EDL: (timeline start, clip, source in, zoom, centre-x, centre-y)  -- zoom crops the 4K source"""
import sys,os,subprocess,json,hashlib
from concurrent.futures import ThreadPoolExecutor
E=[(0,'3774',5.9),(1.1,'3827',6.6),(2.2,'0374',.4),(3.35,'0394',3.9),
(5.4,'3769',2.4),(8.2,'0391',2.2),(10.5,'3774',.8),(12.5,'3773',.8),
(14.65,'0356',.6),(16.4,'3938',2.4),(18.0,'0379',3.3),(20.2,'0388',4.4),
(22.25,'0352',.3),(24.0,'0372',.2),(25.3,'0394',8.1),(27.0,'3937',1.8),(28.6,'3937',5.8),(30.0,'0353',.6),
(31.1,'0351',.3),(32.45,'0352',3.2),(33.4,'3937',8.6),(34.3,'3889',.3),
(36.55,'0371',1.4),(38.2,'0373',2.4),(39.7,'0367',.15),(41.0,'3936',9.0),(43.0,'0374',.8),
(44.45,'0381',.4),(46.4,'0387',.4),(48.27,'0383',3.6),(51.05,'0387',2.4),(52.9,'0383',7.4),
(54.65,'3805',19.8),(55.75,'3807',7.6),(56.5,'3860',5.6),(57.6,'3903',.9),(58.5,'3928',8.0),
(59.6,'3863',.8),(61.0,'3828',.05),(62.4,'3859',12.6),
(64.27,'3864',2.8),(65.6,'3903',2.8),(67.0,'3927',5.0),
(68.25,'3888',2.6),(70.2,'3821',2.6),(71.7,'3936',14.4),(73.2,'3772',10.6),(75.2,'0395',5.3)]
END=80.4; FPS=30
Z={}  # optional reframes: index -> (zoom,cx,cy)
z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'reframe.json')
if os.path.exists(z): Z={int(k):v for k,v in json.load(open(z)).items()}
raw,cache,out=sys.argv[1:4]; os.makedirs(cache,exist_ok=True)
fr=[round(e[0]*FPS) for e in E]+[round(END*FPS)]
def seg(i):
    _,c,s=E[i]; n=fr[i+1]-fr[i]; q,cx,cy=Z.get(i,(1,.5,.5))
    o=f"{cache}/{hashlib.md5(repr((c,s,n,q,cx,cy)).encode()).hexdigest()[:12]}.mp4"
    if not os.path.exists(o):
        w,h=int(2160/q)//2*2,int(3840/q)//2*2
        subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-ss",str(s),"-i",f"{raw}/IMG_{c}.MOV","-an","-vf",
        f"crop={w}:{h}:{int((2160-w)*cx)}:{int((3840-h)*cy)},fps={FPS},scale=1080:1920:flags=lanczos,format=yuv420p","-frames:v",str(n),
        "-c:v","libx264","-preset","veryfast","-crf","16","-g","15",o],check=True)
        k=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",o]).decode().strip().strip(','))
        if k!=n: print("SHORT",i,c,s,k,n); os.remove(o)
    return o
with ThreadPoolExecutor(3) as p: L=list(p.map(seg,range(len(E))))
if all(map(os.path.exists,L)):
    open(f"{cache}/l.txt","w").write(''.join(f"file '{os.path.abspath(a)}'\n" for a in L))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{cache}/l.txt","-c","copy","-movflags","+faststart",out],check=True)
    print("ok",out)
