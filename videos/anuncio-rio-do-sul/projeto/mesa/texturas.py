# mesa vista de cima, em cm, para o vidro do prisma refratar: tabua.png (sRGB) cobre EXT com PPC pixels por cm
import numpy as np,cv2,geo as g
EXT=(6.,47.,-28.,32.); PPC=36
if __name__=='__main__':
    w,h=int((EXT[1]-EXT[0])*PPC),int((EXT[3]-EXT[2])*PPC); A=np.array([[1/PPC,0,EXT[0]+.5/PPC],[0,-1/PPC,EXT[3]-.5/PPC],[0,0,1.]])
    M=np.array([[4.,0,-4400],[0,4,0],[0,0,1.]])@g.Hz(g.P(g.K0,g.R0,g.C0))@A
    p=cv2.imread('placa.png'); t=cv2.warpPerspective(p,M,(w,h),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); cv2.imwrite('tabua.png',t); cv2.imwrite('tabua.jpg',cv2.resize(t,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA)); print(t.shape)
