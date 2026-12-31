# camera quadro a quadro para a camada grafica: homografia pagina -> tela a 96 amostras por segundo
import sys,json,numpy as np,cv2
sys.path.insert(0,'../mesa'); import geo as g
T=json.load(open('tempo.json')); f=96; t0=T['mesa']; n=int((T['mao']-t0)*f)+3; s=np.array([[0,0],[390,0],[390,859],[0,859]],'f4'); H=[]
def hom(e): d=g.proj(g.Mt(e),np.array([g.folha(*q) for q in s])).astype('f8'); m=cv2.getPerspectiveTransform(s,d.astype('f4')); return (m/m[2,2]).ravel()[:8]
for i in range(n): H.append(hom(g.est(min(t0+i/f,T['mao']-1e-3),T)))
H+= [hom(0.)]*3                                       # cauda: celular dela de volta na mesa
z=1.03; print('fim do avanco',g.est(T['mao']-1e-3,T)); 
json.dump(dict(t0=t0,f=f,h=[[float('%.7g'%v) for v in h] for h in H]),open('quad.json','w')); h=np.append(H[-1],1).reshape(3,3)
for p in ((0,0),(390,0),(390,859),(0,859),(195,330)): q=h@np.array([*p,1.]); print(p,(q[:2]/q[2]).round(0))
