# foto inteira da tela, retificada (900x1200 em 2x), media de 14 quadros sem o polegar
import cv2,numpy as np,subprocess,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; F=np.load('quadros.npy'); H=np.load('H2.npy'); A=69; K=300; D=np.diag([1/K,1/K,1.]); fol=np.array([[1,0,-150],[0,1,-330],[0,0,1.]])   # folga: barra de cima e laterais
R=[cv2.warpPerspective(F[k-A].astype('f4')/255,H[k-A]@D@fol,(1200,1740),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP) for k in range(83,99)]; R=np.stack(R); m=np.median(R,0); s=np.abs(R-m).mean((1,2,3)); print(s.round(4)); m=np.clip(R[np.argsort(s)[:12]].mean(0),0,1).astype('f4'); cv2.imwrite('tela_reta.png',(m*255).astype('u1')); np.save('tela_in.npy',m[...,::-1].copy())
