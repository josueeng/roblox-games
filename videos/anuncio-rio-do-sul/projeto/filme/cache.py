# quadros dos planos A (cobertura) e G (cliente), recortados na faixa usada
import cv2,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; D=S+'filme/cache/'
for nome,c,a,n,x0,x1 in (('a','putting-frosting-on-cupcakes-pi0pedcram',int(11.12*24),37,700,1600),('g','woman-smiling-and-using-iphone-dct1xppawo',int(14.02*29.97),62,560,1480)):
    os.makedirs(D+nome,exist_ok=True); v=cv2.VideoCapture(S+'clipes/'+c+'.mp4'); v.set(1,a)
    for k in range(n): cv2.imwrite(D+f'{nome}/{k:03d}.jpg',v.read()[1][:,x0:x1],[1,97])
    print(nome,a)
