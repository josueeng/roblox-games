import sys,subprocess as sp,numpy as np
from scipy.signal import resample_poly
def pico(f):
    r=sp.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ar','48000','-ac','2','-'],capture_output=True).stdout; x=np.frombuffer(r,'f4').reshape(-1,2); u=np.abs(resample_poly(x,4,1,axis=0)).max(1); o=[]
    for _ in range(4): k=int(u.argmax()); o.append((round(k/192000,3),round(float(20*np.log10(u[k])),2))); u[max(0,k-38400):k+38400]=0
    return o
if __name__=='__main__':
    for f in sys.argv[1:]: print(f.split('/')[-1],pico(f))
