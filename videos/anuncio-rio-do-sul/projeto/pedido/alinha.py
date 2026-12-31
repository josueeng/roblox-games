# alinha cada quadro da mesa filmada (13,45 s a 16,2 s) com a mesa limpa e mede a diferenca de exposicao
import cv2,numpy as np,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; D=S+'pedido/'; os.makedirs(D+'q',exist_ok=True)
pl=cv2.resize(cv2.imread(S+'mesa/placa.png'),(820,1190),interpolation=cv2.INTER_AREA)[:1080]          # x 1100..1919
v=cv2.VideoCapture(S+'clipes/valentines-day-cakes-on-a-table-d4qybzbz49.mp4'); a=int(13.45*24); v.set(1,a); G=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.).astype('f4')
m=np.zeros((1080,820),'u1'); m[760:1040,60:780]=255; m[20:250,300:700]=255; M0=np.eye(2,3,dtype='f4')
for k in range(a,a+66):
    i=v.read()[1][:,1100:1920]; ok,M=cv2.findTransformECC(G(pl),G(i),M0.copy(),cv2.MOTION_EUCLIDEAN,(3,60,1e-6),m,5); M0=M
    j=cv2.warpAffine(i,M,(820,1080),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    if k==a: g=(pl[760:1040,60:780].astype('f4')/255)**2.2; h=(j[760:1040,60:780].astype('f4')/255)**2.2; np.save(D+'ganho.npy',np.median(g/np.maximum(h,.01),(0,1)))
    cv2.imwrite(D+f'q/{k:04d}.png',j,[16,2])
print('ALINHA_OK %.3f'%ok)
