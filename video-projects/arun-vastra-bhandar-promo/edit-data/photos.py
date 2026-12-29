"""client photos -> print + cut-out layers (head pops out of the frame). usage: photos.py <rvm.onnx> <photo dir> <out dir> id[,id...]"""
import sys,os,cv2,numpy as np,onnxruntime as ort
m,src,out,ids=sys.argv[1:5];os.makedirs(out,exist_ok=True);S=ort.InferenceSession(m,providers=['CPUExecutionProvider'])
EROD={'3842':121,'3884':61}
W,H,FX,FY,FW,FH=940,1500,40,300,860,1180      # container and frame rect inside it
for i in ids.split(','):
    f=next(p for p in (f"{src}/IMG_{i}.jpg",f"{src}/IMG_{i}.JPG") if os.path.exists(p));im=cv2.imread(f)       # EXIF rotation applied
    im=cv2.resize(im,(1512,round(1512*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA);h,w=im.shape[:2]
    x=cv2.resize(im,(w//2//4*4,h//2//4*4),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
    r=[np.zeros((1,1,1,1),np.float32)]*4
    for _ in range(6): z=S.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)});r=z[2:]
    a=np.clip((cv2.resize(z[1][0,0],(w,h),interpolation=cv2.INTER_CUBIC)-.08)/.84,0,1)
    el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));n,l,st,_=cv2.connectedComponentsWithStats(cv2.erode((a>.5).astype(np.uint8),el(EROD.get(i,41))));k=1+st[1:,4].argmax();a*=cv2.GaussianBlur(cv2.dilate((l==k).astype(np.uint8),el(EROD.get(i,41)+10)).astype(np.float32),(0,0),2);st[k,:4]=cv2.boundingRect((a>.5).astype(np.uint8))   # keep the main person only
    x0,y0,bw,bh=st[k,:4];cx=x0+bw/2
    # same look as the footage: neutral walls, a touch of contrast
    v=im[...,::-1]/255.;Y=v@[.2126,.7152,.0722];sat=(v.max(-1)-v.min(-1))/(v.max(-1)+1e-3);M=(Y>np.percentile(Y,62))&(v.max(-1)<.985)&(sat<.35);g=v[M].mean(0);g/=g@[.2126,.7152,.0722]
    v=np.clip(v*np.clip(g**-.75,.85,1.18),0,1);Y=v@[.2126,.7152,.0722];v=np.clip(v/np.clip(np.percentile(Y,98.5),.7,1),0,1);v**=np.clip(np.log(.52)/np.log(np.median(v@[.2126,.7152,.0722])),.75,1.1);v=v*.7+v*v*(3-2*v)*.3
    im=(v[...,::-1]*255).astype(np.uint8)
    s=max(FW/w,min((FY+FH-190)/bh,1.0));s=min(s,max(FW/w,820/bw))
    tx=np.clip(W/2-cx*s,FX+FW-w*s,FX);ty=200-y0*s
    if ty+h*s<FY+FH: ty=FY+FH-h*s
    ty=min(ty,FY)
    A=np.float32([[s,0,tx],[0,s,ty]]);L=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_AREA);al=cv2.warpAffine(a,A,(W,H),flags=cv2.INTER_AREA)
    al[FY+FH:]=0;al[:,:FX]=0;al[:,FX+FW:]=0
    cv2.imwrite(f"{out}/p{i}.jpg",L[FY:FY+FH,FX:FX+FW],[1,90]);cv2.imwrite(f"{out}/c{i}.png",np.dstack([L,(al*255).astype(np.uint8)]))
    b=cv2.resize(im,(108,192));cv2.imwrite(f"{out}/b{i}.jpg",cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(b,(0,0),5),(540,960)),(0,0),12),[1,85]);print(i,round(s,2),round(ty+y0*s),st[k,:4],flush=True)
