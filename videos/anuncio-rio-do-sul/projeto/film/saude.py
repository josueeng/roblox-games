# saude do audio: bordas das vozes, estalos, mono x estereo, faixa audivel no celular
import numpy as np,glob,os; from scipy.io import wavfile; from scipy.signal import butter,sosfilt
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); SR=48000
for f in sorted(glob.glob('voz/*.wav')):
    r,x=wavfile.read(f); x=x.astype('f8')/(32768 if x.dtype==np.int16 else 1); x=x if x.ndim==1 else x.mean(1); d=np.abs(np.diff(x)); loc=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))[1:]+.004; k=(d/loc); a,b=abs(x[:24]).max(),abs(x[-24:]).max(); s='' if a<.004 and b<.004 else '  <- borda'
    if k.max()>2.6 or s: print('%-24s borda %.4f/%.4f  salto max %.2f em %.3fs%s'%(os.path.basename(f),a,b,k.max(),k.argmax()/r,s))
r,m=wavfile.read('audio/master.wav'); m=m.astype('f8'); mono=m.mean(1); est=np.sqrt((m**2).mean(1)); print('estereo %.1f dB, mono %.1f dB (perda %.1f)'%(db(m),db(mono),db(m)-db(mono)))
c=np.corrcoef(m[:,0],m[:,1])[0,1]; print('correlacao L/R %.2f'%c); sos=butter(4,[250,9000],'band',fs=SR,output='sos'); cel=sosfilt(sos,mono); print('energia na faixa do celular: %.1f dB (total mono %.1f)'%(db(cel),db(mono)))
for a in range(0,34,2): q=m[a*SR:(a+2)*SR]; print('%2d-%2ds est %.1f mono %.1f corr %.2f'%(a,a+2,db(q),db(q.mean(1)),np.corrcoef(q[:,0],q[:,1])[0,1]),end=' | ' if a%6 else '\n')
