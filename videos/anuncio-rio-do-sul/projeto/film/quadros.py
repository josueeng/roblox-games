# quadros soltos lado a lado: quadros.py saida larg t1,t2,...
import sys; from film import *
W=int(sys.argv[2]); H=W*16//9; K=int(sys.argv[4]) if len(sys.argv)>4 else 4; spp=int(sys.argv[5]) if len(sys.argv)>5 else 4; ims=[]
for t in map(float,sys.argv[3].split(',')): im=cv2.cvtColor(to8(quadro(int(round(t*FPS)),W,H,K=K,spp=spp)),cv2.COLOR_RGB2BGR); cv2.putText(im,'%.2f'%t,(8,H-10),0,.5,(255,255,255),1,cv2.LINE_AA); ims.append(im)
n=min(len(ims),int(sys.argv[6]) if len(sys.argv)>6 else 8)
while len(ims)%n: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
