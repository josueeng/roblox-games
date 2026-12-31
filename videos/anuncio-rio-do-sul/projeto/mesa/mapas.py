# mapas da luz de cada quadro. mapas.py parte partes
import sys,os,json,numpy as np,luzmapa as l
p,n=int(sys.argv[1]),int(sys.argv[2]); T=json.load(open('../filme/tempo.json')); os.makedirs('luz',exist_ok=True); a,b=round(T['mesa']*24),int(np.ceil((T['prisma']+.10)*24))+1; J=5
for i,q in enumerate(range(a,b+1)):
    if i%n!=p or os.path.exists(f'luz/{q:04d}.npz'): continue
    d=[l.desl((q+j/J*.5)/24,T) for j in range(J)]
    m=l.mapa(d[0],px=40) if d[0]==d[-1] else sum(l.mapa(x,px=30) for x in d)/J
    np.savez_compressed(f'luz/{q:04d}.npz',a=np.round(np.log1p(np.clip(m,0,60)*50)/np.log1p(3000)*4095).astype('u2')); print(q,[round(x,2) for x in d],m.shape,flush=True)
