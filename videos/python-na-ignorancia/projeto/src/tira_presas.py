import cv2,numpy as np
P='/tmp/claude-0/s/656662862081/scratchpad/prof/'
im=cv2.imread(P+'img/s/jumento2.png'); k=4; h,w=im.shape[:2]; m=np.zeros((h*k,w*k),'u1')
for poly in ([(375,692),(381,688.5),(391.5,689.5),(392.5,700),(390,720),(386,738),(380.5,740),(376.5,724),(374,706)],[(441,699),(444,688),(452,683.5),(458.5,683),(459.5,696),(457,720),(454,739),(449,740),(445,722)]): cv2.fillPoly(m,[np.round(np.array(poly)*k).astype('i4')],255)
m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
o=cv2.inpaint(im,(m>20).astype('u1')*255,4,cv2.INPAINT_TELEA).astype('f4'); Y=np.arange(h)[:,None,None]; t=np.clip((Y-686)/5.,0,1); dark=np.median(im[706:726,402:432].reshape(-1,3),0).astype('f4')+2; print('cor de dentro',dark); fill=o*(1-t)*.6+dark*(.4+.6*t); a=cv2.GaussianBlur((m/255.).astype('f4'),(0,0),.9)[...,None]; o=im*(1-a)+(cv2.GaussianBlur(fill.astype('f4'),(0,0),1.2)+np.random.default_rng(4).normal(0,1.6,(h,w,1)))*a
O=np.clip(o,0,255).astype('u1'); cv2.imwrite(P+'img/s/jumento2b.png',O); z=lambda a:cv2.resize(a[620:800,320:510],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); cv2.imwrite(P+'teste/presas.jpg',np.hstack([z(im),z(O)]),[1,90])
