"""final looks as .cube files. usage: filter.py <out dir>. Applied on the finished render with ffmpeg lut3d."""
import sys,numpy as np
N=33;q=np.linspace(0,1,N);R=np.stack(np.meshgrid(q,q,q,indexing='ij'),-1);lum=np.array([.2126,.7152,.0722])
def look(warm,con,sat,fade):
    v=R*(1-con)+(R*R*(3-2*R))*con; L=(v@lum)[...,None]; v=L+(v-L)*sat
    v=v+warm*(4*L*(1-L))*np.array([.055,.018,-.06])      # golden mids and skin
    v=v+warm*(1-L)**4*np.array([-.012,.006,.004])         # faint emerald shadows
    v=v+warm*L**3*np.array([.004,-.006,-.045])            # cream highlights instead of cold white
    return np.clip(v*(1-fade)+fade*.5*(1-v)*.6+v*fade*.98,0,1)
for n,a in {"A-soft-gold":(.65,.10,1.03,0),"B-wedding-film":(1.25,.24,1.06,.03)}.items():
    open(f"{sys.argv[1]}/{n}.cube","w").write(f"LUT_3D_SIZE {N}\n"+"\n".join("%.5f %.5f %.5f"%tuple(t) for t in look(*a).transpose(2,1,0,3).reshape(-1,3))+"\n")
