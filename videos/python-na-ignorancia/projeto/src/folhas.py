# folha de contato e folha de cortes de uma aula pronta. uso: folhas.py N video pasta_saida [passo_s=0.8]
import sys,os,json,cv2,numpy as np
A='/tmp/claude-0/s/656662862081/scratchpad/prof/serie'; sys.path.insert(0,A); os.chdir(A); cv2.setNumThreads(1)
import direcao; n=int(sys.argv[1]); o=sys.argv[3]; ps=float(sys.argv[4]) if len(sys.argv)>4 else .8; L=json.load(open(f'voz/a{n}/linha.json')); D=direcao.dirige(n,L); c=cv2.VideoCapture(sys.argv[2]); F=[]
while True:
    ok,x=c.read()
    if not ok: break
    F.append(cv2.resize(x,(170,302),interpolation=cv2.INTER_AREA))
def nota(z,s,cor=(0,255,255)): z=z.copy(); cv2.putText(z,s,(4,16),0,.45,(0,0,0),3); cv2.putText(z,s,(4,16),0,.45,cor,1); return z
def monta(T,k): 
    while len(T)%k: T.append(np.zeros_like(T[0]))
    return np.vstack([np.hstack(T[a:a+k]) for a in range(0,len(T),k)])
cv2.imwrite(o+'/folha.jpg',monta([nota(F[int(q)],'%.1f'%(q/25)) for q in np.arange(0,len(F),ps*25)],12),[1,88])
C=sorted({round(p['t0']*25) for p in D['planos'] if p['t0']>0}); T=[]
for q in C: T.append(np.hstack([nota(F[q+k],str(q+k),(0,255,255) if k<0 else (255,255,255)) for k in (-2,-1,0,1)]+[np.zeros((302,8,3),'u1')]))
cv2.imwrite(o+'/cortes.jpg',monta(T,3),[1,88]); print(len(F),'quadros',len(C),'cortes',C)
