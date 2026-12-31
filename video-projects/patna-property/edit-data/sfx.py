import subprocess,numpy as np,sys,wave
SR=48000;W=sys.argv[1];o=np.zeros((int(54.5*SR),2))
for cut,n,pk in[(2.0,'whoosh-05',.12),(6.6,'whoosh-03',.08),(8.4,'whoosh-07',.11),(15.6,'whoosh-06',.10),(23.7,'whoosh-02',.12),(26.33,'whoosh-05',.10),(28.1,'whoosh-03',.08),(31.7,'whoosh-07',.11),(36.5,'whoosh-06',.10),(39.4,'whoosh-05',.12),(43.1,'whoosh-03',.08),(49.8,'whoosh-02',.12)]:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'{W}/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2)
    e=np.convolve(np.abs(x).max(1),np.ones(960)/960,'same');p=e.argmax();x=x*pk/np.abs(x).max()
    a=int(cut*SR)-p;b=max(0,-a);x=x[b:];a+=b;o[a:a+len(x)]+=x[:len(o)-a]
    print(n,'peak at',p/SR,'->',cut)
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
