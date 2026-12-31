# mede uma gravacao: volume a cada 0,1 s, centro do espectro e inicio dos eventos
import sys,subprocess as sp,numpy as np
f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); sr=48000; x=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4'); h=int(sr*float(sys.argv[4]) if len(sys.argv)>4 else sr*.1); L=[]
for k in range(0,len(x)-h,h):
    y=x[k:k+h]; s=np.abs(np.fft.rfft(y*np.hanning(h))); q=np.fft.rfftfreq(h,1/sr); L.append('%.2f:%d/%d'%(a+k/sr,20*np.log10(np.sqrt((y**2).mean())+1e-9),(s*q).sum()/(s.sum()+1e-9)))
print(' '.join(L))
