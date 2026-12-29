"""Cuts the base picture. Shot = (start_in_video, source, src_in, speed, crop_x, note). Usage: build_base.py <uploads_dir> <drive_dir>"""
import subprocess,sys,glob,os,tempfile
from concurrent.futures import ThreadPoolExecutor
U,DR=sys.argv[1:3]; END=49.5; FPS=30
D=f"{DR}/drive.mp4"; u=lambda n:glob.glob(f"{U}/*10007363{n}.mp4")[0]
SH=[
(0.00,'D',12.56,0.93,40,'maroon lehenga: mehnge'),
(1.27,'35',0.40,1,0,'packed designer wear: pasandida kapde'),
(2.65,'16',2.00,1,0,'AI: khaas dekhbhaal? text'),
(4.14,'D',8.35,1,67,'shop racks: chinta chhodiye'),
(5.27,'D',5.50,1,67,'owner: bharosa kijiye'),
(6.63,'D',0.05,1,105,'storefront push-in: Glamour Dry Cleaners'),
(8.35,'33',0.40,1,0,'rack pan: har kapde'),
(10.20,'D',31.10,1,67,'dry-clean machine: Professional Cleaning'),
(11.57,'17',0.30,1,0,'AI steamer: Special Fabric Care'),
(13.12,'D',40.80,1,67,'blazer: Suits & Blazers'),
(14.83,'35',5.50,1,0,'embroidered lehenga: Ethnic Wear'),
(15.70,'24',1.00,1,0,'AI white shirt: Shirts'),
(16.33,'18',0.02,1,0,'AI full suit walk: Trousers'),
(17.23,'D',35.45,1,67,'saree rack: har kapde ko mile'),
(18.33,'D',14.10,1,67,'green saree: behtareen safai'),
(19.42,'23',1.00,1,0,'AI spotless fabric: Stain Removal'),
(20.60,'32',0.15,1,0,'neatly packed shelves: Neat Finish'),
(22.22,'D',2.98,0.66,60,'GR wall logo: hamara vaada'),
(23.68,'18',1.00,1,0,'AI: Clean Clothes Happy You text'),
(25.55,'D',27.25,1,67,'street to storefront: visit karein'),
(28.10,'D',4.55,0.88,60,'signboard: address'),
(29.02,'D',25.28,0.64,67,'Gaya street, Glamour banner: Shaheed Road, Near Prem Talkies'),
(31.87,'D',30.38,0.49,110,'real Bharat Petroleum pump beside the shop: Beside Petrol Pump'),
(33.13,'D',24.30,0.80,30,'GAYA text shot: Gaya'),
(34.05,'D',1.30,0.84,110,'entrance push-in: 823001'),
(35.94,'D',42.92,0.93,67,'store racks pan: phone'),
(38.62,'35',1.95,1,0,'packed bridal wear: phone number'),
(40.00,'D',48.32,1,67,'packed lehenga: phone number'),
(41.46,'D',20.60,0.92,67,'packed blue lehenga: website'),
(42.75,'D',18.05,1,67,'bandhani saree: website'),
(44.40,'PNG',0,1,0,'storefront photo: tagline outro'),
]
import hashlib,shutil
T=tempfile.gettempdir()+"/glamour-base"; os.makedirs(T,exist_ok=True)  # per-shot cache: only changed shots are re-cut
def cut(i):
    st,src,ss,sp,x,_=SH[i]; nx=SH[i+1][0] if i+1<len(SH) else END
    n=round(nx*FPS)-round(st*FPS); out=f"{T}/{i:02d}.mp4"
    if src=='PNG':
        inp=['-loop','1','-framerate','30','-i',f"{DR}/drive.png"]
        vf=f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,zoompan=z='1.10-0.10*on/{n}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*0.3':d=1:s=1080x1920:fps=30"
    else:
        f=D if src=='D' else u(src)
        inp=['-ss',str(ss),'-t',str(n/FPS*sp+0.3),'-i',f]
        # shop reel: keep the area above the burned-in address strip / tag
        w=635 if ss==4.55 else 585  # signboard: wider so GLAMOUR is not cut
        crop=f"crop={w}:1040:{x}:0" if src=='D' else ("crop=464:825:0:3" if src[0]=='3' else "null")
        slow="minterpolate=fps=60:mi_mode=mci," if sp<0.9 else ""
        up="scale=1080:1920:flags=lanczos,unsharp=5:5:0.6"
        lift=",eq=gamma=1.65:contrast=1.06:saturation=1.3" if src=='D' and 24<=ss<27 else ""
        vf=f"{crop},setpts=(PTS-STARTPTS)/{sp},{slow}fps=30,{up}{lift},setsar=1"
    key=f"{T}/"+hashlib.md5(repr((inp,vf,n)).encode()).hexdigest()+".mp4"
    if os.path.exists(key): shutil.copy(key,out); return
    subprocess.run(["ffmpeg","-v","error","-y",*inp,'-vf',vf+",format=yuv420p",'-frames:v',str(n),'-an','-c:v','libx264','-preset','veryfast','-crf','15',out],check=True)
    shutil.copy(out,key)
    got=int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',out]).decode().strip().strip(','))
    if got!=n: print("SHORT",i,SH[i],got,n)
with ThreadPoolExecutor(2) as e: list(e.map(cut,range(len(SH))))
open(T+'/l','w').write(''.join(f"file '{T}/{i:02d}.mp4'\n" for i in range(len(SH))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/l','-c:v','libx264','-preset','fast','-crf','16','-g','30','-pix_fmt','yuv420p','-movflags','+faststart','assets/base.mp4'],check=True)
