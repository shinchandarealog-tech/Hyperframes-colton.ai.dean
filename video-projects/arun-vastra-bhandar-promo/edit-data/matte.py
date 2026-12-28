"""person cut-outs (RobustVideoMatting) -> transparent webm. usage: matte.py <rvm.onnx> <seg map.json> <out dir> beat[,beat...]"""
import sys,json,subprocess,os,cv2,numpy as np,onnxruntime as ort
m,mp,out,bs=sys.argv[1:5];M=json.load(open(mp));os.makedirs(out,exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=2;S=ort.InferenceSession(m,o,providers=['CPUExecutionProvider'])
for b in bs.split(','):
    c=cv2.VideoCapture(M[b]);F=[]
    while True:
        ok,f=c.read()
        if not ok:break
        F.append(f)
    w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s","1080x1920","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuva420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libvpx-vp9","-crf","16","-b:v","0","-deadline","realtime","-cpu-used","6","-row-mt","1","-g","15","-auto-alt-ref","0",f"{out}/fg-{b}.webm"],stdin=subprocess.PIPE)
    r=[np.zeros((1,1,1,1),np.float32)]*4;d=np.array([.3],np.float32)
    def run(f):
        global r
        h=cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        z=S.run(None,{'src':h,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':d});r=z[2:];return z[1][0,0]
    for f in F[:8][::-1]: run(f)          # warm the recurrent state so frame 0 is already clean
    for f in F:
        a=cv2.resize(run(f),(1080,1920),interpolation=cv2.INTER_CUBIC);a=np.clip((a-.08)/.84,0,1)
        w.stdin.write(np.dstack([f,(a*255).astype(np.uint8)]).tobytes())
    w.stdin.close();w.wait();print(b,len(F),flush=True)
