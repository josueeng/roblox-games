import cv2,numpy as np,sys
o,w,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=[]
for f in sys.argv[4:]:
    i=cv2.imread(f,-1); 
    if i.shape[2]==4: a=i[...,3:]/255.; i=(i[...,:3]+np.array([110,120,128])*(1-a)).clip(0,255).astype('u1')
    h=int(i.shape[0]*w/i.shape[1]); i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('/')[-1][:4],(6,20),0,.6,(0,200,255),2); R.append(i)
while len(R)%cols: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[k:k+cols]) for k in range(0,len(R),cols)]),[1,90])
