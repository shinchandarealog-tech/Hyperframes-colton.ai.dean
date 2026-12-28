"""Rough cut from raw clips. usage: build-cut.py <raw dir> <seg cache dir> <out.mp4> [only,ids]
EDL: (timeline start, clip, source in, zoom, centre-x, centre-y)  -- zoom crops the 4K source"""
import sys,os,subprocess,json,hashlib
from concurrent.futures import ThreadPoolExecutor
E=[(0, '3774', 5.9),
(1.2, '0350', 0.6),
(3.13, '0393', 7.1),
(4.93, '3769', 2.4),
(7.5, '0391', 2.2),
(9.8, '3774', 0.8),
(11.1, '0394', 3.0),
(12.5, '3773', 0.8),
(13.5, '0394', 8.0),
(15.0, '0356', 0.6),
(16.1, '3938', 2.4),
(17.2, '0355', 0.05),
(18.3, '0379', 4.4),
(20.45, '0351', 0.2),
(21.6, '0378', 0.9),
(22.6, '0372', 0.2),
(23.45, '0376', 2.15),
(26.5, '0353', 0.6),
(27.4, '0354', 0.05),
(28.5, '3937', 1.2),
(29.7, '0352', 2.4),
(30.4, '3937', 6.0),
(31.3, '3868', 0.6),
(32.5, '0358', 0.3),
(33.6, '0371', 1.4),
(34.9, '0373', 2.4),
(36.1, '0367', 0.15),
(37.3, '3936', 9.0),
(38.5, '0370', 2.7),
(39.6, '0374', 0.5),
(40.96, '0381', 0.4),
(42.5, '0387', 0.4),
(44.53, '0383', 3.6),
(47.03, '0384', 8.8),
(50.25, '3805', 19.8),
(51.25, '3811', 4.2),
(51.95, '3870', 11.2),
(52.9, '3928', 8.0),
(53.85, '3933', 6.0),
(54.77, '3823', 9.6),
(55.8, '3831', 1.2),
(56.8, '3822', 2.8),
(57.55, '3863', 0.8),
(58.2, '3859', 14.6),
(58.9, '3861', 8.0),
(59.6, '3864', 3.2),
(60.25, '3886', 1.2),
(60.95, '3889', 0.5),
(61.7, '3903', 11.2),
(62.87, '3903', 2.8),
(63.7, '3927', 0.9),
(65.0, '3891', 12.6),
(65.4, '3920', 13.5),
(66.4, '3936', 14.4),
(67.8, '0388', 4.9),
(69.1, '0395', 5.3)]
END=74.0; FPS=30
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
