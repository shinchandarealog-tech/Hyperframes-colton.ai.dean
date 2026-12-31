"""Cuts the base picture. Shot = (start, clip, src_in, src_out, zoom, y_focus 0-1, note). Usage: build_base.py <dir with c1..c8.mp4>
c6 2.1-3.3s is never used: its burned-in AI text is garbled."""
import subprocess,sys,os,hashlib,tempfile
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; END=54.5-29/30; FPS=30
SH=[
(0.00,4,0.00,1.58,1,0,'tower: dream home in Patna?'),
(1.99,5,0.00,1.05,1,0,'night aerial: ya phir aisi property'),
(3.66,4,2.12,3.98,1,0,'text: Shopping Business Luxury'),
(6.60,8,0.00,1.80,1,0,'mall + towers: sab kuch ek hi jagah'),
(8.40,7,0.02,0.92,1,0,'lobby: aapke liye lekar aaye hain'),
(9.98,7,1.02,1.95,1,0,'luxury building: ek shandaar premium project'),
(12.10,3,0.10,1.62,1.55,1,'aerial, cropped below the burned-in 5 BIGHA text: Saguna Danapur Patna'),
(14.633,8,1.85,3.10,1,0,'residential towers: yahan available hain'),
(15.873,2,0.00,1.15,1,0,'text: 2 BHK | 3 BHK'),
(17.673,2,1.15,2.10,1,0,'text: Premium residential flats'),
(19.153,2,2.10,3.98,1,0,'text: 7,400 / sq ft'),
(22.733,8,0.10,1.30,1.45,.52,'mall close: saath hi apne business ko'),
(23.933,1,1.32,2.10,1,0,'text: Give your business a new identity'),
(25.373,1,0.20,1.05,1,0,'text: Premium commercial shops'),
(27.133,1,2.20,3.98,1,0,'text: 13,500 / sq ft'),
(30.733,5,0.00,1.05,1.3,.62,'complex close: ek hi project mein'),
(32.383,8,0.90,1.75,1.45,.50,'mall close: mall'),
(33.203,1,0.22,0.95,1,0,'shops'),
(34.323,2,1.36,2.02,1,0,'residential flats'),
(35.533,7,1.02,3.92,1,0,'text: 5-star hotel, fourth floor'),
(38.433,6,0.02,2.02,1,0,'family: to der kis baat ki'),
(40.933,6,3.36,3.98,1,0,'text: Book your property today'),
(42.133,5,0.02,1.05,1,0,'night aerial: jaankari ke liye call'),
(44.133,8,2.25,3.98,1,0,'towers behind phone card'),
(46.183,4,0.00,1.55,1,0,'tower callback behind phone card'),
(48.833,5,2.30,3.00,1,0,'text: Invest today'),
(50.333,5,3.00,3.98,1,0,'for a better tomorrow, hold'),
]
T=tempfile.gettempdir()+"/patna-base"; os.makedirs(T,exist_ok=True)
def cut(i):
    st,c,a,b,z,yf,_=SH[i]; nx=SH[i+1][0] if i+1<len(SH) else END
    n=round(nx*FPS)-round(st*FPS); sp=(b-a)/(n/FPS)
    w,h=int(720/z)//2*2,int(1280/z)//2*2
    vf=(f"trim={a}:{min(b+.09,4)},setpts=PTS-STARTPTS,minterpolate=fps={FPS/sp:.4f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:scd=none,"
        f"setpts=N/{FPS}/TB,fps={FPS},tpad=stop_mode=clone:stop_duration=1,crop={w}:{h}:(iw-ow)/2:(ih-oh)*{yf},"
        f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,format=yuv420p")
    out=f"{T}/"+hashlib.md5(repr((c,vf,n)).encode()).hexdigest()+".mp4"
    if not os.path.exists(out):
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/c{c}.mp4','-vf',vf,'-frames:v',str(n),'-an','-c:v','libx264','-preset','veryfast','-crf','15',out+'.t.mp4'],check=True); os.rename(out+'.t.mp4',out)
    print(f"{st:6.2f} c{c} speed {sp:.2f}"); return out
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e: o=list(e.map(cut,range(len(SH))))
    open(T+'/l','w').write(''.join(f"file '{f}'\n" for f in o))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/l','-c:v','libx264','-preset','veryfast','-crf','16','-g','30','-pix_fmt','yuv420p','-movflags','+faststart','assets/base.mp4'],check=True)
