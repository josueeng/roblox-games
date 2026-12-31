# media temporal alinhada da mesa sem mao (8,7 a 10,8 s): placa limpa em 2x por subpixel. saida: media.npy (linear, BGR, 2160x3840)
import os
import cv2,numpy as np,json
cv2.setNumThreads(1)
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; v=cv2.VideoCapture(S+'clipes/valentines-day-cakes-on-a-table-d4qybzbz49.mp4')
def q(k): v.set(1,k); return v.read()[1]
R=228; r=q(R); g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.2).astype('f4')
gr=g(r); ac=np.zeros((2160,3840,3),'f8'); n=0; M=np.eye(3,dtype='f4'); H={}
v.set(1,209); Q=[v.read()[1] for _ in range(209,258)]
up=np.array([[2,0,.5],[0,2,.5],[0,0,1]],'f4')
for d in (1,-1):
    M=np.eye(3,dtype='f4')
    for k in range(R if d>0 else R-1,258 if d>0 else 208,d):
        i=Q[k-209]; e,M=cv2.findTransformECC(gr[::2,::2],g(i)[::2,::2],M.copy(),cv2.MOTION_HOMOGRAPHY,(3,40,1e-5),None,5)
        # matriz em meia resolucao -> cheia
        s=np.diag([2,2,1]).astype('f4'); F=s@M@np.linalg.inv(s); H[k]=F.tolist()
        ac+=(cv2.warpPerspective(i.astype('f4')/255,F@np.linalg.inv(up),(3840,2160),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,1))**2.2; n+=1
m=(ac/n).astype('f4'); np.save('media.npy',m); json.dump(H,open('alinha.json','w')); print(n,'quadros; deslocamento extremo',np.array(H[209])[:2,2],np.array(H[257])[:2,2])
g8=lambda x:(np.clip(x,0,1)**(1/2.2)*255+.5).astype('u1')
a=g8(m)[1300:1900,2700:3500]; b=cv2.resize(r,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[1300:1900,2700:3500]; cv2.imwrite('comp_media.jpg',np.hstack([b,a]),[1,93])
