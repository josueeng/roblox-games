# folha de contato de um trecho: folhav.py video saida.jpg q0 passo n colunas largura [desloc]
import sys,cv2,numpy as np,subprocess as sp
v,o,q0,st,n,c,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); off=int(sys.argv[8]) if len(sys.argv)>8 else 0
h=w*16//9; b=sp.run(['ffmpeg','-v','error','-i',v,'-vf',f"select='between(n,{q0-off},{q0-off+st*(n-1)})*not(mod(n-{q0-off},{st}))',scale={w}:{h}:flags=area",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
f=np.frombuffer(b,'u1').reshape(-1,h,w,3).copy(); r=[]
for i,x in enumerate(f): t='%d %.2fs'%(q0+i*st,(q0+i*st)/24); cv2.putText(x,t,(6,16),0,.42,(0,0,0),3); cv2.putText(x,t,(6,16),0,.42,(255,255,255),1); r.append(x)
while len(r)%c: r.append(np.zeros_like(r[0]))
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,90])
