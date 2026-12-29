import subprocess,numpy as np,sys,wave
SR=48000;W=sys.argv[1];o=np.zeros((int(49.5*SR),2))
for cut,n,pk in[(4.13,'whoosh-05',.13),(8.33,'whoosh-03',.08),(13.13,'whoosh-07',.13),(22.23,'whoosh-06',.08),(25.53,'whoosh-02',.13),(35.93,'whoosh-03',.08),(44.40,'whoosh-05',.13),
 (10.20,'whoosh-06',.10),(17.23,'whoosh-05',.11),(19.43,'whoosh-03',.08),(28.10,'whoosh-07',.11),(41.47,'whoosh-06',.10)]:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'{W}/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2)
    e=np.convolve(np.abs(x).max(1),np.ones(960)/960,'same');p=e.argmax();x=x*pk/np.abs(x).max()
    a=int(cut*SR)-p;b=max(0,-a);x=x[b:];a+=b;o[a:a+len(x)]+=x[:len(o)-a]
    print(n,'peak at',p/SR,'->',cut)
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
