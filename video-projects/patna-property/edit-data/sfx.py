import subprocess,numpy as np,sys,wave
SR=48000;W=sys.argv[1];o=np.zeros((int(54.5*SR),2))
for cut,n,pk in[(2.000,'whoosh-05',.12),(6.600,'whoosh-03',.08),(8.400,'whoosh-07',.11),(14.633,'whoosh-06',.10),(22.733,'whoosh-02',.12),(25.363,'whoosh-05',.10),(27.133,'whoosh-03',.08),(30.733,'whoosh-07',.11),(35.533,'whoosh-06',.10),(38.433,'whoosh-05',.12),(42.133,'whoosh-03',.08),(48.833,'whoosh-02',.12)]:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'{W}/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2)
    e=np.convolve(np.abs(x).max(1),np.ones(960)/960,'same');p=e.argmax();x=x*pk/np.abs(x).max()
    a=int(cut*SR)-p;b=max(0,-a);x=x[b:];a+=b;o[a:a+len(x)]+=x[:len(o)-a]
    print(n,'peak at',p/SR,'->',cut)
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
