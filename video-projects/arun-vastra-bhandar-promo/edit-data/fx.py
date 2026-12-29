"""real camera-move transitions baked into the footage (and its cut-outs) with sub-frame motion blur, edges mirrored.
usage: fx.py   (reads assets/cut.mp4 + assets/fg, writes assets/cut-fx.mp4 + assets/fgx). Each move has a reason in the story."""
import os,subprocess,shutil,cv2,numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/assets/";W,H=1080,1920;fr=lambda b:round(b*14.4)
FX={15:"L",    # the queue: camera whips along the line
49:"Z",        # push into the festive floor
77:"S",        # lehenga swirl: the frame spins with it
85:"R",        # over to the suit-fabric counter
93:"Z",        # push in on the VIP box
145:"L"}       # everything in one place: whip through the sections
PRE,POST=5,8
def pose(k,u):
    """u<0 outgoing (-1..0), u>=0 incoming (0..1) -> dx, scale, degrees"""
    p=(1+u)**3 if u<0 else (1-u)**4
    if k in "LR": s=1 if k=="L" else -1;return (-s*W*.95*p if u<0 else s*W*.95*p),1+.06*p,0
    if k=="Z": return 0,(1+1.3*p if u<0 else 1-.42*p),0
    return 0,1+.35*p,(-60*p if u<0 else 60*p)
def warp(im,k,j):
    n=56;acc=np.zeros(im.shape,np.float32)
    for i in range(n):
        t=j+(i+.5)/n*.9; u=min(t/PRE,-1e-4) if j<0 else min(t/POST,1)
        dx,s,r=pose(k,u);M=cv2.getRotationMatrix2D((W/2,H*.44),r,s);M[0,2]+=dx
        acc+=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    return acc/n
AT={fr(b)+j:(k,j) for b,k in FX.items() for j in range(-PRE,POST)}
V="scale=in_color_matrix=bt709:in_range=tv,format=bgr24"
def main():
    r=subprocess.Popen(["ffmpeg","-v","error","-i",P+"cut.mp4","-vf",V,"-f","rawvideo","-"],stdout=subprocess.PIPE)
    w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","veryfast","-crf","14","-g","15","-movflags","+faststart",P+"cut-fx.mp4"],stdin=subprocess.PIPE)
    i=0
    while len(b:=r.stdout.read(W*H*3))==W*H*3:
        if i in AT: b=np.clip(warp(np.frombuffer(b,np.uint8).reshape(H,W,3),*AT[i])+.5,0,255).astype(np.uint8).tobytes()
        w.stdin.write(b);i+=1
    w.stdin.close();w.wait();print("frames",i)
    shutil.rmtree(P+"fgx",ignore_errors=True);shutil.copytree(P+"fg",P+"fgx")
    for b,k in FX.items():
        f=f"{P}fg/fg-{b}.webm"
        if not os.path.exists(f): continue
        raw=subprocess.run(["ffmpeg","-v","error","-c:v","libvpx-vp9","-i",f,"-vf","scale=in_color_matrix=bt709:in_range=tv,format=bgra","-f","rawvideo","-"],capture_output=True,check=True).stdout
        F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4).copy()
        for j in range(min(POST,len(F))):
            x=F[j].astype(np.float32);x[...,:3]*=x[...,3:]/255;y=warp(x,k,j);y[...,:3]*=255/np.maximum(y[...,3:],1);F[j]=np.clip(y+.5,0,255)
        subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuva420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libvpx-vp9","-crf","16","-b:v","0","-deadline","realtime","-cpu-used","6","-row-mt","1","-g","15","-auto-alt-ref","0",f"{P}fgx/fg-{b}.webm"],input=F.tobytes(),check=True);print("fg",b,len(F))
if __name__=="__main__": main()
